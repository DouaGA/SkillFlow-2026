#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chargeur de formations JSON depuis data/00_raw/formations_ia/
Remplace data_formations.py qui a été supprimé
"""

import json
from pathlib import Path
from typing import Dict, List

def load_formations_json() -> Dict:
    """Charge toutes les formations JSON du dossier formations_json"""
    formations_dir = Path("data/dataset_skillflow/formations_json")
    
    formations_data = {}
    
    if not formations_dir.exists():
        print(f"[WARNING] Dossier {formations_dir} non trouvé")
        return formations_data
    
    # Iterate through all JSON files
    json_files = list(formations_dir.glob("**/*.json"))
    print(f"[INFO] Trouvé {len(json_files)} fichiers JSON")
    
    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Utilise le nom du fichier comme clé (sans extension)
            key = json_file.stem.lower()
            formations_data[key] = data
            
            print(f"[OK] Chargé: {key} ({json_file.name})")
            
        except Exception as e:
            print(f"[ERROR] Erreur chargement {json_file}: {e}")
    
    return formations_data


def get_sujets_data_from_json() -> Dict:
    """
    Convertit les JSON chargés au format SUJETS_DATA attendu par skillflow.py
    """
    formations_json = load_formations_json()
    
    sujets_data = {}
    
    # Pour chaque domaine...
    for domain_key, domain_data in formations_json.items():
        # Crée une entrée SUJETS_DATA
        sujets_data[domain_key] = {
            "titre": domain_data.get("titre", domain_key.upper()),
            "description": domain_data.get("description", ""),
            "chapitres": domain_data.get("chapitres", []),
            "quiz": domain_data.get("quiz", []),
            "plan_jours": domain_data.get("plan_jours", []),
        }
    
    return sujets_data


if __name__ == "__main__":
    print("[INFO] Chargement des formations JSON...")
    formations = get_sujets_data_from_json()
    
    print(f"\n[SUMMARY] Formations chargées: {len(formations)}")
    for key, data in list(formations.items())[:5]:
        print(f"  - {key}: {data.get('titre', 'N/A')}")
    
    print(f"\n[INFO] Total des formations: {len(formations)}")
