"""Moteur local de prospection B2B."""
import argparse
import csv
import json
import sqlite3
import urllib.parse
import urllib.request
from pathlib import Path

def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS leads (
        siren TEXT PRIMARY KEY, name TEXT NOT NULL, city TEXT,
        activity TEXT, source TEXT NOT NULL, status TEXT DEFAULT 'nouveau',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS exclusions (siren TEXT PRIMARY KEY);
    """)
    return db

def search_params(query, page=1, department="", activity=""):
    if not (query.strip() or department.strip() or activity.strip()) or not 1 <= page <= 100:
        raise ValueError("Recherche ou page invalide")
    params = {"page": page, "per_page": 20, "etat_administratif": "A"}
    for key, value in (("q",query),("departement",department),("activite_principale",activity)):
        if value.strip():
            params[key] = value.strip()
    return params

def search(query, page=1, department="", activity=""):
    params = urllib.parse.urlencode(search_params(query,page,department,activity))
    url = "https://recherche-entreprises.api.gouv.fr/search?" + params
    request = urllib.request.Request(url, headers={"User-Agent": "DigitalProspector/0.1"})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response).get("results", [])

def save(db, rows):
    count = 0
    with db:
        for row in rows:
            siren = str(row.get("siren", ""))
            name = row.get("nom_complet") or row.get("name")
            if len(siren) != 9 or not siren.isascii() or not siren.isdigit() or not name:
                continue
            if row.get("statut_diffusion") in ("P", "N") or row.get("etat_administratif") == "C":
                continue
            city = (row.get("siege") or {}).get("libelle_commune") or row.get("city")
            cur = db.execute("""INSERT OR IGNORE INTO leads(siren,name,city,activity,source)
                SELECT ?,?,?,?,? WHERE NOT EXISTS (SELECT 1 FROM exclusions WHERE siren=?)""",
                (siren, name, city, row.get("activite_principale") or row.get("activity"),
                 row.get("source") or "Annuaire des entreprises", siren))
            count += cur.rowcount
    return count

def exclude(db, siren):
    with db:
        db.execute("INSERT OR IGNORE INTO exclusions VALUES (?)", (siren,))
        db.execute("DELETE FROM leads WHERE siren=?", (siren,))

def export(db, path):
    def safe(value):
        s = str(value or "")
        return "'" + s if s.lstrip().startswith(("=", "+", "-", "@")) or s.startswith(("\t","\r","\n")) else s
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["siren","name","city","activity","source","status"])
        for row in db.execute("SELECT siren,name,city,activity,source,status FROM leads ORDER BY name"):
            writer.writerow([safe(v) for v in row])

def main():
    parser = argparse.ArgumentParser(description="DigitalProspector")
    parser.add_argument("--db", default="prospects.sqlite3")
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--page", type=int, default=1)
    i = sub.add_parser("import")
    i.add_argument("path", type=Path)
    e = sub.add_parser("export")
    e.add_argument("path", type=Path)
    x = sub.add_parser("exclude")
    x.add_argument("siren")
    sub.add_parser("list")
    args = parser.parse_args()
    db = connect(args.db)
    try:
        if args.command == "search":
            print(save(db, search(args.query, args.page)), "entreprises ajoutées")
        elif args.command == "import":
            with args.path.open(encoding="utf-8-sig", newline="") as f:
                print(save(db, ({**r, "source": "Import CSV"} for r in csv.DictReader(f, delimiter=";"))))
        elif args.command == "export":
            export(db, args.path)
        elif args.command == "exclude":
            exclude(db, args.siren)
        else:
            for row in db.execute("SELECT siren,name,city FROM leads ORDER BY name"):
                print(*row, sep=" | ")
    finally:
        db.close()

if __name__ == "__main__":
    main()
