from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from daylight_lab import study
from surface_rules import resolve
from surface_scale import estimate
from material_review import record


class Daylight(unittest.TestCase):
    def setUp(self):
        self.path = ROOT/'examples/architectural-material-study/pier.json'
        self.scene = json.loads(self.path.read_text())

    def test_controls(self):
        before = deepcopy(self.scene)
        _, cells = study(self.scene, 'sample', ['rain_concrete', 'cast_concrete'], [35, 100])
        self.assertEqual(self.scene, before)
        self.assertEqual(len(cells), 4)
        a, b = cells['r0-c0'], cells['r0-c1']
        self.assertEqual(resolve(a)['lights'], [])
        b['daylight']['rotation'] = 35
        self.assertEqual(a, b)
        self.assertEqual(cells['r1-c1'], before)

    def test_guardrails(self):
        for value in [{'diameter': 0}, {'dust': -1}, {'yaw': 1}, {'rotation': float('nan')}]:
            with self.assertRaises(ValueError):
                resolve(dict(self.scene, daylight=value))
        for k in ('environment', 'ambient', 'rig'):
            with self.assertRaises(ValueError):
                resolve(dict(self.scene, **{k: {}}))
        with self.assertRaises(ValueError):
            study(self.scene, 'sample', ['cast_concrete'], [0, 360])

    def test_projection_and_review(self):
        self.assertAlmostEqual(estimate(9, 1000, 6)['pixels'], .054)
        self.assertTrue(estimate(9, 1000, 6)['test_filtered_variant'])
        self.assertFalse(estimate(9, 1000, 624)['test_filtered_variant'])
        with self.assertRaises(ValueError):
            estimate(9, 0, 100)
        self.assertEqual(record([self.path]*3, 'weight')['decision'], 'pending')

    def test_daylight_render(self):
        import os
        import subprocess
        import tempfile
        from PIL import Image, ImageChops
        if os.environ.get('CA_INTEGRATION') != '1':
            self.skipTest('Set CA_INTEGRATION=1')
        self.scene.update(size=[96, 72], samples=6)
        with tempfile.TemporaryDirectory() as d:
            source = Path(d)/'pier.json'
            source.write_text(json.dumps(self.scene))
            out = Path(d)/'study'
            subprocess.run([sys.executable, '-B', str(ROOT/'tools/daylight_lab.py'),
                            str(source), str(out), '--finishes', 'cast_concrete',
                            '--rotations', '35', '260'], check=True)
            self.assertTrue((out/'sheet.png').is_file())
            with Image.open(out/'r0-c0/frame-00000.png') as a, Image.open(out/'r0-c1/frame-00000.png') as b:
                change = ImageChops.difference(a.convert('L'), b.convert('L'))
                self.assertGreater(sum(change.getdata()) / (96 * 72), 10)
