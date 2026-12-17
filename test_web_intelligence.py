import unittest
from web_intelligence import audit
class WebTests(unittest.TestCase):
    def test_missing(self):
        r=audit("<html><img src='x'></html>","http://example.org")
        self.assertIn("title",r["opportunities"])
        self.assertIn("alt_present",r["opportunities"])
    def test_valid(self):
        r=audit('<title>Test</title><meta name="description" content="Test"><meta name="viewport" content="width=device-width"><h1>Test</h1>',"https://example.org")
        self.assertEqual(r["opportunities"],[])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            audit("","file:///tmp/test")
