import unittest
from prospector import search_params
class SearchTests(unittest.TestCase):
    def test_filters(self):
        p=search_params("",2,"52","47.62Z")
        self.assertEqual(p["departement"],"52")
        self.assertEqual(p["page"],2)
        self.assertEqual(p["activite_principale"],"47.62Z")
    def test_empty(self):
        with self.assertRaises(ValueError):
            search_params("")
