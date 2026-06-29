#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ENRICHISSEMENT DU DATASET AVEC LES FORMATIONS RÉELLES
Crée un dataset beaucoup plus riche pour le fine-tuning
"""

import json
import random
from pathlib import Path

# Configuration
DOSSIER_DATA = Path("data/01_processed")
FICHIER_FORMATIONS = DOSSIER_DATA / "formations_reelles.json"
FICHIER_DATASET = DOSSIER_DATA / "training_data_new.json"
FICHIER_SORTIE = DOSSIER_DATA / "training_data_enrichi.json"

print("=" * 60)
print("📚 ENRICHISSEMENT DU DATASET")
print("=" * 60)

# 1. Charger les formations réelles
print("\n📖 Chargement des formations réelles...")
with open(FICHIER_FORMATIONS, "r", encoding="utf-8") as f:
    formations = json.load(f)
print(f"✅ {len(formations)} formations chargées")

# 2. Charger le dataset existant
print("\n📖 Chargement du dataset existant...")
with open(FICHIER_DATASET, "r", encoding="utf-8") as f:
    dataset = json.load(f)
print(f"✅ {len(dataset['train'])} exemples existants")

# 3. Créer des variations de prompts pour chaque formation
nouveaux_exemples = []
templates_prompt = [
    "Génère une formation complète et détaillée sur {sujet} pour niveau {niveau} sur {duree} jours.\nFORMATION COMPLÈTE:",
    "Crée un programme de formation professionnel sur {sujet} avec objectifs, chapitres, exercices et projets.\nPROGRAMME DÉTAILLÉ:",
    "Développe un cours approfondi sur {sujet} destiné à des apprenants de niveau {niveau}, durée {duree} jours.\nCOURS COMPLET:",
    "Conçois une formation exhaustive sur {sujet} incluant théorie, pratique, exercices corrigés et projet final.\nFORMATION:",
    "Élabore un curriculum détaillé pour maîtriser {sujet} en {duree} jours (niveau {niveau}).\nCURRICULUM:",
]

niveaux = ["débutant", "intermédiaire", "avancé"]
durees = [3, 5, 7, 10, 14]

print("\n🔄 Création des variations de prompts...")

for formation in formations:
    sujet = formation["sujet"]
    contenu = formation["contenu"]
    
    # Pour chaque formation, créer plusieurs variations
    for niveau in niveaux[:2]:  # débutant et intermédiaire
        for duree in durees[:3]:  # 3, 5, 7 jours
            for template in random.sample(templates_prompt, 2):  # 2 templates aléatoires
                prompt = template.format(sujet=sujet, niveau=niveau, duree=duree)
                
                nouveaux_exemples.append({
                    "prompt": prompt,
                    "completion": " " + contenu[:3000],  # Limite pour la mémoire
                    "source": formation["nom"],
                    "type": "formation_reelle",
                    "sujet": sujet,
                    "niveau": niveau,
                    "duree": duree
                })

print(f"✅ {len(nouveaux_exemples)} nouveaux exemples créés")

# 4. Fusionner avec le dataset existant
print("\n🔄 Fusion des datasets...")
dataset["train"].extend(nouveaux_exemples)
random.shuffle(dataset["train"])

# 5. Statistiques
total_exemples = len(dataset["train"])
total_formations = len([e for e in dataset["train"] if e.get("type") == "formation_reelle"])
total_originaux = total_exemples - total_formations

print("\n" + "=" * 60)
print("📊 STATISTIQUES DU NOUVEAU DATASET")
print("=" * 60)
print(f"📚 Total exemples: {total_exemples}")
print(f"📖 Exemples originaux: {total_originaux}")
print(f"📕 Nouvelles formations: {total_formations}")
print(f"📏 Longueur moyenne: {sum(len(e['prompt'] + e['completion']) for e in dataset['train'])/total_exemples:.0f} caractères")

# 6. Sauvegarde
with open(FICHIER_SORTIE, "w", encoding="utf-8") as f:
    json.dump(dataset, f, indent=2, ensure_ascii=False)

print(f"\n💾 Dataset enrichi sauvegardé: {FICHIER_SORTIE}")
print("=" * 60)