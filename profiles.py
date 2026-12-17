"""Fiches enrichies avec provenance et validation humaine."""
from urllib.parse import urlsplit
from enrichment import company_profile

def initialize(db):
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS profiles (
      siren TEXT PRIMARY KEY REFERENCES leads(siren) ON DELETE CASCADE,
      employee_band TEXT, employee_year TEXT, postal_code TEXT, department TEXT,
      website TEXT, website_source TEXT, verified_at TEXT,
      updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)

def enrich(db, rows):
    with db:
        for row in rows:
            p=company_profile(row)
            if not p["siren"] or row.get("statut_diffusion") in ("P","N") or row.get("etat_administratif")=="C":
                continue
            db.execute("""INSERT INTO profiles(siren,employee_band,employee_year,postal_code,department)
            SELECT ?,?,?,?,? WHERE EXISTS(SELECT 1 FROM leads WHERE siren=?)
            AND NOT EXISTS(SELECT 1 FROM exclusions WHERE siren=?)
            ON CONFLICT(siren) DO UPDATE SET employee_band=excluded.employee_band,
            employee_year=excluded.employee_year,postal_code=excluded.postal_code,
            department=excluded.department,updated_at=CURRENT_TIMESTAMP""",
            (p["siren"],p["employee_band"],p["employee_year"],p["postal_code"],p["department"],p["siren"],p["siren"]))

def record_website(db,siren,url,source):
    parsed=urlsplit(url)
    if parsed.scheme not in ("http","https") or not parsed.hostname or parsed.username or parsed.password or not source.strip():
        raise ValueError("URL publique et provenance obligatoires")
    with db:
        return db.execute("""INSERT INTO profiles(siren,website,website_source,verified_at)
        SELECT ?,?,?,CURRENT_TIMESTAMP WHERE EXISTS(SELECT 1 FROM leads WHERE siren=?)
        AND NOT EXISTS(SELECT 1 FROM exclusions WHERE siren=?)
        ON CONFLICT(siren) DO UPDATE SET website=excluded.website,website_source=excluded.website_source,
        verified_at=excluded.verified_at""",(siren,url,source,siren,siren)).rowcount
