import unittest
from prospector import connect,save,exclude
from profiles import initialize,enrich,record_website
class ProfileTests(unittest.TestCase):
    def test_profile(self):
        db=connect(":memory:")
        self.addCleanup(db.close)
        initialize(db)
        row={"siren":"123456789","nom_complet":"Test","siege":{"departement":"52"}}
        save(db,[row])
        enrich(db,[row])
        self.assertEqual(db.execute("SELECT department FROM profiles").fetchone()[0],"52")
        self.assertEqual(record_website(db,row["siren"],"https://example.org","Validation manuelle"),1)
        exclude(db,row["siren"])
        self.assertEqual(db.execute("SELECT COUNT(*) FROM profiles").fetchone()[0],0)
        self.assertEqual(record_website(db,row["siren"],"https://example.org","Test"),0)
