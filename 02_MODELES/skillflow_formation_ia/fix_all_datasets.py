import os
import json
import re
import sys
from pathlib import Path
from glob import glob
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Forcer l'encodage UTF-8 pour Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Répertoires
DATASET_DIR = Path("data/dataset_skillflow/formations_json")
ALL_FILES = glob(str(DATASET_DIR / "**/*.json"), recursive=True)

# Mots-clés de "poubelle" (Scraping raté)
JUNK_PATTERNS = [
    r"\{.*\}",  # CSS
    r"\.[\w-]+\{", # Sélecteurs CSS
    r"best sellers", r"under \$50", r"arrivals", r"kitchen appliances",
    r"travel essentials", r"clothing, shoes", r"add to cart", r"customer reviews",
    r"Contenu detaille sur", r"Ce contenu couvre les aspects theoriques",
    r"dans le cadre de la formation", r"Appliquez les concepts"
]

def is_junk(text):
    if not text or len(text.strip()) < 100:
        return True
    for pattern in JUNK_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False

def fix_dataset():
    import requests
    
    print("\n" + "="*60)
    print("🚀 SkillFlow - CORRECTEUR AUTOMATIQUE VIA API")
    print("Cette opération va utiliser l'API locale (port 8001) pour corriger les 76 fichiers.")
    print("="*60 + "\n")
    
    # Vérifier si l'API est en ligne
    try:
        res = requests.get("http://localhost:8001/health", timeout=5)
        if res.status_code != 200:
            print("❌ L'API locale (port 8001) n'est pas prête.")
            return
    except:
        print("❌ L'API locale (port 8001) n'est pas lancée. Lancez 'skillflow_api.py' d'abord.")
        return

    total_fixed = 0
    files_processed = 0
    
    for filepath in ALL_FILES:
        files_processed += 1
        with open(filepath, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except:
                continue
                
        file_changed = False
        sujet = data.get("titre", data.get("sujet", "Formation"))
        
        print(f"🔍 [{files_processed}/{len(ALL_FILES)}] Vérification : {os.path.basename(filepath)}")
        
        for chap in data.get("chapitres", []):
            for sec in chap.get("sections", []):
                contenu = sec.get("contenu", "")
                
                if is_junk(contenu):
                    titre_sec = sec.get("titre", "Section")
                    print(f"  ⚡ Demande de contenu pour '{titre_sec}' à l'API...")
                    
                    prompt = f"Rédige 3 paragraphes éducatifs, riches et fondamentaux sur le sujet '{titre_sec}' pour une formation professionnelle sur '{sujet}'. Sois précis, donne de vraies informations et évite le blabla inutile. Ne cite AUCUN site marchand."
                    
                    try:
                        payload = {"message": prompt, "contexte": f"Correction de la formation: {sujet}"}
                        res = requests.post("http://localhost:8001/api/v1/chat", json=payload, timeout=120)
                        
                        if res.status_code == 200:
                            reponse = res.json().get("reponse", "")
                            if len(reponse) > 150:
                                sec["contenu"] = reponse
                                sec["source_enrichissement"] = "SkillFlow AI (API Fixer)"
                                file_changed = True
                                total_fixed += 1
                                print(f"    ✅ Corrigé !")
                        else:
                            print(f"    ⚠️ Erreur API: {res.status_code}")
                    except Exception as e:
                        print(f"    ❌ Erreur connexion: {e}")

        if file_changed:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*60}")
    print(f"✨ OPÉRATION TERMINÉE.")
    print(f"📊 {total_fixed} sections ont été générées avec du VRAI contenu.")
    print(f"{'='*60}")

if __name__ == "__main__":
    fix_dataset()
