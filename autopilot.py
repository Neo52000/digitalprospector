"""Recherche bornée, prévisualisation puis import explicitement validé."""
import time
from prospector import search,save
from profiles import enrich

def preview(query,department="",activity="",pages=3,fetch=search,pause=time.sleep):
    if not 1<=pages<=10:
        raise ValueError("Nombre de pages autorisé : 1 à 10")
    unique={}
    for page in range(1,pages+1):
        if page>1:
            pause(1)
        rows=fetch(query,page,department,activity)
        if not rows:
            break
        for row in rows:
            siren=str(row.get("siren",""))
            if len(siren)==9 and siren.isascii() and siren.isdigit() and row.get("statut_diffusion") not in ("P","N") and row.get("etat_administratif")!="C":
                unique.setdefault(siren,row)
        if len(rows)<20:
            break
    return list(unique.values())

def commit_preview(db,rows):
    count=save(db,rows)
    enrich(db,rows)
    return count
