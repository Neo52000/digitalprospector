import unittest
from autopilot import preview
class AutopilotTests(unittest.TestCase):
    def test_preview(self):
        def fetch(q,p,d,a):
            return [{"siren":"123456789"},{"siren":"123456789"},{"siren":"987654321","statut_diffusion":"P"}]
        self.assertEqual(len(preview("test",fetch=fetch)),1)
    def test_limit(self):
        with self.assertRaises(ValueError):
            preview("test",pages=11)
