"""Extraction minimale des données publiques déjà présentes dans les résultats."""
def company_profile(row):
    head=row.get("siege") or {}
    return {
        "siren":row.get("siren"),
        "name":row.get("nom_complet"),
        "activity":row.get("activite_principale"),
        "employee_band":row.get("tranche_effectif_salarie"),
        "employee_year":row.get("annee_tranche_effectif_salarie"),
        "city":head.get("libelle_commune"),
        "postal_code":head.get("code_postal"),
        "department":head.get("departement"),
        "administrative_status":row.get("etat_administratif"),
        "source":"API Recherche d'entreprises",
    }
