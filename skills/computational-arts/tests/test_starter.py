import unittest, tempfile, hashlib, struct, sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'examples'))
from paper_landscape import render
class Starter(unittest.TestCase):
    def test_deterministic_image(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a.png',Path(d)/'b.png';render(a);render(b)
            self.assertEqual(hashlib.sha256(a.read_bytes()).digest(),hashlib.sha256(b.read_bytes()).digest())
            self.assertEqual(struct.unpack('>II',a.read_bytes()[16:24]),(960,540))
    def test_motion_changes_frames(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a.png',Path(d)/'b.png';render(a,0);render(b,1.5)
            self.assertNotEqual(a.read_bytes(),b.read_bytes())
    def test_routing(self):
        for p in ['core/brief.md','core/art-direction.md','core/scene.md','core/visual-gate.md','core/evidence.md','atelier/WORKFLOW.md','cinema/WORKFLOW.md','cinema/timeline.md','engines/README.md','research/SOURCES.md','benchmarks/PROTOCOL.md']:
            self.assertTrue((ROOT/p).is_file(),p)
        self.assertIn('common',json.loads((ROOT/'benchmarks/rubric.json').read_text()))
if __name__=='__main__':unittest.main()
