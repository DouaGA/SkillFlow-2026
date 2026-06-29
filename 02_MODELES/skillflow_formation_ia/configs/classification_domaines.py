#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLASSIFICATION UNIVERSELLE DES DOMAINES
Pour intégration dans skillflow.py
"""

CLASSIFICATION_DOMAINES = {
    "pâtisserie": {
        "mots_cles": ["pâtisserie", "gâteau", "entremets", "chocolat", "macaron", "éclair", "tarte", "crème", "ganache"],
        "style": "metier_manuel",
        "description": "Art de la pâtisserie : techniques, recettes, créations"
    },
    "boulangerie": {
        "mots_cles": ["boulangerie", "pain", "baguette", "viennoiserie", "croissant", "farine", "levain", "levure"],
        "style": "metier_manuel",
        "description": "Fabrication du pain et viennoiseries"
    },
    "cuisine": {
        "mots_cles": ["cuisine", "restaurant", "chef", "recette", "cuisson", "gastronomie", "plat", "sauce"],
        "style": "metier_manuel",
        "description": "Techniques culinaires et gastronomie"
    },
    "coiffure": {
        "mots_cles": ["coiffure", "coiffeur", "coupe", "coloration", "coiffage", "cheveux", "brushing"],
        "style": "metier_manuel",
        "description": "Techniques de coiffure et coloration"
    },
    "esthétique": {
        "mots_cles": ["esthétique", "beauté", "soin", "visage", "corps", "massage", "épilation", "maquillage"],
        "style": "metier_manuel",
        "description": "Soins esthétiques et beauté"
    },
    "sport": {
        "mots_cles": ["sport", "fitness", "musculation", "coaching", "entraînement", "yoga", "pilates"],
        "style": "sport",
        "description": "Entraînement sportif et coaching"
    },
    "marketing": {
        "mots_cles": ["marketing", "seo", "sea", "réseaux sociaux", "publicité", "content", "branding"],
        "style": "gestion",
        "description": "Stratégies marketing et communication"
    },
    "droit": {
        "mots_cles": ["droit", "loi", "juridique", "contrat", "justice", "avocat", "code", "réglementation"],
        "style": "droit",
        "description": "Droit et réglementation"
    },
    "informatique": {
        "mots_cles": ["python", "javascript", "programmation", "code", "développement", "web", "application", "algorithme"],
        "style": "technique",
        "description": "Programmation et développement logiciel"
    },
    "langues": {
        "mots_cles": ["anglais", "espagnol", "arabe", "langue", "traduction", "grammaire", "vocabulaire"],
        "style": "langue",
        "description": "Apprentissage des langues"
    }
}

def detecter_domaine(requete):
    """Détecte le domaine d'une requête"""
    requete_lower = requete.lower()
    
    meilleur_score = 0
    meilleur_domaine = "général"
    meilleur_style = "generique"
    
    for domaine, data in CLASSIFICATION_DOMAINES.items():
        score = 0
        for mot_cle in data["mots_cles"]:
            if mot_cle in requete_lower:
                score += 1
        if score > meilleur_score:
            meilleur_score = score
            meilleur_domaine = domaine
            meilleur_style = data["style"]
    
    return meilleur_domaine, meilleur_style