import unittest
import tempfile
from pathlib import Path
from prospector import connect, save, exclude, export

class ProspectorTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.row = {"siren":"123456789","name":"Entreprise test"}

    def test_deduplication(self):
        self.assertEqual(save(self.db,[self.row,self.row]),1)

    def test_exclusion(self):
        save(self.db,[self.row])
        exclude(self.db,self.row["siren"])
        self.assertEqual(save(self.db,[self.row]),0)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM leads").fetchone()[0],0)

    def test_restricted(self):
        self.assertEqual(save(self.db,[dict(self.row,statut_diffusion="P")]),0)

    def test_csv_injection(self):
        save(self.db,[dict(self.row,name="=1+1")])
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"out.csv"
            export(self.db,p)
            self.assertIn("'=1+1",p.read_text(encoding="utf-8-sig"))

if __name__ == "__main__":
    unittest.main()
