"""Brouillons locaux uniquement, sans envoi ni adresse collectée."""
def draft(company, sender, offer, relevance, opt_out):
    values=[company,sender,offer,relevance,opt_out]
    if not all(isinstance(v,str) and v.strip() for v in values):
        raise ValueError("Tous les champs sont obligatoires")
    if any("\n" in v or "\r" in v for v in (company,sender)):
        raise ValueError("Identité invalide")
    return {
        "subject":f"Proposition professionnelle pour {company}",
        "body":f"Bonjour,\n\nJe représente {sender}.\n\n{relevance}\n\n{offer}\n\nSeriez-vous disponible pour en discuter ?\n\nCordialement,\n{sender}\n\n{opt_out}",
        "status":"à vérifier avant envoi",
    }
