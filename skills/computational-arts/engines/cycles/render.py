"""Headless Cycles worker. Only run via the local plate.py driver."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface import Graph

root = Path(sys.argv[sys.argv.index('--') + 1])
job = json.loads((root / 'job.json').read_text())
spec = job['scene']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
r = scene.render
r.engine = 'CYCLES'
r.resolution_x, r.resolution_y = spec['size']
r.resolution_percentage = 100
r.film_transparent = True
r.image_settings.file_format = 'OPEN_EXR'
r.image_settings.color_mode = 'RGBA'
r.image_settings.color_depth = '32'
scene.cycles.samples = spec['samples']
scene.cycles.seed = spec.get('seed', 17)
scene.cycles.max_bounces = 5
scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling = False
scene.world = bpy.data.worlds.new('Fill')
scene.world.color = spec['ambient']
if 'daylight' in spec:
    daylight = spec['daylight']
    scene.world.use_nodes = True
    tree = scene.world.node_tree
    sky = tree.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'NISHITA'
    sky.sun_disc = True
    sky.sun_rotation = math.radians(daylight['rotation'])
    sky.sun_elevation = math.radians(daylight['elevation'])
    sky.sun_size = math.radians(daylight['diameter'])
    sky.dust_density = daylight['dust']
    bg = tree.nodes['Background']
    bg.inputs['Strength'].default_value = daylight['strength']
    tree.links.new(sky.outputs[0], bg.inputs['Color'])
elif 'environment' in spec:
    scene.world.use_nodes = True
    if not job.get("hdri"):
        scene.world.cycles.sampling_method = "MANUAL"
        scene.world.cycles.sample_map_resolution = 128
    Graph(scene.world.node_tree).environment(spec['environment'], job.get('hdri'))


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


bpy.ops.object.camera_add(location=spec['camera']['eye'])
cam = scene.camera = bpy.context.object
cam.data.lens = spec['camera']['mm']
cam.data.sensor_fit = 'HORIZONTAL'
aim(cam, spec['camera']['target'])
for source in spec['lights']:
    bpy.ops.object.light_add(type='AREA', location=source['at'])
    lamp = bpy.context.object
    lamp.data.energy = source['watts']
    lamp.data.color = source['rgb']
    lamp.data.size = source['size']
    if 'height' in source:
        lamp.data.shape = 'RECTANGLE'
        lamp.data.size_y = source['height']
    aim(lamp, source.get('target', [0, 0, 0]))


def material(name):
    p = spec['materials'][name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    if not p.get('grain'):
        Graph(tree).finish(p)
        return m
    bs = tree.nodes['Principled BSDF'].inputs
    bs['Base Color'].default_value = (*p['rgb'], 1)
    bs['Metallic'].default_value = p['metal']
    bs['Coat Weight'].default_value = p.get('coat', 0)
    bs['Roughness'].default_value = p['rough']
    if p.get('grain'):
        tex = tree.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = p.get('scale', 125)
        tex.inputs['Detail'].default_value = 3
        bump = tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = p['grain']
        bump.inputs['Distance'].default_value = 0.004
        tree.links.new(tex.outputs['Fac'], bump.inputs['Height'])
        tree.links.new(bump.outputs[0], bs['Normal'])
        rough = tree.nodes.new('ShaderNodeMapRange')
        rough.inputs['To Min'].default_value = max(0, p['rough'] - p['grain'])
        rough.inputs['To Max'].default_value = min(1, p['rough'] + p['grain'])
        tree.links.new(tex.outputs['Fac'], rough.inputs['Value'])
        tree.links.new(rough.outputs[0], bs['Roughness'])
    return m


materials = {k: material(k) for k in spec['materials']}
bpy.ops.mesh.primitive_plane_add(size=100)
floor = bpy.context.object
floor.data.materials.append(materials[spec['floor']])
actors = []


def part(obj, name, pivot):
    obj.data.materials.append(materials[name])
    obj.parent = pivot
    actors.append(obj)
    return obj


def rounded(size, location, name, pivot, radius):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = part(bpy.context.object, name, pivot)
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = obj.modifiers.new('Machined edges', 'BEVEL')
    bevel.width = radius
    bevel.segments = 6
    obj.modifiers.new('Normals', 'WEIGHTED_NORMAL')


def build(o):
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(*o['xy'], 0))
    pivot = bpy.context.object
    pivot.scale = (o['scale'],) * 3
    if o['shape'] == 'sphere':
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48,
                                           radius=.5, location=(0, 0, .5))
        part(bpy.context.object, o['material'], pivot)
        bpy.ops.object.shade_smooth()
    elif o['shape'] == 'mesh':
        mesh = bpy.data.meshes.new('Geometry')
        mesh.from_pydata(o['vertices'], [], o['faces'])
        if mesh.validate():
            raise ValueError('Invalid mesh topology')
        mesh.update()
        obj = bpy.data.objects.new('Subject', mesh)
        scene.collection.objects.link(obj)
        part(obj, o['material'], pivot)
    elif o['shape'] == 'box':
        rounded((1, 1, 1), (0, 0, .5), o['material'], pivot, .065)
    elif o['shape'] == 'die':
        rounded((1, 1, 1), (0, 0, .5), o['material'], pivot, .105)
        # Thin inlaid pips on six faces, opposite faces sum to seven.
        for n, normal in enumerate([(0,0,1),(1,0,0),(0,-1,0),(0,1,0),(-1,0,0),(0,0,-1)], 1):
            axis = Vector(normal)
            rot = axis.to_track_quat('Z', 'Y')
            points = [(0, 0)] if n % 2 else []
            if n >= 2:
                points += [(-1,-1),(1,1)]
            if n >= 4:
                points += [(-1,1),(1,-1)]
            if n == 6:
                points += [(-1,0),(1,0)]
            for x, y in points:
                center = Vector((0,0,.5)) + axis * .491 + rot @ Vector((x*.246, y*.246, 0))
                bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=12, location=center)
                pip = part(bpy.context.object, o['inlay'], pivot)
                pip.scale = (.079, .079, .010)
                pip.rotation_euler = rot.to_euler()
                bpy.ops.object.shade_smooth()
    else:
        raise ValueError(o['shape'])
    return pivot


pivots = [build(o) for o in spec['objects']]


def render(name):
    path = root / (name + '.exr')
    r.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(path), check_existing=False)
    data = np.empty(len(im.pixels), dtype=np.float32)
    im.pixels.foreach_get(data)
    bpy.data.images.remove(im)
    if not job['passes']:
        path.unlink()
    return data.reshape(r.resolution_y, r.resolution_x, 4)[::-1]


for actor in actors:
    actor.hide_render = True
clean = render('clean')
for actor in actors:
    actor.hide_render = False
for i in job['frames']:
    for pivot, o in zip(pivots, spec['objects']):
        pivot.rotation_euler.z = math.radians(o.get('yaw', 0) + o.get('degrees_per_second', 0)*i/spec['fps'])
    floor.visible_camera = True
    for actor in actors:
        actor.visible_camera = False
    interaction = render('floor-%05d' % i)
    floor.visible_camera = False
    for actor in actors:
        actor.visible_camera = True
    hero = render('hero-%05d' % i)
    np.savez(root / ('layers-%05d.npz' % i), hero=hero,
             delta=interaction[:, :, :3] - clean[:, :, :3], clean=clean[:, :, :3])
