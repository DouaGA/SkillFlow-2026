# ==============================================================================
# BASE DE DONNÉES DE FORMATIONS
# ==============================================================================
SUJETS_DATA = {
    "django": {
        "titre": "DJANGO — Framework Web Python",
        "description": "Framework web Python haute productivité, basé sur MVT. Utilisé par Instagram, Pinterest, Mozilla, NASA.",
        "chapitres": [
            {
                "titre": "Installation, Projet et Architecture MVT",
                "sections": [
                    {"titre": "Qu'est-ce que Django ?", "contenu": "Django est un framework web Python open-source créé en 2005..."},
                    {"titre": "Structure d'un projet Django", "contenu": "Un projet Django contient manage.py et un dossier de configuration..."}
                ],
                "exercices": [],
                "erreurs": [],
                "objectifs": [],
                "concepts_cles": []
            }
        ]
    },
    "python": {
        "titre": "PYTHON — Langage de Programmation Polyvalent",
        "description": "Python est un langage de haut niveau, lisible et polyvalent.",
        "chapitres": []
    }
}

ALIAS = {
    "js":"javascript","nodejs":"javascript","reactjs":"react","vuejs":"vue",
    "flask":"python","fastapi":"python","mysql":"sql","postgresql":"sql",
    "ml":"machine learning","ia":"machine learning","ai":"machine learning",
    "devops":"devops","docker":"devops",
    "aws":"cloud","azure":"cloud",
    "excel":"microsoft excel",
    "agile":"project management",
    "rh":"ressources humaines",
    "compta":"comptabilité",
    "ui":"ux/ui design","ux":"ux/ui design",
    "mkt":"marketing","seo":"marketing",
    "english":"anglais",
}

DOMAINES_ETENDUS = {
    "machine learning": {
        "domaine": "Intelligence Artificielle", "icone": "🤖",
        "description": "Apprentissage automatique : supervised, unsupervised, scikit-learn, déploiement.",
        "prerequis": "Python, mathématiques de base",
        "debouches": ["Data Scientist","ML Engineer"],
        "chapitres_titres": ["Fondamentaux ML","Algorithmes supervisés"],
        "competences": ["Implémenter des modèles"],
        "outils": ["scikit-learn","pandas"],
        "exercices_types": ["Classification iris"],
        "quiz_qa": [],
        "plan_jours_texte": []
    }
    # ... Les autres domaines seront ajoutés ou chargés dynamiquement
}

# RESSOURCES_REELLES (extrait de skillflow.py)
RESSOURCES_REELLES = {
    "python": {
        "youtube": [("Corey Schafer", "https://www.youtube.com/playlist?list=PL-osiE80TeTt2d9bfVyTiXJA-UTHn6WwU")],
        "docs": [("Documentation officielle", "https://docs.python.org/fr/3/")],
        "github": [], "cours": [], "livres": [], "pratique": []
    }
}
