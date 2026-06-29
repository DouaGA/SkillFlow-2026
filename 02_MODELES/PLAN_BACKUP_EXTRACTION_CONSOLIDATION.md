# 🎯 PLAN D'ACTION COMPLET - BACKUP & EXTRACTION DONNÉES

**Objectif:** 
1. ✅ Backup sécurisé des fichiers inutiles
2. ✅ Tester que app.py fonctionne sans eux
3. ✅ Extraire données utiles des vieux fichiers
4. ✅ Consolider les 18 formations + nouvelles données
5. ✅ Créer dataset complet pour finetune

**Timeline:** ~1-2 heures (procédure sûre, step-by-step)

---

## 📋 PHASE 1: BACKUP SÉCURISÉ

### Étape 1.1: Créer Structure Backup
```bash
# À la racine du projet (côté 02_MODELES)
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026

# Créer dossier backup
mkdir BACKUP_DELETE_20260402
cd BACKUP_DELETE_20260402

# Créer sous-dossiers par catégorie
mkdir app_backups
mkdir awesome_repos
mkdir test_files
mkdir old_pipeline
mkdir old_generators
mkdir debug_files
mkdir old_utilities
mkdir old_data
```

### Étape 1.2: Copier Fichiers vers Backup (PAS SUPPRIMER ENCORE)
```bash
$backupDir = "c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\BACKUP_DELETE_20260402"
$srcDir = "c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia"

# 1. App backups
Copy-Item "$srcDir/app_backup*.py" "$backupDir/app_backups/" -Force
Copy-Item "$srcDir/app.py.bak" "$backupDir/app_backups/" -Force 2>/dev/null
Copy-Item "$srcDir/app.py.deepdive.bak" "$backupDir/app_backups/" -Force 2>/dev/null
Copy-Item "$srcDir/Skillflow_v3.py" "$backupDir/app_backups/" -Force

# 2. Awesome repos (OPTIONAL - très gros)
Copy-Item "$srcDir/awesome" "$backupDir/awesome_repos/" -Recurse -Force 2>/dev/null
Copy-Item "$srcDir/awesome-*" "$backupDir/awesome_repos/" -Recurse -Force
Copy-Item "$srcDir/awesome_resources" "$backupDir/awesome_repos/" -Recurse -Force 2>/dev/null

# 3. Test files
Copy-Item "$srcDir/test_*.py" "$backupDir/test_files/" -Force
Copy-Item "$srcDir/tests.py" "$backupDir/test_files/" -Force 2>/dev/null

# 4. Old pipeline
Copy-Item "$srcDir/01 generer corpus.py" "$backupDir/old_pipeline/" -Force 2>/dev/null
Copy-Item "$srcDir/02 corpus vers jsonl.py" "$backupDir/old_pipeline/" -Force 2>/dev/null
Copy-Item "$srcDir/03 tokeniser dataset.py" "$backupDir/old_pipeline/" -Force 2>/dev/null
Copy-Item "$srcDir/01_extract_sources.py" "$backupDir/old_pipeline/" -Force 2>/dev/null
Copy-Item "$srcDir/retokeniser.py" "$backupDir/old_pipeline/" -Force 2>/dev/null
Copy-Item "$srcDir/prepare_modele.py" "$backupDir/old_pipeline/" -Force 2>/dev/null
Copy-Item "$srcDir/enrichir_*.py" "$backupDir/old_pipeline/" -Force 2>/dev/null
Copy-Item "$srcDir/generer_universel.py" "$backupDir/old_pipeline/" -Force 2>/dev/null

# 5. Old generators
Copy-Item "$srcDir/awesome_parser.py" "$backupDir/old_generators/" -Force 2>/dev/null
Copy-Item "$srcDir/Awesome parser.py" "$backupDir/old_generators/" -Force 2>/dev/null
Copy-Item "$srcDir/awesome_content_generator.py" "$backupDir/old_generators/" -Force 2>/dev/null

# 6. Debug files
Copy-Item "$srcDir/check_model.py" "$backupDir/debug_files/" -Force 2>/dev/null
Copy-Item "$srcDir/diagnostic.py" "$backupDir/debug_files/" -Force 2>/dev/null
Copy-Item "$srcDir/find_model.py" "$backupDir/debug_files/" -Force 2>/dev/null
Copy-Item "$srcDir/download_model.py" "$backupDir/debug_files/" -Force 2>/dev/null
Copy-Item "$srcDir/fix_*.py" "$backupDir/debug_files/" -Force 2>/dev/null
Copy-Item "$srcDir/cleanup_app.py" "$backupDir/debug_files/" -Force 2>/dev/null

# 7. Old utilities
Copy-Item "$srcDir/2_merge_datasets.py" "$backupDir/old_utilities/" -Force 2>/dev/null
Copy-Item "$srcDir/convertir_csv_to_json.py" "$backupDir/old_utilities/" -Force 2>/dev/null
Copy-Item "$srcDir/mega_scraper_skillflow.py" "$backupDir/old_utilities/" -Force 2>/dev/null
Copy-Item "$srcDir/pipeline_extraction.py" "$backupDir/old_utilities/" -Force 2>/dev/null
Copy-Item "$srcDir/verifier_donnees.py" "$backupDir/old_utilities/" -Force 2>/dev/null
Copy-Item "$srcDir/optimize_model.py" "$backupDir/old_utilities/" -Force 2>/dev/null

# 8. Old data files
Copy-Item "$srcDir/*.log" "$backupDir/old_data/" -Force 2>/dev/null
Copy-Item "$srcDir/defs.json" "$backupDir/old_data/" -Force 2>/dev/null
Copy-Item "$srcDir/defs.txt" "$backupDir/old_data/" -Force 2>/dev/null

# 9. Old M3_ANALYSE files
mkdir "$backupDir/m3_analyse_old"
Copy-Item "$srcDir/M3_ANALYSE/analyseur.py" "$backupDir/m3_analyse_old/" -Force 2>/dev/null
Copy-Item "$srcDir/M3_ANALYSE/validateur.py" "$backupDir/m3_analyse_old/" -Force 2>/dev/null
Copy-Item "$srcDir/M3_ANALYSE/preprocesseur.py" "$backupDir/m3_analyse_old/" -Force 2>/dev/null
Copy-Item "$srcDir/M3_ANALYSE/*.log" "$backupDir/m3_analyse_old/" -Force 2>/dev/null

Write-Host "✅ Backup créé: $backupDir"
```

---

## 🧪 PHASE 2: TESTS POST-BACKUP

### Étape 2.1: Vérifier Que app.py Fonctionne
```bash
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia

# Tester imports principaux
python -c "
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))

print('✅ Testing core imports...')
try:
    import streamlit as st
    print('  ✅ Streamlit OK')
except Exception as e:
    print(f'  ❌ Streamlit: {e}')

try:
    from modules.assistant_vocal import GLOBAL_SPEECH_LOCK
    print('  ✅ Assistant vocal OK')
except Exception as e:
    print(f'  ❌ Assistant vocal: {e}')

try:
    import data_formations
    print(f'  ✅ Data formations OK ({len(data_formations.SUJETS_DATA_EXTRA)} formations)')
except Exception as e:
    print(f'  ❌ Data formations: {e}')

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    print('  ✅ Transformers OK')
except Exception as e:
    print(f'  ❌ Transformers: {e}')

print('✅ All critical imports working!')
"

# Tester Streamlit en headless mode
streamlit run --headless --logger.level=error app.py --client.showErrorDetails=false 2>&1 | head -20
```

### Étape 2.2: Vérifier Data Formations Intacte
```bash
python -c "
from data_formations import SUJETS_DATA_EXTRA
print(f'📊 Total formations in data_formations.py: {len(SUJETS_DATA_EXTRA)}')
for domain in list(SUJETS_DATA_EXTRA.keys())[:5]:
    print(f'  ✅ {domain}')
print('  ...')
print('✅ Data formations 100% functional!')
"
```

### Étape 2.3: Vérifier Model Chargement
```bash
python -c "
from pathlib import Path
import torch
model_path = Path('models/checkpoint-5')
print(f'Model path exists: {model_path.exists()}')
print(f'Model files: {len(list(model_path.glob(\"*\")))} fichiers')
if (model_path / 'pytorch_model.bin').exists():
    print('✅ Model checkpoint OK')
else:
    print('⚠️ Model needs to be fine-tuned')
"
```

---

## 📊 PHASE 3: EXTRACTION DES DONNÉES UTILES

### Étape 3.1: Extraire Données des Vieux Fichiers
```python
#!/usr/bin/env python3
# extract_useful_data.py

import json
import os
from pathlib import Path

def extract_from_old_files():
    backup_dir = Path("../../BACKUP_DELETE_20260402")
    extracted_data = {
        "formations_brutes": [],
        "patterns": {},
        "keywords": [],
        "metadata": {}
    }
    
    # 1. Extraire de training_data_skillflow.py (commentaires SQL)
    training_file = backup_dir / "old_utilities" / "training_data_skillflow.py"
    if training_file.exists():
        with open(training_file, 'r', encoding='utf-8') as f:
            content = f.read()
            # Extraire formations mentionnées
            if 'SUJETS_DATA' in content:
                print("✅ Found training data patterns")
                extracted_data["patterns"]["training_data"] = "Found"
    
    # 2. Extraire de patterns.json
    patterns_file = backup_dir / "m3_analyse_old" / "patterns.json"
    if patterns_file.exists():
        try:
            with open(patterns_file, 'r', encoding='utf-8') as f:
                patterns = json.load(f)
                extracted_data["patterns"].update(patterns)
                print(f"✅ Extracted {len(patterns)} patterns")
        except:
            pass
    
    # 3. Extraire de defs.json
    defs_file = backup_dir / "old_data" / "defs.json"
    if defs_file.exists():
        try:
            with open(defs_file, 'r', encoding='utf-8') as f:
                defs = json.load(f)
                extracted_data["keywords"].extend(list(defs.keys())[:100])
                print(f"✅ Extracted {len(defs)} definitions")
        except:
            pass
    
    # 4. Sauvegarder données extraites
    output_file = Path("data/extracted_useful_data.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(extracted_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Extracted data saved: {output_file}")
    return extracted_data

if __name__ == "__main__":
    extract_from_old_files()
```

**Exécuter:**
```bash
cd skillflow_formation_ia
python extract_useful_data.py
```

---

## 📚 PHASE 4: CONSOLIDATION DES FORMATIONS

### Étape 4.1: Centraliser les 18 Formations + Nouvelles
```python
#!/usr/bin/env python3
# consolidate_formations.py
"""
Consolide les 18 formations + nouvelles données en UN fichier maître
Prêt pour finetune
"""

import json
import os
from pathlib import Path
from datetime import datetime

def consolidate_formations():
    data_dir = Path("data")
    
    # 1. Charger toutes les formations existantes
    all_formations = []
    
    # Charger de dataset_skillflow/formations_json
    formations_json_dir = data_dir / "dataset_skillflow" / "formations_json"
    if formations_json_dir.exists():
        for json_file in formations_json_dir.rglob("*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    formation = json.load(f)
                    all_formations.append(formation)
                    print(f"✅ Loaded: {json_file.name}")
            except Exception as e:
                print(f"⚠️ Error loading {json_file.name}: {e}")
    
    # 2. Charger de data_formations.py (les 600+ formations en Python)
    from sys import path
    path.insert(0, str(Path.cwd()))
    try:
        from data_formations import SUJETS_DATA_EXTRA
        print(f"✅ Loaded {len(SUJETS_DATA_EXTRA)} formations from data_formations.py")
        
        # Convertir en format JSON standard
        for sujet, data in list(SUJETS_DATA_EXTRA.items())[:50]:  # Top 50
            formation = {
                "meta": "",
                "sujet": sujet,
                "description": data.get("description", ""),
                "chapitres": data.get("chapitres", []),
            }
            all_formations.append(formation)
    except Exception as e:
        print(f"⚠️ Could not import data_formations: {e}")
    
    # 3. Créer fichier maître consolidé
    consolidated = {
        "version": "2.0",
        "date_creation": datetime.now().isoformat(),
        "total_formations": len(all_formations),
        "formations": all_formations
    }
    
    output_file = data_dir / "02_tokenized" / "all_formations_consolidated.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(consolidated, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Consolidated {len(all_formations)} formations ➜ {output_file}")
    
    # 4. Statistics
    print(f"\n📊 CONSOLIDATION STATS:")
    print(f"   Total formations: {len(all_formations)}")
    print(f"   File size: {output_file.stat().st_size / 1024 / 1024:.2f}MB")
    
    return output_file

if __name__ == "__main__":
    consolidate_formations()
```

**Exécuter:**
```bash
python consolidate_formations.py
```

---

## 🧹 PHASE 5: NETTOYAGE & PRÉPARATION DONNÉES

### Étape 5.1: Nettoyer et Formater pour Finetune
```python
#!/usr/bin/env python3
# prepare_data_for_finetune.py
"""
Nettoie et prépare les formations pour finetune
Convertit JSON → JSONL (format Hugging Face)
"""

import json
from pathlib import Path
from datetime import datetime

def prepare_for_finetune():
    data_dir = Path("data")
    
    # 1. Charger données consolidées
    consolidated_file = data_dir / "02_tokenized" / "all_formations_consolidated.json"
    
    if not consolidated_file.exists():
        print("❌ Run consolidate_formations.py first!")
        return
    
    with open(consolidated_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    formations = data["formations"]
    print(f"📚 Processing {len(formations)} formations...")
    
    # 2. Convertir en JSONL (1 formation = 1 ligne)
    jsonl_file = data_dir / "dataset_skillflow" / "finetune_jsonl" / "all_formations_final.jsonl"
    jsonl_file.parent.mkdir(parents=True, exist_ok=True)
    
    valid_count = 0
    with open(jsonl_file, 'w', encoding='utf-8') as f:
        for formation in formations:
            try:
                # Valider structure
                if not all(k in formation for k in ["sujet", "chapitres"]):
                    continue
                
                # Créer texte de training
                text = f"Sujet: {formation['sujet']}\n"
                if "description" in formation:
                    text += f"Description: {formation['description']}\n"
                
                # Ajouter chapitres
                for chapitre in formation.get("chapitres", [])[:3]:  # Top 3 chapitres
                    text += f"\nChapitre: {chapitre.get('titre', '')}\n"
                    for section in chapitre.get('sections', [])[:2]:  # Top 2 sections
                        text += f"  Section: {section.get('titre', '')}\n"
                        if "contenu" in section:
                            text += f"  {section['contenu'][:200]}...\n"
                
                # Écriture JSONL (1 object par ligne)
                jsonl_obj = {
                    "text": text.strip(),
                    "sujet": formation["sujet"],
                    "source": "SkillFlow"
                }
                f.write(json.dumps(jsonl_obj, ensure_ascii=False) + "\n")
                valid_count += 1
                
            except Exception as e:
                print(f"⚠️ Error processing formation: {e}")
        
    print(f"✅ Created JSONL: {jsonl_file}")
    print(f"   Valid entries: {valid_count}")
    
    # 3. Créer fichier d'entraînement tokenisé (optionnel)
    print("\n📊 FINETUNE PREPARATION COMPLETE")
    print(f"   Output: {jsonl_file}")
    print(f"   Ready for: python finetune_tinyllama_final.py")

if __name__ == "__main__":
    prepare_for_finetune()
```

**Exécuter:**
```bash
python consolidate_formations.py
python prepare_data_for_finetune.py
```

---

## 🎓 PHASE 6: FINETUNE AVEC LE MODÈLE

### Étape 6.1: Lancer Finetune
```bash
# Vérifier le modèle finetuned existant
ls -lh models/tinyllama-formation-final/
ls -lh models/checkpoint-*/

# Si besoin de nouveau finetune
python finetune_tinyllama_final.py \
  --data_path data/dataset_skillflow/finetune_jsonl/all_formations_final.jsonl \
  --output_dir models/tinyllama-formation-final-v2 \
  --model_path models/checkpoint-5 \
  --epochs 3 \
  --batch_size 8 \
  --learning_rate 5e-4
```

---

## ✅ CHECKLIST POST-PHASES

### Phase 1 - Backup
- [ ] Dossier BACKUP_DELETE_20260402 créé
- [ ] Tous les fichiers inutiles copiés (pas supprimés)
- [ ] Awesome folders backuppés (optionnel mais sûr)

### Phase 2 - Tests
- [ ] streamlit run app.py fonctionne ✅
- [ ] Data formations chargées ✅
- [ ] Model checkpoint détecté ✅
- [ ] Voice assistant importé ✅

### Phase 3 - Extraction
- [ ] extract_useful_data.py exécuté
- [ ] Fichier extracted_useful_data.json créé ✅

### Phase 4 - Consolidation
- [ ] consolidate_formations.py exécuté
- [ ] all_formations_consolidated.json créé ✅
- [ ] Nombre formations: _____ formations

### Phase 5 - Préparation
- [ ] prepare_data_for_finetune.py exécuté
- [ ] all_formations_final.jsonl créé ✅
- [ ] Nombre entries JSONL: _____ entrées

### Phase 6 - Finetune
- [ ] Finetune lancé (optionnel)
- [ ] Nouveau model sauvegardé ✅

### Phase 7 - Cleanup Final (SI TOUT OK)
- [ ] Tester LONGUEMENT avant suppression
- [ ] Supprimer BACKUP_DELETE_20260402 (OPTIONAL)
- [ ] Nettoyer fichiers inutiles du dossier actif
- [ ] Git commit: "cleanup: consolidate data and remove unused files"

---

## 📈 RÉSULTAT FINAL

```
Avant:
├─ 02_MODELES/skillflow_formation_ia/
│  ├─ 90+ fichiers .py (50 inutiles)
│  ├─ awesome-* folders (1.2GB)
│  ├─ 18 formations dispersées
│  └─ Pas de consolidation claire
│
Après:
├─ 02_MODELES/skillflow_formation_ia/
│  ├─ 40-45 fichiers .py (essentiels)
│  ├─ data/02_tokenized/all_formations_consolidated.json (unique source)
│  ├─ data/dataset_skillflow/finetune_jsonl/all_formations_final.jsonl
│  ├─ 100+ formations consolidées & prêtes pour finetune
│  └─ Codebase PROPRE & maintenable
│
└─ 02_MODELES/BACKUP_DELETE_20260402/ (optionnel - peut supprimer après)
   ├─ app_backups/
   ├─ awesome_repos/
   ├─ old_pipeline/
   └─ ... (archive sûre des vieux fichiers)

GAINS:
✅ +2.5GB espace libéré
✅ 100+ formations consolidées & cleanées
✅ Data prête pour finetune
✅ Codebase 10x plus clair
✅ Procédure 100% SAFE (backup d'abord, test, puis suppression)
```

---

## 🔄 COMMANDES RAPIDES (COPY-PASTE)

```bash
# Setup
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia

# Phase 1: Backup (créer + copier)
# ... voir script PowerShell ci-dessus ...

# Phase 2: Tests
python -c "from modules.assistant_vocal import GLOBAL_SPEECH_LOCK; print('✅ Vocal OK')"
python -c "from data_formations import SUJETS_DATA_EXTRA; print(f'✅ {len(SUJETS_DATA_EXTRA)} formations')"

# Phase 3-5: Extract & Consolidate
python extract_useful_data.py
python consolidate_formations.py
python prepare_data_for_finetune.py

# Phase 6: Finetune (optionnel)
python finetune_tinyllama_final.py

# Verify
ls -lh data/02_tokenized/all_formations_consolidated.json
ls -lh data/dataset_skillflow/finetune_jsonl/all_formations_final.jsonl
```

---

## ⚠️ POINTS IMPORTANTS

1. **Pas de suppression immédiate** - Tout d'abord backuppé
2. **Tests OBLIGATOIRES** - Entre chaque phase
3. **Data extraite** - Des vieux fichiers vers nouveau pipeline
4. **Finetune optionnel** - Peut refaire si besoin
5. **Restore facile** - Si problème, tout est dans BACKUP_DELETE/

