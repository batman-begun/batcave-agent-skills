import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
from manage import manage


class RoutingTests(unittest.TestCase):
    def test_web_routes(self):
        design = 'hallmark-web-design'
        web = 'modern-web-guidance'
        for task, mode, ids in [
            ('new-ui', 'design', [design, web]),
            ('redesign', 'redesign', [design, web]),
            ('visual-audit', 'audit', [design]),
            ('browser-fix', 'technical', [web]),
            ('performance', 'technical', [web]),
            ('ux-audit', 'audit', [design, web]),
        ]:
            with self.subTest(task=task):
                plan = manage(REPO, 'route', task)
                self.assertEqual(plan['mode'], mode)
                self.assertEqual(plan['audit_only'], mode == 'audit')
                self.assertEqual([step['id'] for step in plan['steps']], ids)
                for step in plan['steps']:
                    self.assertTrue((REPO / step['entrypoint']).is_file())

    def test_unknown_task_does_not_default_to_redesign(self):
        with self.assertRaisesRegex(ValueError, 'Choose a route'):
            manage(REPO, 'route', 'mobile')

    def test_route_rejects_install_options(self):
        with self.assertRaisesRegex(ValueError, 'only a task ID'):
            manage(REPO, 'route', 'ux-audit', root=REPO)
