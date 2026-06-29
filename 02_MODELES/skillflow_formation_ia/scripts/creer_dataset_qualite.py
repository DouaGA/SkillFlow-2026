#!/usr/bin/env python3
"""
Crée un dataset de qualité à partir de HuggingFace et autres sources
"""

import json
import random
from pathlib import Path

def creer_dataset_qualite():
    """Crée un dataset d'entraînement de qualité"""
    
    tous_exemples = []
    
    # 1. Charger le dataset Alpaca français
    alpaca_path = Path("data/00_raw/huggingface/alpaca_fr.json")
    if alpaca_path.exists():
        with open(alpaca_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for item in data:
                instruction = item.get('instruction', '')
                output = item.get('output', '')
                if instruction and output and len(output) > 100:
                    tous_exemples.append({
                        "instruction": instruction[:200],
                        "output": output[:2000],
                        "text": f"### Instruction:\n{instruction[:200]}\n\n### Response:\n{output[:2000]}",
                        "type": "instruction",
                        "source": "alpaca_fr"
                    })
        print(f"✅ Alpaca FR: {len([x for x in tous_exemples if x['source']=='alpaca_fr'])} exemples")
    
    # 2. Charger le dataset instruct français
    instruct_path = Path("data/00_raw/huggingface/instruct_fr.json")
    if instruct_path.exists():
        with open(instruct_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for item in data:
                instruction = item.get('instruction', '')
                output = item.get('output', '')
                if instruction and output and len(output) > 100:
                    tous_exemples.append({
                        "instruction": instruction[:200],
                        "output": output[:2000],
                        "text": f"### Instruction:\n{instruction[:200]}\n\n### Response:\n{output[:2000]}",
                        "type": "instruction",
                        "source": "instruct_fr"
                    })
        print(f"✅ Instruct FR: {len([x for x in tous_exemples if x['source']=='instruct_fr'])} exemples")
    
    # 3. Ajouter des exemples manuels pour la chimie
    exemples_chimie = [
        {
            "instruction": "Génère une formation sur la chimie pour débutant",
            "output": """# CHIMIE - Formation Débutant

## 1. Structure de l'atome
L'atome est la plus petite unité de matière qui conserve les propriétés d'un élément.

### Composants :
- **Protons** : charge positive, dans le noyau
- **Neutrons** : charge neutre, dans le noyau
- **Électrons** : charge négative, en orbite autour du noyau

## 2. Tableau périodique
Le tableau périodique classe les 118 éléments chimiques par numéro atomique.

## 3. Liaisons chimiques
- **Liaison covalente** : partage d'électrons (ex: H₂O)
- **Liaison ionique** : transfert d'électrons (ex: NaCl)

## 4. Réactions chimiques
Une réaction transforme des réactifs en produits.
Exemple : 2H₂ + O₂ → 2H₂O
"""
        },
        {
            "instruction": "Explique les bases de la chimie organique",
            "output": """# Chimie Organique - Introduction

## Qu'est-ce que la chimie organique ?
La chimie organique étudie les composés du carbone.

## Les hydrocarbures
- **Alcanes** : liaisons simples (méthane CH₄)
- **Alcènes** : liaisons doubles (éthène C₂H₄)
- **Alcynes** : liaisons triples (éthyne C₂H₂)

## Groupes fonctionnels
- **Alcools** : -OH
- **Aldéhydes** : -CHO
- **Acides carboxyliques** : -COOH
"""
        }
    ]
    
    for ex in exemples_chimie:
        tous_exemples.append({
            "instruction": ex["instruction"],
            "output": ex["output"],
            "text": f"### Instruction:\n{ex['instruction']}\n\n### Response:\n{ex['output']}",
            "type": "formation",
            "source": "manuel"
        })
    print(f"✅ Manuel: {len(exemples_chimie)} exemples")
    
    # Mélanger
    random.shuffle(tous_exemples)
    
    # Split
    split = int(len(tous_exemples) * 0.9)
    train = tous_exemples[:split]
    val = tous_exemples[split:]
    
    # Sauvegarder
    output_dir = Path("data/01_processed")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    with open(output_dir / "training_data_qualite.jsonl", 'w', encoding='utf-8') as f:
        for ex in train:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    
    with open(output_dir / "validation_data_qualite.jsonl", 'w', encoding='utf-8') as f:
        for ex in val:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    
    print(f"\n{'='*50}")
    print(f"✅ DATASET PRÊT!")
    print(f"   Total: {len(tous_exemples)} exemples")
    print(f"   Train: {len(train)}")
    print(f"   Val: {len(val)}")
    print(f"   Fichier: {output_dir}/training_data_qualite.jsonl")
    
    return tous_exemples

if __name__ == "__main__":
    creer_dataset_qualite()
