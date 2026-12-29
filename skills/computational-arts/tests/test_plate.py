import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import plate


class PlateTest(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads((ROOT / 'examples/inlay.json').read_text())
        self.rgb = np.full((40,40,3), 128, 'uint8')
        self.hero = np.zeros((40,40,4), 'f')
        self.hero[20,20] = [.5,0,0,.5]
        self.floor = np.ones_like(self.rgb, 'f')

    def test_srgb_roundtrip(self):
        ramp = np.arange(256, dtype='uint8')
        np.testing.assert_array_equal(plate.encode(plate.linear(ramp)), ramp)

    def test_shadow_and_edge(self):
        out = plate.compose(self.rgb, self.hero, self.floor, -.5*self.floor, 0)
        np.testing.assert_array_equal(out[0], self.rgb[0])
        self.assertTrue(90 < out[15,15,0] < 95)
        self.assertTrue(out[20,20,0] > 180)

    def test_clipping(self):
        self.hero[0,1,3] = 1
        with self.assertRaises(ValueError):
            plate.compose(None, self.hero, self.floor, self.floor, 0)

    def test_scene(self):
        plate.validate(self.scene)
        self.scene['objects'][0]['material'] = 'absent'
        with self.assertRaises(ValueError):
            plate.validate(self.scene)

    def test_mesh(self):
        self.scene['objects'] = [dict(shape='mesh', material='ink', scale=1, xy=[0,0],
                                      vertices=[[0,0,0],[0,1,0],[1,0,0]], faces=[[0,1,2]])]
        plate.validate(self.scene)
        self.scene['objects'][0]['faces'][0][0] = -1
        with self.assertRaises(ValueError):
            plate.validate(self.scene)
