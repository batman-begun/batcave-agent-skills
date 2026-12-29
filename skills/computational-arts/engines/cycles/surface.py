"""Cycles node operations independent of the scene's geometry."""
import math
import bpy


class Graph:
    def __init__(self, tree):
        self.tree = tree

    def node(self, kind, label=''):
        n = self.tree.nodes.new('ShaderNode' + kind)
        n.label = label
        return n

    def put(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, op, a, b):
        n = self.node('Math')
        n.operation = op
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs[0]

    def vector(self, op, a, b):
        n = self.node('VectorMath')
        n.operation = op
        self.put(n.inputs[0], a)
        self.put(n.inputs['Scale' if op == 'SCALE' else 1], b)
        return n.outputs[0]

    def transform(self, v):
        n = self.node('VectorTransform')
        n.vector_type = 'VECTOR'
        n.convert_from, n.convert_to = 'OBJECT', 'WORLD'
        self.put(n.inputs['Vector'], v)
        return n.outputs['Vector']

    def metric(self):
        # Local coordinates stay attached. Transform lengths recover scale
        # including parent scales. Requires an orthogonal basis (no shear).
        scale = self.node('CombineXYZ', 'Metres per local unit')
        for i in range(3):
            axis = [0., 0., 0.]
            axis[i] = 1.
            length = self.node('VectorMath')
            length.operation = 'LENGTH'
            self.put(length.inputs[0], self.transform(axis))
            self.put(scale.inputs[i], length.outputs['Value'])
        local = self.node('TexCoord').outputs['Object']
        return self.vector('MULTIPLY', local, scale.outputs[0])

    def noise(self, coords, period):
        n = self.node('TexNoise', 'Local metric noise')
        self.put(n.inputs['Vector'], self.vector('MULTIPLY', coords, [1000/x for x in period]))
        n.inputs['Scale'].default_value = 1
        n.inputs['Detail'].default_value = 2
        return n.outputs['Fac']

    def layer(self, p, coords):
        bs = self.node('BsdfPrincipled')
        for key, socket in [('metal','Metallic'), ('coat','Coat Weight'),
                            ('coat_rough','Coat Roughness'), ('ior','IOR'),
                            ('anisotropy','Anisotropic')]:
            if key in p:
                self.put(bs.inputs[socket], p[key])
        if p.get('anisotropy'):
            self.put(bs.inputs['Tangent'], self.transform((1,0,0)))
        color, rough, normal = p['rgb'], p['rough'], None
        for f in p.get('fields', []):
            noise = self.noise(coords, f['period_mm'])
            centered = self.math('SUBTRACT', self.math('MULTIPLY', noise, 2), 1)
            if f.get('rough_delta'):
                rough = self.math('ADD', rough, self.math('MULTIPLY', centered, f['rough_delta']))
            if f.get('tint_delta'):
                factor = self.math('ADD', 1, self.math('MULTIPLY', centered, f['tint_delta']))
                color = self.vector('SCALE', color, factor)
            if f.get('height_mm'):
                bump = self.node('Bump')
                self.put(bump.inputs['Height'], noise)
                self.put(bump.inputs['Distance'], f['height_mm']/1000)
                if normal is not None:
                    self.put(bump.inputs['Normal'], normal)
                normal = bump.outputs['Normal']
        if normal is not None:
            self.put(bs.inputs['Normal'], normal)
            self.put(bs.inputs['Coat Normal'], normal)
        if isinstance(rough, bpy.types.NodeSocket):
            rough = self.math('MINIMUM', 1, self.math('MAXIMUM', 0, rough))
        if isinstance(color, list):
            color = (*color, 1)
        else:
            color = self.vector('MINIMUM', color, (1,1,1))
        self.put(bs.inputs['Base Color'], color)
        self.put(bs.inputs['Roughness'], rough)
        return bs.outputs[0]

    def finish(self, p):
        self.tree.nodes.remove(self.tree.nodes['Principled BSDF'])
        coords = self.metric()
        surface = self.layer(p, coords)
        b = p.get('breakthrough')
        if b:
            noise = self.noise(coords, [b['period_mm']]*3)
            ramp = self.node('MapRange', 'Coating loss')
            ramp.clamp = True
            self.put(ramp.inputs['Value'], noise)
            ramp.inputs['From Min'].default_value = b['threshold']-b['width']/2
            ramp.inputs['From Max'].default_value = b['threshold']+b['width']/2
            mix = self.node('MixShader')
            self.put(mix.inputs[0], ramp.outputs[0])
            self.put(mix.inputs[1], surface)
            self.put(mix.inputs[2], self.layer(b['substrate'], coords))
            surface = mix.outputs[0]
        self.put(self.tree.nodes['Material Output'].inputs['Surface'], surface)

    def environment(self, p, path):
        background = self.tree.nodes['Background']
        self.put(background.inputs['Strength'], p.get('strength', 1))
        coords = self.node('TexCoord').outputs['Generated']
        if path:
            rotation = self.node('VectorRotate')
            rotation.rotation_type = 'Z_AXIS'
            self.put(rotation.inputs['Vector'], coords)
            rotation.inputs['Angle'].default_value = math.radians(p.get('yaw', 0))
            env = self.node('TexEnvironment')
            env.image = bpy.data.images.load(path)
            self.put(env.inputs['Vector'], rotation.outputs[0])
            color = env.outputs['Color']
        else:
            split = self.node('SeparateXYZ')
            self.put(split.inputs[0], coords)
            blend = self.node('MixRGB')
            self.put(blend.inputs[0], self.math('MULTIPLY', .5, self.math('ADD', 1, split.outputs[2])))
            self.put(blend.inputs[1], (*p['ground'], 1))
            self.put(blend.inputs[2], (*p['sky'], 1))
            color = blend.outputs[0]
        self.put(background.inputs['Color'], color)
