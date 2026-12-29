"""Opt in to an actual local Cycles and FFmpeg round trip."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.environ.get('CA_INTEGRATION') == '1', 'Set CA_INTEGRATION=1')
class CyclesCLI(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            scene = json.loads((ROOT / 'examples/inlay.json').read_text())
            scene.update(frames=3, samples=3, size=[96,80])
            scene['objects'][1] = dict(shape='mesh', xy=[.6,0], material='brass',
                scale=.75, degrees_per_second=120,
                vertices=[[-.5,-.5,0],[.5,-.5,0],[0,.5,0],[0,0,1]],
                faces=[[2,1,0],[0,1,3],[1,2,3],[2,0,3]])
            config = work / 'scene.json'
            config.write_text(json.dumps(scene))
            plate = work / 'plate.png'
            Image.new('RGB', (128,128), '#795331').save(plate)
            for dest, flags in [('still', ['--frame','1','--passes']), ('clip', ['--motion'])]:
                subprocess.run([sys.executable,'-B',str(ROOT/'tools/plate.py'),str(config),
                                str(work/dest),'--plate',str(plate),'--at','16','30',*flags],
                               check=True)
            self.assertEqual(len(list((work/'still').glob('*.exr'))), 3)
            frame = 'frame-00001.png'
            self.assertEqual((work/'still'/frame).read_bytes(), (work/'clip'/frame).read_bytes())
            with Image.open(work/'clip'/frame) as im:
                self.assertEqual(im.getpixel((0,0)), (121,83,49))
            outputs = json.loads((work/'clip/manifest.json').read_text())['outputs']
            self.assertIn('motion.mp4', outputs)
            self.assertNotEqual(outputs[frame], outputs['frame-00000.png'])
