import unittest
from enrichment import company_profile
class EnrichmentTests(unittest.TestCase):
    def test_missing(self):
        self.assertIsNone(company_profile({})["employee_band"])
    def test_location(self):
        self.assertEqual(company_profile({"siege":{"departement":"52"}})["department"],"52")
