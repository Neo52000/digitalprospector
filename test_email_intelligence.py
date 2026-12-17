import unittest
from email_intelligence import draft
class DraftTests(unittest.TestCase):
    def test_draft(self):
        r=draft("Entreprise","Expéditeur","Offre","Pertinence","Répondez STOP pour vous opposer.")
        self.assertIn("STOP",r["body"])
        self.assertEqual(r["status"],"à vérifier avant envoi")
    def test_missing(self):
        with self.assertRaises(ValueError):
            draft("Entreprise","Expéditeur","Offre","Pertinence","")
