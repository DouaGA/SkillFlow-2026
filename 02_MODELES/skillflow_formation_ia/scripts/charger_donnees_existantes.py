#!/usr/bin/env python3
"""
Charge et utilise les données existantes dans SkillFlow
"""

import json
import os
from pathlib import Path
import random

def charger_formations_ia():
    """Charge toutes les formations générées par l'IA"""
    formations = []
    chemin = Path("data/00_raw/formations_ia")
    
    if chemin.exists():
        for fichier in chemin.glob("*.json"):
            try:
                with open(fichier, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    formations.append(data)
            except Exception as e:
                print(f"Erreur {fichier}: {e}")
        
        print(f"✅ {len(formations)} formations IA chargées")
        return formations
    else:
        print("❌ Dossier formations_ia non trouvé")
        return []

def charger_formations_reelles():
    """Charge les formations réelles extraites"""
    chemin = Path("data/01_processed/formations_reelles.json")
    
    if chemin.exists():
        with open(chemin, 'r', encoding='utf-8') as f:
            data = json.load(f)
            print(f"✅ {len(data)} formations réelles chargées")
            return data
    else:
        print("❌ formations_reelles.json non trouvé")
        return []

def charger_dataset_final():
    """Charge le dataset final pour fine-tuning"""
    chemin = Path("data/01_processed/training_data_final.jsonl")
    
    if chemin.exists():
        exemples = []
        with open(chemin, 'r', encoding='utf-8') as f:
            for ligne in f:
                exemples.append(json.loads(ligne))
        print(f"✅ {len(exemples)} exemples de dataset final chargés")
        return exemples
    else:
        print("❌ training_data_final.jsonl non trouvé")
        return []

def charger_wikipedia():
    """Charge les articles Wikipedia"""
    chemin = Path("data/00_raw/wikipedia/wikipedia_domaines.json")
    
    if chemin.exists():
        with open(chemin, 'r', encoding='utf-8') as f:
            data = json.load(f)
            print(f"✅ {len(data)} articles Wikipedia chargés")
            return data
    else:
        print("❌ wikipedia_domaines.json non trouvé")
        return {}

def creer_contenu_par_domaine():
    """Crée un dictionnaire de contenu par domaine à partir des données"""
    
    contenu_par_domaine = {}
    
    # 1. Charger les formations IA
    formations_ia = charger_formations_ia()
    for formation in formations_ia:
        domaine = formation.get("domaine", "").lower()
        contenu = formation.get("contenu", "")
        if domaine and contenu:
            if domaine not in contenu_par_domaine:
                contenu_par_domaine[domaine] = []
            contenu_par_domaine[domaine].append(contenu)
    
    # 2. Charger les formations réelles
    formations_reelles = charger_formations_reelles()
    for formation in formations_reelles:
        domaine = formation.get("sujet", "").lower()
        contenu = formation.get("contenu", "")
        if domaine and contenu:
            if domaine not in contenu_par_domaine:
                contenu_par_domaine[domaine] = []
            contenu_par_domaine[domaine].append(contenu)
    
    # 3. Charger Wikipedia
    wikipedia = charger_wikipedia()
    for domaine, data in wikipedia.items():
        contenu = data.get("content", "")
        if contenu:
            if domaine not in contenu_par_domaine:
                contenu_par_domaine[domaine] = []
            contenu_par_domaine[domaine].append(contenu)
    
    # 4. Charger le dataset final (exemples d'instructions)
    dataset = charger_dataset_final()
    for exemple in dataset:
        instruction = exemple.get("instruction", "").lower()
        output = exemple.get("output", "")
        
        # Extraire le domaine de l'instruction
        for domaine in ["boulangerie", "pâtisserie", "coiffure", "python", "chimie", "physique"]:
            if domaine in instruction:
                if domaine not in contenu_par_domaine:
                    contenu_par_domaine[domaine] = []
                if output and len(output) > 200:
                    contenu_par_domaine[domaine].append(output)
                break
    
    # Statistiques
    print("\n" + "="*50)
    print("📊 CONTENU PAR DOMAINE")
    print("="*50)
    for domaine, contenus in contenu_par_domaine.items():
        print(f"  {domaine}: {len(contenus)} contenus")
    
    return contenu_par_domaine

def generer_formation_pour_skillflow(domaine, niveau, duree):
    """
    Génère une formation à partir des données existantes
    """
    contenu_par_domaine = creer_contenu_par_domaine()
    
    domaine_lower = domaine.lower()
    
    # Chercher le contenu correspondant
    contenu_disponible = contenu_par_domaine.get(domaine_lower, [])
    
    if contenu_disponible:
        # Prendre le premier contenu comme base
        contenu = contenu_disponible[0]
        
        # Si le contenu est trop long, le découper
        if len(contenu) > 5000:
            contenu = contenu[:5000]
        
        return {
            "titre": f"{domaine.upper()} — Formation Complète",
            "description": f"Formation complète sur {domaine} basée sur des données réelles.",
            "chapitres": [
                {
                    "titre": "Contenu de la formation",
                    "sections": [
                        ("Présentation", contenu[:1500], ""),
                        ("Détails", contenu[1500:3000] if len(contenu) > 1500 else "", ""),
                        ("Compléments", contenu[3000:] if len(contenu) > 3000 else "", ""),
                    ],
                    "exercices": [],
                    "erreurs": [],
                    "objectifs": [f"Maîtriser les bases de {domaine}"],
                    "concepts_cles": [domaine]
                }
            ],
            "quiz": [],
            "plan_jours": [(f"Jour {j}", f"Module {j}", []) for j in range(1, min(duree+1, 8))]
        }
    
    # Si aucun contenu trouvé, retourner un message
    return None

if __name__ == "__main__":
    print("="*60)
    print("ANALYSE DES DONNÉES EXISTANTES")
    print("="*60)
    
    # Analyser toutes les sources
    contenu = creer_contenu_par_domaine()
    
    # Tester la génération pour la boulangerie
    print("\n" + "="*60)
    print("TEST GÉNÉRATION FORMATION BOULANGERIE")
    print("="*60)
    
    formation = generer_formation_pour_skillflow("boulangerie", "débutant", 5)
    
    if formation:
        print(f"✅ Formation générée: {formation['titre']}")
        print(f"   Description: {formation['description'][:100]}...")
        print(f"   {len(formation['chapitres'])} chapitres")
    else:
        print("❌ Aucune donnée trouvée pour la boulangerie")