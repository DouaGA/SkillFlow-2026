#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
GÉNÉRATEUR DE FORMATIONS POUR TOUS LES DOMAINES
Crée des formations complètes pour chaque sujet dans le dossier data/00_raw/formations_ia/
"""

import json
import os
from pathlib import Path
from datetime import datetime

# =============================================================
# TEMPLATES PAR TYPE DE DOMAINE
# =============================================================

class TemplateFormation:
    """Génère des formations adaptées au type de domaine"""
    
    @staticmethod
    def formation_informatique(sujet):
        """Template pour sujets informatiques (Python, Django, etc.)"""
        return {
            "titre": f"{sujet.upper()} — Formation Complète",
            "description": f"Maîtrisez {sujet} de A à Z. Cette formation vous guide des fondamentaux jusqu'aux concepts avancés avec des exercices pratiques et des projets concrets.",
            "chapitres": [
                {
                    "titre": "Fondamentaux",
                    "sections": [
                        (f"Introduction à {sujet}",
                         f"{sujet} est une technologie incontournable dans le développement moderne. Ce module vous présente les bases.",
                         f"# Installation de {sujet}\n# Vérification de l'environnement\n# Premier programme\nprint('Hello {sujet}')"),
                        (f"Syntaxe de base",
                         f"Les éléments fondamentaux de {sujet} : variables, types, structures de contrôle.",
                         f"# Variables\nnom = 'exemple'\n# Condition\nif condition:\n    print('OK')\n# Boucle\nfor i in range(10):\n    print(i)")
                    ],
                    "exercices": [
                        {
                            "titre": "Premiers pas avec {sujet}",
                            "difficulte": "Débutant",
                            "duree": "30 min",
                            "enonce": f"Écrivez un programme simple qui affiche 'Hello World' avec {sujet}.",
                            "solution": f"print('Hello World')  # Pour Python\nconsole.log('Hello World')  # Pour JS"
                        }
                    ],
                    "erreurs": ["Erreurs de syntaxe courantes", "Mauvaises pratiques d'organisation du code"],
                    "objectifs": [f"Comprendre les bases de {sujet}", f"Écrire des programmes simples avec {sujet}"],
                    "concepts_cles": ["variables", "fonctions", "structures de contrôle", "syntaxe"]
                },
                {
                    "titre": "Concepts Avancés",
                    "sections": [
                        (f"Programmation avancée en {sujet}",
                         f"Approfondissez vos connaissances avec les concepts avancés de {sujet}.",
                         f"# Classes et objets\nclass MaClasse:\n    pass\n# Gestion des exceptions\ntry:\n    pass\nexcept:\n    pass"),
                        (f"Bonnes pratiques",
                         f"Écrire du code propre, maintenable et performant avec {sujet}.",
                         f"# Principes SOLID\n# Tests unitaires\n# Documentation")
                    ],
                    "exercices": [
                        {
                            "titre": "Projet intermédiaire",
                            "difficulte": "Intermédiaire",
                            "duree": "90 min",
                            "enonce": f"Créez une petite application qui utilise les concepts avancés de {sujet}.",
                            "solution": f"# Structure modulaire\n# Tests\n# Documentation"
                        }
                    ],
                    "erreurs": ["Mauvaise gestion de la mémoire", "Absence de tests", "Code non documenté"],
                    "objectifs": [f"Maîtriser les concepts avancés de {sujet}", "Appliquer les bonnes pratiques"],
                    "concepts_cles": ["POO", "exceptions", "tests", "documentation", "design patterns"]
                }
            ],
            "quiz": [
                (f"Quels sont les types de données de base en {sujet} ?",
                 f"Les types de base incluent les nombres, chaînes, booléens et structures de données (listes, dictionnaires)."),
                (f"Comment gérer les erreurs en {sujet} ?",
                 f"Avec des blocs try/except/catch pour capturer et traiter les exceptions.")
            ],
            "plan_jours": [
                ("Jour 1", f"Introduction et installation de {sujet}", []),
                ("Jour 2", "Syntaxe de base et structures", []),
                ("Jour 3", "Fonctions et modules", []),
                ("Jour 4", "Programmation orientée objet", []),
                ("Jour 5", "Gestion des erreurs et tests", []),
                ("Jour 6", "Projet pratique", []),
                ("Jour 7", "Finalisation et documentation", [])
            ]
        }
    
    @staticmethod
    def formation_artisanat(sujet):
        """Template pour sujets artisanaux (boulangerie, coiffure, etc.)"""
        return {
            "titre": f"{sujet.upper()} — Formation Professionnelle",
            "description": f"Formation complète en {sujet}. Apprenez les techniques professionnelles, les gestes essentiels et développez votre expertise.",
            "chapitres": [
                {
                    "titre": "Les Fondamentaux",
                    "sections": [
                        (f"Introduction à {sujet}",
                         f"{sujet} est un métier d'art qui demande rigueur, précision et créativité. Découvrez les bases.",
                         f"# Matériel nécessaire\n- Outils de base\n- Ingrédients / Produits\n- Équipement professionnel"),
                        (f"Les techniques de base",
                         f"Les gestes fondamentaux pour débuter en {sujet}.",
                         f"# Étape 1 : Préparation\n# Étape 2 : Mise en œuvre\n# Étape 3 : Finition\n# Étape 4 : Contrôle qualité")
                    ],
                    "exercices": [
                        {
                            "titre": f"Première réalisation en {sujet}",
                            "difficulte": "Débutant",
                            "duree": "45 min",
                            "enonce": f"Réalisez une première création simple en appliquant les techniques de base de {sujet}.",
                            "solution": f"Suivre les étapes : préparation, réalisation, contrôle, ajustement."
                        }
                    ],
                    "erreurs": ["Mauvais dosage / proportion", "Temps de repos / séchage insuffisant", "Mauvaise température / conditions"],
                    "objectifs": [f"Maîtriser les bases de {sujet}", f"Connaître le matériel et les produits"],
                    "concepts_cles": ["matériel", "techniques", "précision", "qualité"]
                },
                {
                    "titre": "Techniques Avancées",
                    "sections": [
                        (f"Perfectionnement en {sujet}",
                         f"Approfondissez vos compétences avec des techniques professionnelles.",
                         f"# Technique avancée 1\n# Technique avancée 2\n# Finitions professionnelles"),
                        (f"Création et innovation",
                         f"Développez votre créativité et créez vos propres réalisations.",
                         f"# Recherche d'inspiration\n# Développement de recettes\n# Personnalisation")
                    ],
                    "exercices": [
                        {
                            "titre": f"Création originale",
                            "difficulte": "Avancé",
                            "duree": "2h",
                            "enonce": f"Créez une réalisation originale en {sujet} en combinant plusieurs techniques.",
                            "solution": f"Planifier, réaliser, documenter, analyser les résultats."
                        }
                    ],
                    "erreurs": ["Complexifier inutilement", "Négliger les finitions", "Manque de contrôle qualité"],
                    "objectifs": [f"Maîtriser les techniques avancées", "Développer sa créativité"],
                    "concepts_cles": ["techniques avancées", "créativité", "innovation", "qualité"]
                }
            ],
            "quiz": [
                (f"Quelles sont les qualités essentielles pour réussir en {sujet} ?",
                 f"La rigueur, la précision, la créativité et la patience sont essentielles."),
                (f"Comment garantir la qualité de ses réalisations ?",
                 f"En respectant les protocoles, en contrôlant chaque étape et en pratiquant régulièrement.")
            ],
            "plan_jours": [
                ("Jour 1", f"Introduction et découverte de {sujet}", []),
                ("Jour 2", "Matériel et produits", []),
                ("Jour 3", "Techniques de base", []),
                ("Jour 4", "Premières réalisations", []),
                ("Jour 5", "Perfectionnement", []),
                ("Jour 6", "Techniques avancées", []),
                ("Jour 7", "Projet final et évaluation", [])
            ]
        }
    
    @staticmethod
    def formation_business(sujet):
        """Template pour sujets business (marketing, management, etc.)"""
        return {
            "titre": f"{sujet.upper()} — Formation Professionnelle",
            "description": f"Formation complète en {sujet}. Développez vos compétences stratégiques et opérationnelles.",
            "chapitres": [
                {
                    "titre": "Fondamentaux",
                    "sections": [
                        (f"Introduction à {sujet}",
                         f"{sujet} est un domaine stratégique qui nécessite une bonne compréhension des concepts clés.",
                         f"# Définition et périmètre\n# Enjeux et objectifs\n# Acteurs et parties prenantes"),
                        (f"Concepts clés",
                         f"Les notions fondamentales à maîtriser en {sujet}.",
                         f"# Concept 1 : Définition\n# Concept 2 : Applications\n# Concept 3 : Bonnes pratiques")
                    ],
                    "exercices": [
                        {
                            "titre": f"Analyse de cas en {sujet}",
                            "difficulte": "Intermédiaire",
                            "duree": "60 min",
                            "enonce": f"Analysez un cas concret et proposez des recommandations stratégiques.",
                            "solution": f"Diagnostic → Analyse → Recommandations → Plan d'action"
                        }
                    ],
                    "erreurs": ["Manque de données / informations", "Approche trop théorique", "Absence de plan d'action"],
                    "objectifs": [f"Comprendre les fondamentaux de {sujet}", f"Savoir analyser une situation"],
                    "concepts_cles": ["stratégie", "analyse", "planification", "performance"]
                },
                {
                    "titre": "Mise en pratique",
                    "sections": [
                        (f"Outils et méthodes",
                         f"Les outils essentiels pour mettre en œuvre une stratégie en {sujet}.",
                         f"# Outil 1 : Description\n# Outil 2 : Utilisation\n# Outil 3 : Analyse"),
                        (f"Évaluation et optimisation",
                         f"Mesurer la performance et optimiser ses actions.",
                         f"# KPIs et indicateurs\n# Tableaux de bord\n# Amélioration continue")
                    ],
                    "exercices": [
                        {
                            "titre": f"Élaboration d'un plan d'action",
                            "difficulte": "Avancé",
                            "duree": "2h",
                            "enonce": f"Créez un plan d'action complet pour un projet en {sujet}.",
                            "solution": f"Objectifs → Actions → Ressources → Calendrier → Indicateurs"
                        }
                    ],
                    "erreurs": ["Objectifs trop flous", "Ressources sous-estimées", "Absence de suivi"],
                    "objectifs": [f"Savoir utiliser les outils", f"Maîtriser l'évaluation de la performance"],
                    "concepts_cles": ["outils", "indicateurs", "performance", "optimisation"]
                }
            ],
            "quiz": [
                (f"Quels sont les indicateurs clés en {sujet} ?",
                 f"Les indicateurs varient selon le domaine, mais incluent généralement la performance, la qualité et l'efficacité."),
                (f"Comment assurer le succès d'un projet en {sujet} ?",
                 f"Par une bonne planification, des objectifs clairs et un suivi rigoureux.")
            ],
            "plan_jours": [
                ("Jour 1", f"Introduction et concepts clés de {sujet}", []),
                ("Jour 2", "Analyse et diagnostic", []),
                ("Jour 3", "Stratégie et planification", []),
                ("Jour 4", "Outils et méthodes", []),
                ("Jour 5", "Mise en œuvre", []),
                ("Jour 6", "Évaluation et optimisation", []),
                ("Jour 7", "Projet final et présentation", [])
            ]
        }
    
    @staticmethod
    def formation_langues(sujet):
        """Template pour sujets linguistiques (anglais, espagnol, etc.)"""
        return {
            "titre": f"{sujet.upper()} — Formation Linguistique",
            "description": f"Formation complète en {sujet}. Développez vos compétences à l'oral et à l'écrit.",
            "chapitres": [
                {
                    "titre": "Bases linguistiques",
                    "sections": [
                        (f"Alphabet et prononciation",
                         f"Maîtrisez la prononciation et l'écriture en {sujet}.",
                         f"# Alphabet\n# Sons et phonèmes\n# Accentuation"),
                        (f"Grammaire essentielle",
                         f"Les bases grammaticales pour communiquer en {sujet}.",
                         f"# Verbes et conjugaisons\n# Articles et déterminants\n# Structure de phrases")
                    ],
                    "exercices": [
                        {
                            "titre": f"Exercices de prononciation",
                            "difficulte": "Débutant",
                            "duree": "30 min",
                            "enonce": f"Pratiquez les sons difficiles en {sujet}.",
                            "solution": f"Répétez les mots, enregistrez-vous, comparez."
                        }
                    ],
                    "erreurs": ["Mauvaise prononciation", "Confusion grammaticale", "Faux amis"],
                    "objectifs": [f"Maîtriser la prononciation", f"Comprendre la grammaire de base"],
                    "concepts_cles": ["prononciation", "grammaire", "vocabulaire", "phrases"]
                },
                {
                    "titre": "Communication",
                    "sections": [
                        (f"Conversation courante",
                         f"Dialoguer dans les situations quotidiennes en {sujet}.",
                         f"# Salutations et présentations\n# Situations courantes\n# Expressions utiles"),
                        (f"Expression écrite",
                         f"Écrire des messages et des textes en {sujet}.",
                         f"# Structure d'un message\n# Formules de politesse\n# Mise en page")
                    ],
                    "exercices": [
                        {
                            "titre": f"Dialogue simulé",
                            "difficulte": "Intermédiaire",
                            "duree": "45 min",
                            "enonce": f"Simulez une conversation professionnelle en {sujet}.",
                            "solution": f"Préparez vos phrases, pratiquez, corrigez."
                        }
                    ],
                    "erreurs": ["Traduction littérale", "Registre de langue inapproprié", "Formules incorrectes"],
                    "objectifs": [f"Communiquer en situation courante", f"Écrire des messages simples"],
                    "concepts_cles": ["conversation", "expression écrite", "formules", "registre"]
                }
            ],
            "quiz": [
                (f"Comment améliorer sa prononciation en {sujet} ?",
                 f"En écoutant des locuteurs natifs, en répétant et en s'enregistrant."),
                (f"Quelles sont les erreurs courantes en {sujet} ?",
                 f"Les faux amis, la traduction littérale et les confusions grammaticales.")
            ],
            "plan_jours": [
                ("Jour 1", f"Alphabet, prononciation, salutations", []),
                ("Jour 2", "Grammaire essentielle", []),
                ("Jour 3", "Vocabulaire de base", []),
                ("Jour 4", "Situations courantes", []),
                ("Jour 5", "Expression écrite", []),
                ("Jour 6", "Expression orale", []),
                ("Jour 7", "Simulation et évaluation", [])
            ]
        }
    
    @staticmethod
    def formation_sciences(sujet):
        """Template pour sujets scientifiques (maths, physique, etc.)"""
        return {
            "titre": f"{sujet.upper()} — Formation Scientifique",
            "description": f"Formation complète en {sujet}. Comprenez les concepts fondamentaux et apprenez à les appliquer.",
            "chapitres": [
                {
                    "titre": "Concepts fondamentaux",
                    "sections": [
                        (f"Introduction à {sujet}",
                         f"{sujet} est une discipline scientifique qui étudie...",
                         f"# Définitions\n# Grandeurs et unités\n# Lois fondamentales"),
                        (f"Principes de base",
                         f"Les principes fondamentaux à maîtriser.",
                         f"# Principe 1\n# Principe 2\n# Applications")
                    ],
                    "exercices": [
                        {
                            "titre": f"Exercices d'application",
                            "difficulte": "Débutant",
                            "duree": "45 min",
                            "enonce": f"Résolvez des problèmes simples appliquant les principes de {sujet}.",
                            "solution": f"Formules → Calculs → Vérification → Conclusion"
                        }
                    ],
                    "erreurs": ["Confusion des unités", "Erreurs de calcul", "Oubli des conditions"],
                    "objectifs": [f"Comprendre les concepts fondamentaux", f"Savoir appliquer les formules"],
                    "concepts_cles": ["lois", "formules", "unités", "calculs"]
                },
                {
                    "titre": "Applications avancées",
                    "sections": [
                        (f"Problèmes complexes",
                         f"Résoudre des problèmes avancés en {sujet}.",
                         f"# Analyse du problème\n# Modélisation\n# Résolution\n# Vérification"),
                        (f"Cas pratiques",
                         f"Applications concrètes dans le monde réel.",
                         f"# Cas 1\n# Cas 2\n# Cas 3")
                    ],
                    "exercices": [
                        {
                            "titre": f"Problème complexe",
                            "difficulte": "Avancé",
                            "duree": "90 min",
                            "enonce": f"Résolvez un problème complexe nécessitant plusieurs concepts.",
                            "solution": f"Démarche méthodique → Application → Résultats → Analyse"
                        }
                    ],
                    "erreurs": ["Mauvaise modélisation", "Approximations abusives", "Vérification insuffisante"],
                    "objectifs": [f"Résoudre des problèmes complexes", f"Modéliser des situations réelles"],
                    "concepts_cles": ["modélisation", "analyse", "résolution", "validation"]
                }
            ],
            "quiz": [
                (f"Quelles sont les erreurs courantes en {sujet} ?",
                 f"Les erreurs d'unités, les approximations et l'oubli des conditions limites."),
                (f"Comment valider ses résultats ?",
                 f"Par la cohérence des ordres de grandeur, le contrôle des unités et la vérification des conditions.")
            ],
            "plan_jours": [
                ("Jour 1", f"Concepts fondamentaux", []),
                ("Jour 2", "Grandeurs et unités", []),
                ("Jour 3", "Lois et formules", []),
                ("Jour 4", "Applications simples", []),
                ("Jour 5", "Problèmes complexes", []),
                ("Jour 6", "Modélisation", []),
                ("Jour 7", "Projet final", [])
            ]
        }


# =============================================================
# CLASSIFICATION DES SUJETS PAR CATÉGORIE
# =============================================================

CATEGORIES = {
    "informatique": {
        "mots_cles": ["python", "django", "javascript", "react", "vue", "angular", "java", "php", "sql", "mongodb", "docker", "kubernetes", "git", "programmation", "code", "devops", "cloud", "data", "machine learning", "ia", "ai", "deep learning"],
        "template": TemplateFormation.formation_informatique
    },
    "artisanat": {
        "mots_cles": ["boulangerie", "pâtisserie", "cuisine", "coiffure", "esthétique", "menuiserie", "électricité", "plomberie", "maçonnerie", "peinture", "artisanat"],
        "template": TemplateFormation.formation_artisanat
    },
    "business": {
        "mots_cles": ["marketing", "management", "gestion", "finance", "comptabilité", "rh", "ressources humaines", "commerce", "vente", "négociation", "stratégie", "leadership", "project management"],
        "template": TemplateFormation.formation_business
    },
    "langues": {
        "mots_cles": ["anglais", "espagnol", "français", "allemand", "italien", "arabe", "chinois", "langue", "linguistique"],
        "template": TemplateFormation.formation_langues
    },
    "sciences": {
        "mots_cles": ["mathématiques", "maths", "physique", "chimie", "biologie", "statistiques", "algèbre", "géométrie", "probabilités"],
        "template": TemplateFormation.formation_sciences
    }
}

# =============================================================
# LISTE COMPLÈTE DES SUJETS À GÉNÉRER
# =============================================================

SUJETS_A_GENERER = [
    # INFORMATIQUE
    "python", "django", "javascript", "react", "vue", "angular", "java", "php", 
    "sql", "mongodb", "docker", "kubernetes", "git", "machine learning", "deep learning",
    "data science", "devops", "cloud computing", "cybersécurité", "blockchain",
    
    # ARTISANAT
    "boulangerie", "pâtisserie", "cuisine", "coiffure", "menuiserie", "électricité",
    "plomberie", "maçonnerie", "peinture", "couture", "jardinage",
    
    # BUSINESS
    "marketing digital", "gestion de projet", "finance", "comptabilité", "ressources humaines",
    "management", "commerce international", "vente", "négociation", "stratégie d'entreprise",
    
    # LANGUES
    "anglais", "espagnol", "allemand", "italien", "arabe", "chinois",
    
    # SCIENCES
    "mathématiques", "physique", "chimie", "biologie", "statistiques",
    
    # AUTRES
    "photographie", "graphisme", "design", "musique", "théâtre", "sport"
]

# =============================================================
# FONCTION PRINCIPALE DE GÉNÉRATION
# =============================================================

def determiner_categorie(sujet):
    """Détermine la catégorie d'un sujet"""
    sujet_lower = sujet.lower()
    for categorie, info in CATEGORIES.items():
        for mot in info["mots_cles"]:
            if mot in sujet_lower or sujet_lower in mot:
                return categorie
    return "business"  # Catégorie par défaut

def generer_formation(sujet):
    """Génère une formation complète pour un sujet"""
    categorie = determiner_categorie(sujet)
    template = CATEGORIES[categorie]["template"]
    
    # Appeler le template approprié
    formation = template(sujet)
    
    # Nettoyer les placeholders
    formation["titre"] = formation["titre"].replace("{sujet}", sujet.upper())
    formation["description"] = formation["description"].replace("{sujet}", sujet)
    
    # Nettoyer les chapitres
    for chapitre in formation["chapitres"]:
        for section in chapitre["sections"]:
            section = list(section)
            section[0] = section[0].replace("{sujet}", sujet)
            section[1] = section[1].replace("{sujet}", sujet)
            section[2] = section[2].replace("{sujet}", sujet)
    
    for exercice in chapitre["exercices"]:
        exercice["titre"] = exercice["titre"].replace("{sujet}", sujet)
        exercice["enonce"] = exercice["enonce"].replace("{sujet}", sujet)
        exercice["solution"] = exercice["solution"].replace("{sujet}", sujet)
    
    for i, obj in enumerate(chapitre["objectifs"]):
        chapitre["objectifs"][i] = obj.replace("{sujet}", sujet)
    
    for i, concept in enumerate(chapitre["concepts_cles"]):
        chapitre["concepts_cles"][i] = concept.replace("{sujet}", sujet)
    
    # Nettoyer le quiz
    for i, (q, r) in enumerate(formation["quiz"]):
        formation["quiz"][i] = (q.replace("{sujet}", sujet), r.replace("{sujet}", sujet))
    
    # Nettoyer le plan
    for i, (jour, theme, competences) in enumerate(formation["plan_jours"]):
        formation["plan_jours"][i] = (jour, theme.replace("{sujet}", sujet), competences)
    
    return formation

# =============================================================
# EXÉCUTION PRINCIPALE
# =============================================================

def main():
    print("=" * 60)
    print("GÉNÉRATEUR DE FORMATIONS POUR TOUS LES DOMAINES")
    print("=" * 60)
    
    # Créer le dossier de sortie
    dossier_sortie = Path("data/00_raw/formations_ia")
    dossier_sortie.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📁 Dossier de sortie: {dossier_sortie}")
    print(f"📚 {len(SUJETS_A_GENERER)} formations à générer\n")
    
    formations_generees = 0
    
    for sujet in SUJETS_A_GENERER:
        try:
            print(f"🔄 Génération: {sujet}...", end=" ")
            
            # Générer la formation
            formation = generer_formation(sujet)
            
            # Nom du fichier
            nom_fichier = f"{sujet.replace(' ', '_')}.json"
            chemin_fichier = dossier_sortie / nom_fichier
            
            # Sauvegarder
            with open(chemin_fichier, 'w', encoding='utf-8') as f:
                json.dump(formation, f, ensure_ascii=False, indent=2)
            
            formations_generees += 1
            print(f"✅ ({len(json.dumps(formation))} caractères)")
            
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    print("\n" + "=" * 60)
    print(f"✅ {formations_generees} formations générées avec succès!")
    print(f"📁 Dossier: {dossier_sortie}")
    print("=" * 60)
    
    # Afficher un aperçu
    print("\n📋 APERÇU DES FICHIERS GÉNÉRÉS:")
    fichiers = list(dossier_sortie.glob("*.json"))
    for f in fichiers[:10]:
        size = f.stat().st_size
        print(f"   - {f.name} ({size:,} octets)")
    if len(fichiers) > 10:
        print(f"   ... et {len(fichiers) - 10} autres fichiers")

if __name__ == "__main__":
    main()