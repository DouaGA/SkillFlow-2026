#!/usr/bin/env python3
"""
Télécharge des datasets de qualité depuis HuggingFace et Wikipedia
100% gratuit, sans configuration d'API
"""

import json
from pathlib import Path
from datasets import load_dataset
import wikipedia

def download_hf_datasets():
    """Télécharge et sauvegarde les datasets HuggingFace"""
    
    # Créer les dossiers
    Path("data/00_raw/huggingface").mkdir(parents=True, exist_ok=True)
    
    # Dataset 1: Alpaca français (110k exemples)
    print("\n📥 Téléchargement: French Alpaca (110k exemples)...")
    try:
        ds = load_dataset("jpacifico/French-Alpaca-dataset-Instruct-110K", split="train")
        exemples = []
        for item in ds:
            if item.get("instruction") and item.get("output"):
                exemples.append({
                    "instruction": item["instruction"],
                    "output": item["output"]
                })
                if len(exemples) >= 5000:  # Limiter à 5000 pour commencer
                    break
        
        with open("data/00_raw/huggingface/alpaca_fr.json", "w", encoding="utf-8") as f:
            json.dump(exemples, f, ensure_ascii=False, indent=2)
        print(f"  ✅ {len(exemples)} exemples sauvegardés")
    except Exception as e:
        print(f"  ❌ Erreur Alpaca: {e}")
    
    # Dataset 2: Instruct français
    print("\n📥 Téléchargement: Instruct Français...")
    try:
        ds = load_dataset("bofenghuang/instruct-questions-fr", split="train")
        exemples = []
        for item in ds:
            if item.get("instruction") and item.get("output"):
                exemples.append({
                    "instruction": item["instruction"],
                    "output": item["output"]
                })
                if len(exemples) >= 5000:
                    break
        
        with open("data/00_raw/huggingface/instruct_fr.json", "w", encoding="utf-8") as f:
            json.dump(exemples, f, ensure_ascii=False, indent=2)
        print(f"  ✅ {len(exemples)} exemples sauvegardés")
    except Exception as e:
        print(f"  ❌ Erreur Instruct: {e}")

def download_wikipedia():
    """Télécharge et sauvegarde les articles Wikipedia"""
    
    # Créer le dossier
    Path("data/00_raw/wikipedia").mkdir(parents=True, exist_ok=True)
    
    domaines = [
        'chimie', 'physique', 'biologie', 'mathématiques',
        'boulangerie', 'pâtisserie', 'cuisine', 'coiffure',
        'programmation', 'intelligence artificielle', 'marketing'
    ]
    
    articles = {}
    print("\n📥 Téléchargement des articles Wikipedia...")
    
    for domaine in domaines:
        try:
            print(f"  {domaine}...", end=" ")
            page = wikipedia.page(domaine, auto_suggest=True)
            articles[domaine] = {
                'title': page.title,
                'summary': page.summary,
                'content': page.content[:5000]
            }
            print(f"✅ {len(page.content)} caractères")
        except Exception as e:
            print(f"❌ Erreur: {e}")
            articles[domaine] = {
                'title': domaine,
                'summary': f"Article sur {domaine} non trouvé",
                'content': f"Contenu sur {domaine} à développer"
            }
    
    with open('data/00_raw/wikipedia/wikipedia_domaines.json', 'w', encoding='utf-8') as f:
        json.dump(articles, f, ensure_ascii=False, indent=2)
    print(f"\n✅ {len(articles)} articles sauvegardés")

def download_educational():
    """Télécharge le dataset éducatif"""
    
    print("\n📥 Téléchargement: French Educational...")
    try:
        ds = load_dataset("manu/french_educational", split="train")
        exemples = []
        for item in ds:
            if item.get("text"):
                exemples.append({
                    "instruction": "Explique ce concept",
                    "output": item["text"][:2000]
                })
                if len(exemples) >= 2000:
                    break
        
        with open("data/00_raw/huggingface/educational_fr.json", "w", encoding="utf-8") as f:
            json.dump(exemples, f, ensure_ascii=False, indent=2)
        print(f"  ✅ {len(exemples)} exemples sauvegardés")
    except Exception as e:
        print(f"  ❌ Erreur Educational: {e}")

def main():
    """Fonction principale"""
    print("=" * 50)
    print("TÉLÉCHARGEMENT DES DATASETS")
    print("=" * 50)
    
    # Télécharger les datasets HuggingFace
    download_hf_datasets()
    
    # Télécharger les articles Wikipedia
    download_wikipedia()
    
    # Télécharger le dataset éducatif (optionnel)
    download_educational()
    
    print("\n" + "=" * 50)
    print("✅ TÉLÉCHARGEMENT TERMINÉ")
    print("=" * 50)
    print("Fichiers créés:")
    print("  - data/00_raw/huggingface/alpaca_fr.json")
    print("  - data/00_raw/huggingface/instruct_fr.json")
    print("  - data/00_raw/wikipedia/wikipedia_domaines.json")
    print("\nProchaine étape: python scripts/creer_dataset_final.py")

if __name__ == "__main__":
    main()