import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
from manage import manage
from integrity import digest
from registry_core import build


class ManagerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'host'
        self.root.mkdir()
        self.repo = self.root.parent / 'registry'
        self.src = self.repo / 'skills' / 'sample'
        self.src.mkdir(parents=True)
        (self.src / 'SKILL.md').write_text('---\nname: sample\ndescription: Example\n---\n')
        self.target = self.root / 'sample'
        self.old = self.publish('first')

    def publish(self, value):
        (self.src / 'data').write_text(value)
        (self.repo / 'catalog.json').write_text(json.dumps(build(self.repo)))
        return digest(self.src)

    def apply(self, op):
        return manage(self.repo, op, 'sample', self.root, self.old)

    def test_lifecycle(self):
        self.apply('plan')
        self.assertFalse(self.target.exists())
        self.apply('install')
        self.apply('install')
        new = self.publish('second')
        self.apply('update')
        self.assertEqual(self.apply('verify')['sha256'], new)
        self.apply('rollback')
        self.assertEqual(digest(self.target), self.old)
        self.apply('update')
        self.assertEqual(digest(self.target), new)

    def test_preserves_local_edits(self):
        self.apply('install')
        (self.target / 'data').write_text('local')
        self.publish('second')
        for action in ['install', 'verify', 'update']:
            with self.assertRaises(ValueError):
                self.apply(action)
        self.assertEqual((self.target / 'data').read_text(), 'local')

    def test_recovery(self):
        self.apply('install')
        self.publish('second')
        rename = Path.rename

        def fail(stage, dest):
            if stage.name == 'stage':
                raise OSError('simulated failure')
            return rename(stage, dest)

        with patch.object(Path, 'rename', fail), self.assertRaises(OSError):
            self.apply('update')
        self.assertEqual(digest(self.target), self.old)

    def test_tampered_source(self):
        (self.src / 'data').unlink()
        with self.assertRaises(ValueError):
            self.apply('install')

    def test_unsafe_paths(self):
        with self.assertRaises(ValueError):
            manage(self.repo, 'install', '../sample', self.root)
        self.target.symlink_to(self.src)
        with self.assertRaises(ValueError):
            self.apply('install')
        (self.src / 'link').symlink_to(self.repo)
        with self.assertRaises(ValueError):
            build(self.repo)

    def test_real_packages(self):
        for entry in build(REPO)['skills']:
            slug = entry['id']
            manage(REPO, 'install', slug, self.root)
            manage(REPO, 'verify', slug, self.root)
        web = self.root / 'modern-web-guidance'
        index = (web / 'INDEX.md').read_text()
        guides = list(web.glob('guides/*/*.md'))
        self.assertEqual(len(guides), json.loads((web / 'upstream.json').read_text())['guides'])
        for guide in guides:
            self.assertIn(f"({guide.relative_to(web)})", index)
            self.assertNotIn('npx ', guide.read_text())
        self.assertIn('focus', (web / 'guides/ui-components/dialog.md').read_text())
