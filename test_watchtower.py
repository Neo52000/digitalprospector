import unittest
import tempfile
import sqlite3
from pathlib import Path
from prospector import connect,save
from crm import initialize
from watchtower import health,backup
class WatchtowerTests(unittest.TestCase):
    def test_backup(self):
        db=connect(":memory:")
        self.addCleanup(db.close)
        initialize(db)
        save(db,[{"siren":"123456789","name":"Test"}])
        self.assertEqual(health(db)["prospects"],1)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"backup.sqlite3"
            backup(db,p)
            with self.assertRaises(FileExistsError):
                backup(db,p)
            copy=sqlite3.connect(p)
            try:
                self.assertEqual(copy.execute("SELECT COUNT(*) FROM leads").fetchone()[0],1)
            finally:
                copy.close()
