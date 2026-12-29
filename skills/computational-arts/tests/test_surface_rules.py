from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import material_lab
import plate
import surface_rules as rules


class SurfaceRules(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((ROOT/'examples/surface.json').read_text())
        self.lib = json.loads(rules.LIBRARY.read_text())

    def test_finish_across_scales(self):
        original = deepcopy(self.source)
        a = rules.resolve(self.source)
        self.assertEqual(original, self.source)
        self.source['objects'][0]['scale'] *= 4
        b = rules.resolve(self.source)
        self.assertEqual(a['materials'], b['materials'])
        self.assertEqual(a['materials']['sample']['breakthrough']['substrate']['metal'], 1)
        self.assertIn('height_mm', a['materials']['sample']['fields'][0])

    def test_matrix_control(self):
        matrix = json.loads((ROOT/'examples/isolate.json').read_text())
        for row in matrix['rows'].values():
            for col in matrix['columns'].values():
                v = material_lab.variant(self.source, 'sample', row, col)
                self.assertEqual(v['materials']['sample'], row)
                for key in ('camera', 'objects', 'seed'):
                    self.assertEqual(v[key], self.source[key])
                self.assertEqual(v['rig']['scale'], self.source['rig']['scale'])
        self.assertEqual(self.source['materials']['sample'], {'finish':'worn'})

    def test_catalog(self):
        for name in self.lib['finishes']:
            for rig in self.lib['rigs']:
                scene = material_lab.variant(self.source, 'sample', {'finish':name}, {'name':rig})
                plate.validate(rules.resolve(scene))
        plate.validate(rules.resolve(json.loads((ROOT/'examples/inlay.json').read_text())))

    def test_scale_rotate_expose(self):
        a = rules.rig({'name':'soft_window'}, self.lib)
        b = rules.rig(dict(name='soft_window', scale=2, ev=1, yaw=90,
                           spread=.5, origin=[1,2,3]), self.lib)
        self.assertEqual(b['environment']['strength'], a['environment']['strength']*2)
        for l, r in zip(a['lights'], b['lights']):
            x,y,z = l['at']
            np.testing.assert_allclose(r['at'], [1-2*y,2+2*x,3+2*z])
            self.assertEqual(r['target'], [1,2,3])
            self.assertEqual(r['watts'], l['watts']*8)
            self.assertEqual(r['size'], l['size'])
            self.assertEqual(r['height'], l['height'])

    def test_fail_closed(self):
        for params in [dict(finish='unknown'), dict(finish='worn', grain=.03),
                       dict(finish='matte', fields=[dict(period_mm=[1,0,1])]),
                       dict(finish='glaze', rough=float('nan')),
                       dict(finish='worn', typo=1), dict(finish='satin_alloy', metal=True),
                       dict(finish='worn', breakthrough=dict(period_mm=1, threshold=.6,
                                                             width=.1, substrate='worn'))]:
            with self.subTest(params=params), self.assertRaises(ValueError):
                rules.finish(params, self.lib)
        for data in [dict(rig=dict(name='grazing', scale=0)), dict(ambient=[1,1,1]),
                     dict(shoulder=1), dict(receiver=dict(shadow=-1)), dict(receiver=dict(blur=1.5))]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                rules.resolve({**self.source, **data})

    def test_receiver_and_knee(self):
        rgb = np.full((20,20,3), 125, 'uint8')
        hero = np.zeros((20,20,4), 'f')
        hero[8,8] = [2,0,0,.5]
        clean = np.ones_like(rgb, dtype='f')
        delta = np.zeros_like(clean)
        delta[10,10] = [-.5,.1,0]
        def render(shadow, bounce):
            return plate.compose(rgb, hero, clean, delta, 0, shoulder=.6,
                                 receiver=dict(shadow=shadow, reflection=bounce, blur=0))
        off = render(0, 0)
        np.testing.assert_array_equal(off[10], rgb[10])
        self.assertLess(render(1,0)[10,10,0], 125)
        self.assertEqual(render(1,0)[10,10,1], 125)
        self.assertGreater(render(0,1)[10,10,1], 125)
        self.assertEqual(render(0,1)[10,10,0], 125)
        self.assertLess(off[8,8,0], 210)
        values = plate.rolloff(np.array([.1,.6,1,2,10]), .6)
        np.testing.assert_array_equal(values[:2], [.1,.6])
        self.assertTrue(np.all(np.diff(values)>0) and values[-1]<1)

    @unittest.skipUnless(os.environ.get('CA_INTEGRATION') == '1', 'Set CA_INTEGRATION=1')
    def test_metric_equivalence(self):
        # A mesh in two different local units, with identical world dimensions.
        # Shifted parent scale must not alter the field placement.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            scene = self.source
            scene.update(size=[128,80], samples=6, softness=0)
            scene['materials']['sample'] = dict(finish='worn', breakthrough=dict(
                period_mm=40, threshold=.54, width=.02, substrate='satin_alloy'))
            vertices = [[x,y,z] for z in [0,1] for x,y in
                        [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
            def trial(units, period):
                scene['materials']['sample']['breakthrough']['period_mm'] = period
                scene['objects'] = [dict(shape='mesh', xy=[0,0], scale=.16/units,
                    yaw=20, material='sample', vertices=(np.array(vertices)*units).tolist(),
                    faces=[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])]
                path = d/f'u{units}-p{period}'
                config = d/'scene.json'
                config.write_text(json.dumps(scene))
                subprocess.run([sys.executable,'-B',str(ROOT/'tools/plate.py'),
                                str(config),str(path)], check=True)
                with Image.open(path/'frame-00000.png') as im:
                    return np.array(im, dtype=float)[25:55,50:78]
            a, b, c = trial(1,40), trial(2,40), trial(1,20)
            self.assertLess(np.abs(a-b).mean(), 1)
            self.assertGreater(np.abs(a-c).mean(), 3)

    @unittest.skipUnless(os.environ.get('CA_INTEGRATION') == '1', 'Set CA_INTEGRATION=1')
    def test_hdri_and_motion(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            hdr = d/'light.hdr'
            hdr.write_bytes(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y 2 +X 4\n'
                            + bytes([125,145,175,127])*8)
            self.source.update(size=[120,70], frames=2, samples=4, shoulder=.6)
            self.source['materials']['other'] = dict(finish='brushed')
            self.source['objects'][1]['material'] = 'other'
            config = d/'scene.json'
            config.write_text(json.dumps(self.source))
            photo = d/'back.png'
            Image.new('RGB', (160,100), '#908172').save(photo)
            for mode, flags in [('movie',['--motion']),('still',['--frame','1'])]:
                subprocess.run([sys.executable,'-B',str(ROOT/'tools/plate.py'),str(config),
                                str(d/mode),'--hdri',str(hdr),'--plate',str(photo),
                                '--at','20','15',*flags], check=True)
            m = json.loads((d/'movie/manifest.json').read_text())
            self.assertEqual(m['hdri_sha256'], plate.digest(hdr))
            self.assertNotIn(str(d), json.dumps(m))
            self.assertNotEqual(m['outputs']['frame-00000.png'], m['outputs']['frame-00001.png'])
            self.assertEqual(m['outputs']['frame-00001.png'], plate.digest(d/'still/frame-00001.png'))


if __name__ == '__main__':
    unittest.main()
