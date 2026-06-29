# 03_API/api_unifiee.py - Ajouter cet endpoint

from flask import app

from M4_TRADUCTION.traducteur import Traducteur

# Initialiser le traducteur (une seule fois)
traducteur = Traducteur()

@app.post("/api/traduire")
async def traduire(texte: str, cible: str = "en"):
    """
    Endpoint de traduction pour l'interface
    """
    resultat = traducteur.traduire(texte, cible)
    return resultat