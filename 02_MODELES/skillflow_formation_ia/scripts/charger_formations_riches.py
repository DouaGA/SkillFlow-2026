#!/usr/bin/env python3
"""
Charge les formations riches dans l'application SkillFlow
"""

import json
from pathlib import Path
import random

def charger_formations_riches():
    """Charge toutes les formations riches générées"""
    
    formations_riches = {}
    dossier = Path("data/formations_riches")
    
    if not dossier.exists():
        print("❌ Dossier formations_riches non trouvé")
        return formations_riches
    
    for domaine_dir in dossier.iterdir():
        if domaine_dir.is_dir():
            domaine = domaine_dir.name
            formations_riches[domaine] = []
            
            for fichier in domaine_dir.glob("*.json"):
                try:
                    with open(fichier, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        formations_riches[domaine].append(data)
                except:
                    pass
    
    print(f"✅ {len(formations_riches)} domaines avec formations riches")
    for domaine, formations in formations_riches.items():
        print(f"   - {domaine}: {len(formations)} formations")
    
    return formations_riches

# Fonction à intégrer dans skillflow.py
def get_formation_riche(sujet, niveau, duree):
    """Récupère une formation riche pour un sujet donné"""
    
    formations_riches = charger_formations_riches()
    sujet_lower = sujet.lower()
    
    for domaine, formations in formations_riches.items():
        if domaine.lower() in sujet_lower or sujet_lower in domaine.lower():
            if formations:
                return formations[0]["contenu"]
    
    return None