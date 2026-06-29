#!/usr/bin/env python3
"""
Crée le dataset final pour le fine-tuning à partir des fichiers téléchargés
"""

import json
import random
from pathlib import Path

def creer_dataset():
    """Crée le dataset final"""
    
    tous_exemples = []
    
    # 1. Charger Alpaca FR (déjà téléchargé)
    alpaca_path = Path("data/00_raw/huggingface/alpaca_fr.json")
    if alpaca_path.exists():
        with open(alpaca_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for item in data:
                instruction = item.get('instruction', '')[:200]
                output = item.get('output', '')[:2000]
                if instruction and output:
                    tous_exemples.append({
                        "instruction": instruction,
                        "output": output,
                        "text": f"### Instruction:\n{instruction}\n\n### Response:\n{output}",
                        "source": "alpaca"
                    })
        print(f"✅ Alpaca: {len(data)} exemples")
    
    # 2. Charger Wikipedia
    wiki_path = Path("data/00_raw/wikipedia/wikipedia_domaines.json")
    if wiki_path.exists():
        with open(wiki_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for domaine, contenu in data.items():
                if contenu.get('content') and len(contenu['content']) > 200:
                    instruction = f"Génère une formation sur {domaine} pour débutant"
                    output = contenu['content'][:3000]
                    tous_exemples.append({
                        "instruction": instruction,
                        "output": output,
                        "text": f"### Instruction:\n{instruction}\n\n### Response:\n{output}",
                        "source": "wikipedia",
                        "domaine": domaine
                    })
        print(f"✅ Wikipedia: {len(data)} exemples")
    
    # 3. Ajouter des exemples spécifiques pour la chimie et autres domaines manquants
    exemples_specifiques = [
        {
            "instruction": "Génère une formation sur la chimie pour débutant",
            "output": """# CHIMIE - Formation Débutant

## 1. Structure de l'atome
L'atome est la plus petite unité de matière.

### Composants :
- **Protons** : charge positive, dans le noyau
- **Neutrons** : charge neutre, dans le noyau
- **Électrons** : charge négative, en orbite

## 2. Tableau périodique
Le tableau périodique classe les 118 éléments chimiques par numéro atomique.

## 3. Liaisons chimiques
- **Covalente** : partage d'électrons (H₂O, eau)
- **Ionique** : transfert d'électrons (NaCl, sel)

## 4. Réactions chimiques
Une réaction transforme des réactifs en produits.
Exemple : 2H₂ + O₂ → 2H₂O

## Quiz
1. Qu'est-ce qu'un atome ?
2. Quelle est la différence entre liaison covalente et ionique ?
3. Qu'est-ce que le tableau périodique ?
"""
        },
        {
            "instruction": "Explique les bases de la chimie organique",
            "output": """# Chimie Organique - Introduction

## Définition
La chimie organique étudie les composés du carbone.

## Hydrocarbures
- **Alcanes** : liaisons simples (CH₄, méthane)
- **Alcènes** : liaisons doubles (C₂H₄, éthène)
- **Alcynes** : liaisons triples (C₂H₂, éthyne)

## Groupes fonctionnels
- **Alcools** : -OH (ex: éthanol CH₃-CH₂-OH)
- **Aldéhydes** : -CHO (ex: formaldéhyde H-CHO)
- **Acides carboxyliques** : -COOH (ex: acide acétique CH₃-COOH)

## Applications
La chimie organique est utilisée en pharmacie, plastiques, carburants.
"""
        },
        {
            "instruction": "Génère une formation sur la physique pour débutant",
            "output": """# PHYSIQUE - Formation Débutant

## 1. Mécanique
- **Lois de Newton** : F = m × a (force = masse × accélération)
- **Énergie cinétique** : Ec = 1/2 × m × v²
- **Énergie potentielle** : Ep = m × g × h

## 2. Électricité
- **Loi d'Ohm** : U = R × I (tension = résistance × intensité)
- **Circuits** : série et parallèle

## 3. Optique
- **Réflexion** : angle d'incidence = angle de réflexion
- **Réfraction** : changement de direction de la lumière
"""
        },
        {
            "instruction": "Génère une formation sur la boulangerie",
            "output": """# BOULANGERIE - Formation Débutant

## 1. Les farines
- **T45** : pâtisserie, fine
- **T55** : pain blanc classique
- **T65** : pain traditionnel, plus complète

## 2. Le pétrissage
Mélanger farine, eau, sel, levure.
Développer le réseau glutineux (10-15 minutes).

## 3. La fermentation
- **Pointage** : 1ère fermentation (1-2 heures)
- **Apprêt** : 2ème fermentation (45 minutes-1 heure)

## 4. La cuisson
Four à 230-250°C pendant 20 minutes.

## Recette simple
- 500g farine T65
- 320ml eau
- 10g sel
- 5g levure
"""
        },
        {
            "instruction": "Génère une formation sur la coiffure",
            "output": """# COIFFURE - Formation Débutant

## 1. Techniques de coupe
- **Coupe au carré** : ligne droite
- **Dégradé** : effet de volume
- **Effilage** : alléger la matière

## 2. Coloration
- **Coloration permanente** : change la couleur définitive
- **Mèches** : éclaircir certaines mèches
- **Balayage** : effet naturel

## 3. Coiffage
- **Brushing** : volume et mouvement
- **Lissage** : cheveux plats
- **Bouclage** : avec fer à boucler
"""
        }
    ]
    
    for ex in exemples_specifiques:
        tous_exemples.append({
            "instruction": ex["instruction"],
            "output": ex["output"],
            "text": f"### Instruction:\n{ex['instruction']}\n\n### Response:\n{ex['output']}",
            "source": "manuel"
        })
    print(f"✅ Manuel: {len(exemples_specifiques)} exemples")
    
    # Mélanger
    random.shuffle(tous_exemples)
    
    # Split 90/10
    split = int(len(tous_exemples) * 0.9)
    train = tous_exemples[:split]
    val = tous_exemples[split:]
    
    # Sauvegarder
    output_dir = Path("data/01_processed")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    with open(output_dir / "training_data_final.jsonl", 'w', encoding='utf-8') as f:
        for ex in train:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    
    with open(output_dir / "validation_data_final.jsonl", 'w', encoding='utf-8') as f:
        for ex in val:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    
    print(f"\n{'='*50}")
    print(f"✅ DATASET FINAL PRÊT!")
    print(f"   Total: {len(tous_exemples)} exemples")
    print(f"   Train: {len(train)}")
    print(f"   Val: {len(val)}")
    print(f"   Fichier: data/01_processed/training_data_final.jsonl")
    
    return tous_exemples

if __name__ == "__main__":
    creer_dataset()