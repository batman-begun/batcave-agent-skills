"""Computational Arts: one Cycles scene for a still or an image sequence."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import surface_rules

import numpy as np
from PIL import Image, ImageOps

WORKER = Path(__file__).resolve().parents[1] / 'engines/cycles/render.py'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def linear(pixels):
    x = pixels.astype(np.float32) / 255
    return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055)**2.4)


def encode(x):
    x = np.clip(x, 0, 1)
    return np.rint(255 * np.where(x <= .0031308, x * 12.92, 1.055 * x**(1/2.4) - .055)).astype('uint8')


def soften(a, passes):
    for _ in range(passes):
        for axis in (0, 1):
            t = a.swapaxes(0, axis)
            u = t.copy()
            u[1:-1] = (t[:-2] + 2*t[1:-1] + t[2:]) * .25
            a = u.swapaxes(0, axis)
    return a


def rolloff(x, knee):
    if knee is None:
        return x
    above = np.maximum(x - knee, 0)
    return np.minimum(x, knee) + (1-knee) * above / (1-knee+above)


def compose(base, hero, clean, delta, exposure, softness=0, receiver=None, shoulder=None):
    """Linear premultiplied RGBA over the differentially lit plate."""
    receiver = receiver or {}
    h, w = clean.shape[:2]
    if not all(np.isfinite(a).all() for a in (hero, clean, delta)):
        raise ValueError('Non-finite render')
    y, x = np.ogrid[:h, :w]
    feather = np.clip(np.minimum(np.minimum(x, w-1-x), np.minimum(y, h-1-y))
                      / max(1, min(w, h)*receiver.get('feather', .11)), 0, 1)[..., None]
    hero = soften(hero, softness)
    delta = soften(delta, receiver.get('blur', 6))
    clean = soften(clean, receiver.get('blur', 6))
    a = hero[..., 3:]
    if a.max() < .01 or np.any((feather == 0) & (a > .05)):
        raise ValueError('Missing or clipped subject. Adjust camera or placement.')
    gain = 2.0**exposure
    if base is None:
        floor = rolloff((clean + delta) * gain, shoulder)
    else:
        plate = linear(base)
        shadow = np.minimum(delta, 0) / np.maximum(clean, .015)
        bounce = gain * np.maximum(delta, 0) * receiver.get('reflection', 1)
        floor = plate + feather * (plate * shadow * receiver.get('shadow', 1)
                                    + rolloff(bounce, shoulder))
    rgb = hero[..., :3] * gain
    if shoulder is not None:
        rgb = a * rolloff(rgb / np.maximum(a, 1e-7), shoulder)
    return encode(rgb + (1-a) * np.maximum(floor, 0))


def validate(scene):
    for key in ('size', 'camera', 'lights', 'objects', 'materials', 'ambient', 'floor',
                'frames', 'fps', 'samples'):
        if key not in scene:
            raise ValueError('Missing ' + key)
    w, h = scene['size']
    for v in (w, h, scene['frames'], scene['fps'], scene['samples']):
        if type(v) is not int or v <= 0:
            raise ValueError('Positive integer dimensions, frames, fps and samples required')
    if not scene['objects'] or scene['floor'] not in scene['materials']:
        raise ValueError('Provide objects and a valid floor material')
    for o in scene['objects']:
        if o['shape'] not in ('box', 'sphere', 'die', 'mesh') or o['scale'] <= 0:
            raise ValueError('Invalid shape or scale')
        if o['shape'] == 'mesh':
            vertices = np.asarray(o['vertices'], dtype=float)
            if vertices.ndim != 2 or vertices.shape[1] != 3 or not np.isfinite(vertices).all():
                raise ValueError('Expected finite XYZ vertices')
            if not o['faces'] or any(len(f) < 3 or any(
                    type(i) is not int or not 0 <= i < len(vertices) for i in f)
                    for f in o['faces']):
                raise ValueError('Invalid face indices')
        for field in (['material', 'inlay'] if o['shape'] == 'die' else ['material']):
            if o.get(field) not in scene['materials']:
                raise ValueError('Unknown ' + field)
    for m in scene['materials'].values():
        if not all(0 <= m[k] <= 1 for k in ('metal','rough')):
            raise ValueError('Invalid material')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene', type=Path)
    p.add_argument('out', type=Path, help='New directory')
    p.add_argument('--hdri', type=Path, help='Local linear equirectangular HDR/EXR environment')
    p.add_argument('--plate', type=Path)
    p.add_argument('--at', nargs=2, type=int, metavar=('X', 'Y'))
    p.add_argument('--ev', type=float, default=0)
    p.add_argument('--passes', action='store_true')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--motion', action='store_true')
    mode.add_argument('--frame', type=int, default=0)
    args = p.parse_args()
    source = json.loads(args.scene.read_text())
    scene = surface_rules.resolve(source)
    if args.hdri and ('environment' not in scene or not args.hdri.is_file()
                      or args.hdri.suffix.lower() not in ('.exr', '.hdr')):
        p.error('Provide an environment or rig plus a local HDR/EXR file')
    validate(scene)
    w, h = scene['size']
    if not 0 <= args.frame < scene['frames']:
        p.error('Frame index out of range')
    if bool(args.plate) != bool(args.at):
        p.error('Supply --plate and --at together')
    canvas = patch = None
    if args.plate:
        with Image.open(args.plate) as src:
            canvas = ImageOps.exif_transpose(src).convert('RGB')
        x, y = args.at
        if x < 0 or y < 0 or x+w > canvas.width or y+h > canvas.height:
            p.error('Patch exceeds plate')
        patch = np.asarray(canvas.crop((x,y,x+w,y+h)))
    size = canvas.size if canvas else (w, h)
    if args.motion and any(n % 2 for n in size):
        p.error('Video requires even output dimensions')
    frames = list(range(scene['frames'])) if args.motion else [args.frame]
    job = dict(scene=scene, frames=frames, passes=args.passes)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    manifest = dict(job, source=source, library_sha256=digest(surface_rules.LIBRARY),
                    rules_sha256=digest(Path(surface_rules.__file__)),
                    shader_sha256=digest(WORKER.with_name('surface.py')),
                    hdri_sha256=digest(args.hdri) if args.hdri else None, size=size, ev=args.ev, at=args.at, review='pending',
                    plate_sha256=digest(args.plate) if canvas else None,
                    worker_sha256=digest(WORKER), driver_sha256=digest(Path(__file__)),
                    blender=subprocess.check_output(['blender','-v'], text=True).splitlines()[0],
                    outputs={})
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        d = Path(tmp)
        if args.hdri:
            job['hdri'] = str(args.hdri.resolve())
        (d/'job.json').write_text(json.dumps(job))
        with (out/'render.log').open('w') as log:
            subprocess.run(['blender','-b','--factory-startup','--disable-autoexec',
                            '--python-exit-code','1','-P',str(WORKER),'--',str(d)],
                           check=True, stdout=log, stderr=subprocess.STDOUT)
        for i in frames:
            with np.load(d/f'layers-{i:05d}.npz') as layers:
                im = Image.fromarray(compose(patch, exposure=args.ev,
                                             softness=scene.get('softness', 0),
                                             shoulder=scene.get('shoulder'),
                                             receiver=scene.get('receiver'), **layers))
            if canvas:
                frame = canvas.copy()
                frame.paste(im, (x, y))
                im = frame
            name = f'frame-{i:05d}.png'
            im.save(out/name)
            manifest['outputs'][name] = digest(out/name)
        for f in d.glob('*.exr'):
            f.rename(out/f.name)
    if args.motion:
        video = out/'motion.mp4'
        subprocess.run(['ffmpeg','-v','error','-framerate',str(scene['fps']),'-i',
                        str(out/'frame-%05d.png'),'-c:v','libx264','-crf','15',
                        '-pix_fmt','yuv420p','-movflags','+faststart',str(video)],check=True)
        count = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
                '-count_frames','-show_entries','stream=nb_read_frames','-of','json',
                str(video)],text=True)
        if int(json.loads(count)['streams'][0]['nb_read_frames']) != len(frames):
            raise RuntimeError('Frame count mismatch')
        manifest['outputs'][video.name] = digest(video)
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')


if __name__ == '__main__':
    main()
