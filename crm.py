"""Campagnes indépendantes et suivi commercial local."""
from datetime import date

STATUSES = ("nouveau", "qualifié", "contacté", "réponse", "client", "clos")

def initialize(db):
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS campaigns (
        id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS campaign_leads (
        campaign_id INTEGER REFERENCES campaigns(id) ON DELETE CASCADE,
        siren TEXT REFERENCES leads(siren) ON DELETE CASCADE,
        status TEXT NOT NULL DEFAULT 'nouveau',
        next_action TEXT,
        PRIMARY KEY(campaign_id,siren)
    );
    """)

def create_campaign(db, name):
    name = name.strip()
    if not name:
        raise ValueError("Nom obligatoire")
    with db:
        return db.execute("INSERT INTO campaigns(name) VALUES (?)",(name,)).lastrowid

def add_lead(db, campaign_id, siren):
    with db:
        return db.execute("""INSERT OR IGNORE INTO campaign_leads(campaign_id,siren)
        SELECT ?,siren FROM leads WHERE siren=? AND NOT EXISTS
        (SELECT 1 FROM exclusions WHERE siren=?)""",(campaign_id,siren,siren)).rowcount

def update_status(db, campaign_id, siren, status, next_action=None):
    if status not in STATUSES:
        raise ValueError("Statut invalide")
    if next_action is not None:
        next_action=date.fromisoformat(next_action).isoformat()
    with db:
        return db.execute("UPDATE campaign_leads SET status=?,next_action=? WHERE campaign_id=? AND siren=?",
                          (status,next_action,campaign_id,siren)).rowcount

def due(db, today=None):
    today = today or date.today().isoformat()
    return db.execute("""SELECT c.name AS campaign,l.name,l.siren,cl.status,cl.next_action
    FROM campaign_leads cl JOIN campaigns c ON c.id=cl.campaign_id JOIN leads l ON l.siren=cl.siren
    WHERE cl.next_action<=? AND cl.status NOT IN ('clos','client')
    AND NOT EXISTS (SELECT 1 FROM exclusions e WHERE e.siren=l.siren)
    ORDER BY cl.next_action""",(today,)).fetchall()
