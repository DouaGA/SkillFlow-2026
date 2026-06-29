#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKILLFLOW - FUSION DES DONNÉES DE FORMATION
Combine toutes les formations JSON en un seul dataset pour fine-tuning
"""

import json
import os
import random
from pathlib import Path
from datetime import datetime

def charger_formations_json():
    """Charge tous les fichiers JSON de formations_ia/"""
    formations_dir = Path("data/00_raw/formations_ia")
    if not formations_dir.exists():
        print("❌ Dossier formations_ia non trouvé")
        return []
    
    all_formations = []
    fichiers = list(formations_dir.glob("*.json"))
    
    print(f"📁 Trouvé {len(fichiers)} fichiers JSON")
    
    for fichier in fichiers:
        try:
            with open(fichier, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                # Extraire les informations clés
                formation = {
                    "instruction": data.get("titre", f"Formation sur {fichier.stem}"),
                    "input": "",
                    "output": "",
                    "source": "formations_ia",
                    "fichier": fichier.name
                }
                
                # Construire le contenu de la formation
                contenu = []
                
                # Ajouter la description
                if data.get("description"):
                    contenu.append(f"## Description\n{data['description']}\n")
                
                # Ajouter les chapitres
                if data.get("chapitres"):
                    contenu.append("## Contenu de la formation\n")
                    for i, ch in enumerate(data['chapitres'], 1):
                        contenu.append(f"### Chapitre {i}: {ch.get('titre', 'Sans titre')}\n")
                        
                        # Sections
                        for section in ch.get('sections', []):
                            if isinstance(section, tuple) and len(section) >= 2:
                                contenu.append(f"**{section[0]}**\n{section[1]}\n")
                        
                        # Objectifs
                        if ch.get('objectifs'):
                            contenu.append("**Objectifs:**\n")
                            for obj in ch['objectifs']:
                                contenu.append(f"- {obj}\n")
                        
                        # Exercices
                        if ch.get('exercices'):
                            contenu.append("**Exercices:**\n")
                            for ex in ch['exercices']:
                                contenu.append(f"- {ex.get('titre', 'Exercice')}\n")
                
                # Ajouter le quiz
                if data.get('quiz'):
                    contenu.append("## Quiz d'évaluation\n")
                    for q, r in data['quiz']:
                        contenu.append(f"**Question:** {q}\n**Réponse:** {r}\n\n")
                
                formation["output"] = "\n".join(contenu)
                
                if formation["output"].strip():
                    all_formations.append(formation)
                    
        except Exception as e:
            print(f"⚠️ Erreur avec {fichier.name}: {e}")
    
    return all_formations

def charger_french_alpaca():
    """Charge le dataset French-Alpaca"""
    alpaca_path = Path("data/00_raw/huggingface/alpaca_fr.json")
    if not alpaca_path.exists():
        print("⚠️ Fichier alpaca_fr.json non trouvé")
        return []
    
    try:
        with open(alpaca_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        examples = []
        if isinstance(data, list):
            for item in data:
                instruction = item.get('instruction', item.get('prompt', ''))
                output = item.get('output', item.get('response', ''))
                if instruction and output:
                    examples.append({
                        "instruction": instruction,
                        "input": item.get('input', ''),
                        "output": output,
                        "source": "huggingface"
                    })
        elif isinstance(data, dict) and "data" in data:
            for item in data["data"]:
                instruction = item.get('instruction', '')
                output = item.get('output', '')
                if instruction and output:
                    examples.append({
                        "instruction": instruction,
                        "input": item.get('input', ''),
                        "output": output,
                        "source": "huggingface"
                    })
        
        print(f"✅ Chargé {len(examples)} exemples depuis French-Alpaca")
        return examples
        
    except Exception as e:
        print(f"⚠️ Erreur chargement French-Alpaca: {e}")
        return []

def creer_dataset_entrainement():
    """Crée le dataset final pour fine-tuning"""
    
    print("\n" + "="*60)
    print("SKILLFLOW - FUSION DES DONNÉES D'ENTRAÎNEMENT")
    print("="*60)
    
    # Créer les dossiers
    output_dir = Path("data/01_processed")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    all_examples = []
    
    # 1. Charger les formations IA
    print("\n📚 Chargement des formations IA...")
    formations = charger_formations_json()
    all_examples.extend(formations)
    print(f"   ✅ {len(formations)} formations chargées")
    
    # 2. Charger French-Alpaca
    print("\n📚 Chargement de French-Alpaca...")
    alpaca = charger_french_alpaca()
    all_examples.extend(alpaca)
    print(f"   ✅ {len(alpaca)} exemples chargés")
    
    if not all_examples:
        print("\n❌ Aucune donnée trouvée!")
        return
    
    # 3. Formater pour le fine-tuning
    print("\n🔄 Formatage des données...")
    formatted = []
    
    for ex in all_examples:
        instruction = ex['instruction']
        output = ex['output']
        
        # Formater au style Alpaca
        prompt = f"### Instruction:\n{instruction}\n\n### Response:\n"
        
        formatted.append({
            "instruction": instruction,
            "input": ex.get('input', ''),
            "output": output,
            "text": prompt + output,
            "source": ex.get('source', 'unknown')
        })
    
    # 4. Mélanger
    random.shuffle(formatted)
    
    # 5. Split train/val (90/10)
    split = int(len(formatted) * 0.9)
    train = formatted[:split]
    val = formatted[split:]
    
    # 6. Sauvegarder
    train_path = output_dir / "final_training_data.jsonl"
    val_path = output_dir / "final_validation_data.jsonl"
    
    with open(train_path, 'w', encoding='utf-8') as f:
        for ex in train:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    
    with open(val_path, 'w', encoding='utf-8') as f:
        for ex in val:
            f.write(json.dumps(ex, ensure_ascii=False) + '\n')
    
    # 7. Statistiques
    stats = {
        "date": datetime.now().isoformat(),
        "total_examples": len(formatted),
        "train_examples": len(train),
        "val_examples": len(val),
        "sources": {}
    }
    
    for ex in formatted:
        src = ex['source']
        stats['sources'][src] = stats['sources'].get(src, 0) + 1
    
    with open(output_dir / "dataset_stats.json", 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
    
    # 8. Afficher les résultats
    print("\n" + "="*60)
    print("📊 STATISTIQUES FINALES")
    print("="*60)
    print(f"Total exemples: {stats['total_examples']}")
    print(f"Train: {stats['train_examples']}")
    print(f"Val: {stats['val_examples']}")
    print(f"\nSources:")
    for src, count in stats['sources'].items():
        print(f"  - {src}: {count} ({count/stats['total_examples']*100:.1f}%)")
    
    print(f"\n✅ Fichiers sauvegardés:")
    print(f"   {train_path}")
    print(f"   {val_path}")
    print(f"   {output_dir / 'dataset_stats.json'}")
    
    return stats

if __name__ == "__main__":
    creer_dataset_entrainement()
