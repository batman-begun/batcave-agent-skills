"""Compile names into independent, JSON-serializable settings. No Blender dependency."""
from copy import deepcopy
import json
import math
from pathlib import Path

LIBRARY = Path(__file__).resolve().parents[1] / 'library/surface/techniques.json'


def scalar(v, lo=0, hi=math.inf):
    if type(v) not in (float, int) or not math.isfinite(v) or not lo <= v <= hi:
        raise ValueError(f'Expected finite number in [{lo},{hi}], got {v!r}')
    return v


def triple(v, lo=0, hi=math.inf):
    if not isinstance(v, list) or len(v) != 3:
        raise ValueError(f'Expected vector of length three, got {v!r}')
    return [scalar(x, lo, hi) for x in v]


def lookup(records, name):
    if not isinstance(name, str) or name not in records:
        raise ValueError(f'Unknown technique: {name}')
    return deepcopy(records[name])


def restrict(src, keys):
    if not isinstance(src, dict):
        raise ValueError('Expected a parameter mapping')
    extra = set(src) - set(keys.split())
    if extra:
        raise ValueError(f'Unknown parameters: {sorted(extra)}')


def finish(params, lib, nested=False):
    if not isinstance(params, dict):
        raise ValueError('Expected a material mapping')
    p = deepcopy(params)
    if 'finish' in p:
        p = {**lookup(lib['finishes'], p.pop('finish')), **p}
    restrict(p, 'rgb rough metal coat coat_rough ior anisotropy fields breakthrough grain scale')
    if not {'rgb', 'metal', 'rough'} <= p.keys():
        raise ValueError('Material requires rgb, metal and rough')
    triple(p['rgb'], 0, 1)
    for k in ('rough', 'metal', 'coat', 'coat_rough', 'anisotropy', 'grain'):
        if k in p:
            scalar(p[k], 0, 1)
    if 'ior' in p:
        scalar(p['ior'], 1, 4)
    if p.get('grain') and (nested or set(p) - {'grain','scale','rgb','metal','rough','coat'}):
        raise ValueError('Legacy grain only supports rgb, metal, rough, coat and scale')
    if 'scale' in p:
        scalar(p['scale'], 1e-6)
        if 'fields' in p:
            raise ValueError('Use period_mm for metric fields')
    if 'fields' in p:
        fields = []
        for entry in p['fields']:
            f = lookup(lib['fields'], entry) if isinstance(entry, str) else entry
            restrict(f, 'period_mm rough_delta height_mm tint_delta')
            triple(f['period_mm'], 1e-6)
            scalar(f.get('rough_delta', 0), 0, 1)
            scalar(f.get('tint_delta', 0), 0, 1)
            scalar(f.get('height_mm', 0))
            fields.append(f)
        p['fields'] = fields
    if 'breakthrough' in p and p['breakthrough'] is not None:
        if nested:
            raise ValueError('Substrate may not contain another breakthrough')
        b = p['breakthrough']
        restrict(b, 'period_mm threshold width substrate')
        scalar(b['period_mm'], 1e-6)
        scalar(b['threshold'], 0, 1)
        scalar(b['width'], 1e-6, 1)
        sub = b['substrate']
        b['substrate'] = finish({'finish': sub} if isinstance(sub, str) else sub, lib, True)
    return p


def rig(params, lib):
    """Rotate around the target and preserve source angles under uniform scaling."""
    restrict(params, 'name origin scale yaw ev spread')
    template = lookup(lib['rigs'], params.get('name'))
    origin = triple(params.get('origin', [0, 0, 0]), -math.inf)
    scale = scalar(params.get('scale', 1), 1e-6)
    spread = scalar(params.get('spread', 1), 1e-6)
    gain = 2 ** scalar(params.get('ev', 0), -24, 24)
    yaw = math.radians(scalar(params.get('yaw', 0), -math.inf))
    c, s = math.cos(yaw), math.sin(yaw)
    for lamp in template['lights']:
        x, y, z = lamp['at']
        lamp['at'] = [a + scale*b for a,b in zip(origin, (c*x-s*y, s*x+c*y, z))]
        lamp['target'] = origin
        lamp['watts'] *= scale**2 * gain
        for k in ('size', 'height'):
            if k in lamp:
                lamp[k] *= scale * spread
    template['environment']['strength'] *= gain
    return template


def resolve(scene):
    lib = json.loads(LIBRARY.read_text())
    out = deepcopy(scene)
    if 'materials' not in out:
        raise ValueError('Missing materials')
    if 'shoulder' in out:
        scalar(out['shoulder'], 0, .999)
    out['materials'] = {name: finish(p, lib) for name,p in out['materials'].items()}
    if 'daylight' in out:
        if any(k in out for k in ('environment', 'ambient', 'rig')):
            raise ValueError('Daylight supplies the world. Remove environment, ambient and rig.')
        sky = out['daylight']
        restrict(sky, 'rotation elevation diameter strength dust')
        for key, default, low, high in (
                ('rotation', 0, 0, 360), ('elevation', 30, 0, 90),
                ('diameter', .53, .1, 10), ('strength', .2, 0, 100),
                ('dust', 1, 0, 10)):
            scalar(sky.setdefault(key, default), low, high)
        out['ambient'] = [0, 0, 0]
        out.setdefault('lights', [])
    if 'rig' in out:
        if 'lights' in out or 'ambient' in out:
            raise ValueError('Rig supplies lights and fill. Remove lights and ambient.')
        lighting = rig(out.pop('rig'), lib)
        out['lights'] = lighting['lights']
        out.setdefault('environment', lighting['environment'])
    if 'environment' in out:
        if 'ambient' in out:
            raise ValueError('Choose environment or ambient')
        env = out['environment']
        restrict(env, 'sky ground strength yaw')
        scalar(env.get('strength', 1))
        scalar(env.get('yaw', 0), -math.inf)
        triple(env['sky'])
        triple(env['ground'])
        out['ambient'] = [0,0,0]
    for light in out.get('lights', []):
        triple(light['at'], -math.inf)
        triple(light.get('target', [0,0,0]), -math.inf)
        triple(light['rgb'])
        scalar(light['watts'])
        scalar(light['size'], 1e-6)
        if 'height' in light:
            scalar(light['height'], 1e-6)
    receive = out.get('receiver', {})
    restrict(receive, 'shadow reflection blur feather')
    scalar(receive.get('shadow', 1), 0, 1)
    scalar(receive.get('reflection', 1), 0, 4)
    scalar(receive.get('feather', .11), .001, .5)
    blur = receive.get('blur', 6)
    if type(blur) != int or not 0 <= blur <= 64:
        raise ValueError('blur must be an integer between 0 and 64')
    return out
