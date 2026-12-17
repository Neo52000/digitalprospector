"""Contrôles locaux et sauvegardes SQLite."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

def health(db):
    return {"integrity":db.execute("PRAGMA quick_check").fetchone()[0],
            "prospects":db.execute("SELECT COUNT(*) FROM leads").fetchone()[0],
            "exclusions":db.execute("SELECT COUNT(*) FROM exclusions").fetchone()[0],
            "campaigns":db.execute("SELECT COUNT(*) FROM campaigns").fetchone()[0],
            "checked_at":datetime.now(timezone.utc).isoformat()}

def backup(db, destination):
    path=Path(destination)
    with path.open("xb"):
        pass
    try:
        target=sqlite3.connect(path)
        try:
            db.backup(target)
            if target.execute("PRAGMA quick_check").fetchone()[0]!="ok":
                raise RuntimeError("Sauvegarde invalide")
        finally:
            target.close()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return path
