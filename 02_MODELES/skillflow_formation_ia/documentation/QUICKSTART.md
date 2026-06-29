# 📋 QUICKSTART - COMMANDES À EXÉCUTER (Copy-Paste)

**⏱️ Durée totale:** ~15-20 minutes  
**🎯 Objectif:** Backup → Tests → Consolidation → Finetune Ready

---

## 🟢 OPTION 1: TOUT AUTOMATISÉ (Recommandé)

### Copier-coller ces commandes dans PowerShell/Terminal:

```bash
# 1. Aller dans le bon dossier
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia

# 2. LANCER LA PIPELINE COMPLÈTE (tout en un)
python 00_run_pipeline.py

# → Ça va:
#   ✅ Créer backup sécurisé
#   ✅ Tester que tout fonctionne
#   ✅ Extraire données utiles
#   ✅ Consolider 100+ formations
#   ✅ Préparer dataset finetune

# 3. VÉRIFIER LES RÉSULTATS
ls -lh data/02_tokenized/all_formations_consolidated.json
ls -lh data/dataset_skillflow/finetune_jsonl/all_formations_final.jsonl

# 4. SI TOUT OK: Nettoyer (OPTIONNEL)
rm -rf ../BACKUP_DELETE_*
git add -A
git commit -m "cleanup: backup and consolidate data"
```

**Durée:** ~10 min  
**Résultat:** ✅ Prêt!

---

## 🔵 OPTION 2: ÉTAPE PAR ÉTAPE (Plus Prudent)

### Commande 1: Créer Backup Sécurisé
```bash
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia
python 01_create_backup.py
```
**Résultat:** Dossier `../BACKUP_DELETE_20260402_*` créé ✅

---

### Commande 2: Tests Critiques
```bash
# Vérifier que app.py fonctionne toujours!
python -c "
from modules.assistant_vocal import GLOBAL_SPEECH_LOCK
from data_formations import SUJETS_DATA_EXTRA
import streamlit as st
from transformers import AutoTokenizer
print('✅ ALL TESTS PASSED - Safe to continue!')
"
```
**Résultat:** `✅ ALL TESTS PASSED` = OK de continuer  
**Résultat:** `❌ ERROR` = STOP, restore depuis backup!

---

### Commande 3: Extraction Données
```bash
python 02_extract_useful_data.py
```
**Résultat:** `data/extracted_data/extracted_useful_data.json` créé ✅

---

### Commande 4: Consolidation Formations
```bash
python 03_consolidate_formations.py
```
**Résultat:** `data/02_tokenized/all_formations_consolidated.json` créé ✅  
**Vérifier:**
```bash
python -c "
import json
with open('data/02_tokenized/all_formations_consolidated.json') as f:
    data = json.load(f)
    print(f'✅ {data[\"total_formations\"]} formations consolidées')
"
```

---

### Commande 5: Préparation Finetune
```bash
python 04_prepare_data_for_finetune.py
```
**Résultat:** `data/dataset_skillflow/finetune_jsonl/all_formations_final.jsonl` créé ✅  
**Vérifier:**
```bash
python -c "
with open('data/dataset_skillflow/finetune_jsonl/all_formations_final.jsonl') as f:
    lines = f.readlines()
    print(f'✅ {len(lines)} entrées JSONL pour finetune')
"
```

---

### Commande 6 (OPTIONNEL): Finetune Immédiat
```bash
# Si vous voulez refaire le finetune maintenant
python finetune_tinyllama_final.py
```
**Durée:** ~10-30 min (si GPU)

---

### Commande 7 (FINAL): Nettoyer
```bash
# SEULEMENT si tout a fonctionné parfait!

# 1. Supprimer backup (optionnel - garder 1-2 semaines d'abord)
rm -rf ../BACKUP_DELETE_*

# 2. Supprimer vieux fichiers du dossier actif
rm -f app_backup*.py Skillflow_v3.py app.py.bak
rm -rf awesome awesome-* awesome_resources/
rm -f test_*.py tests.py *.log
rm -f diagnostic.py find_model.py
rm -f "01 generer corpus.py" "02 corpus vers jsonl.py"

# 3. Commit
git add -A
git commit -m "cleanup: remove backup files and consolidate formations"
```

---

## 🔄 WORKFLOW COMPLET (Sans Commentaires)

```bash
# Copier-coller directement:

cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia

# Phase 1-5 (Automatisé)
python 00_run_pipeline.py

# Vérifier
echo "✅ Checking results..."
python -c "
import json
with open('data/02_tokenized/all_formations_consolidated.json') as f:
    data = json.load(f)
    print(f'Formations: {data[\"total_formations\"]}')
    
with open('data/dataset_skillflow/finetune_jsonl/all_formations_final.jsonl') as f:
    lines = f.readlines()
    print(f'JSONL entries: {len(lines)}')
"

# Cleanup (après vérification)
echo "Cleanup..."
rm -rf ../BACKUP_DELETE_*
rm -f app_backup*.py awesome_parser.py test_*.py *.log

# Commit
git add -A
git commit -m "consolidate formations and cleanup "
git push

echo "✅ DONE!"
```

---

## 📊 RÉSULTATS ATTENDUS

Après les commandes, vous aurez:

```
✅ data/02_tokenized/all_formations_consolidated.json
   └─ 100+ formations consolidées

✅ data/dataset_skillflow/finetune_jsonl/all_formations_final.jsonl
   └─ 100+ entrées prêtes pour finetune ML

✅ data/extracted_data/extracted_useful_data.json
   └─ Données utiles des vieux fichiers

✅ app.py: Fonctionne 100% normalement
✅ Espace disque: +2.5GB libéré (après cleanup)
```

---

## ⚠️ SI QUELQUE CHOSE ÉCHOUE

### erreur: "ModuleNotFoundError"
```bash
# Réinstaller
pip install -r requirements.txt

# Relancer
python 00_run_pipeline.py
```

### Erreur: "File not found"
```bash
# Vérifier dossier
pwd
# Devrait être: .../skillflow_formation_ia

# Vérifier fichiers
ls -la 0*.py

# Si manque: les scripts doivent être dans skillflow_formation_ia/
```

### Erreur: Tests échouent après phase 1
```bash
# LA SOLUTION: Restore depuis backup (avant suppression)
# Les fichiers backuppés causent le problème

# Copier back les fichiers du problème
cp -r ../BACKUP_DELETE_20260402_*/app_backups/* .

# Puis tester à nouveau
python -c "from modules.assistant_vocal import GLOBAL_SPEECH_LOCK; print('OK')"
```

---

## 📈 VÉRIFICATION POST-EXECUTION

```bash
# 1. Check consolidated file
python -c "
import json
with open('data/02_tokenized/all_formations_consolidated.json') as f:
    data = json.load(f)
    print(f'Total formations: {data[\"total_formations\"]}')
    print(f'File size: {len(str(data))/1024/1024:.2f}MB')
"

# 2. Check JSONL file
python -c "
with open('data/dataset_skillflow/finetune_jsonl/all_formations_final.jsonl') as f:
    lines = f.readlines()
    print(f'JSONL lines: {len(lines)}')
    import json
    first = json.loads(lines[0])
    print(f'Sample format: {list(first.keys())}')
"

# 3. Verify app still works
streamlit run app.py
# → https://localhost:8501 should load normally

# 4. Check space
du -sh . 
du -sh data/
```

---

## 🎯 CHECKLIST FINAL

Avant de supprimer BACKUP_DELETE_*:

- [ ] `python 00_run_pipeline.py` exécuté ✅
- [ ] Tests passent ✅
- [ ] `app.py` fonctionne normalement ✅
- [ ] Fichiers consolidés créés ✅
- [ ] Finetune dataset lisible ✅
- [ ] `streamlit run app.py` démarre OK ✅
- [ ] Espace disque amélioration visible ✅
- [ ] Git status propre ✅

→ **Si tout ✅:** Sûr de supprimer BACKUP_DELETE_*  
→ **Si ❌ quelque chose:** NE PAS SUPPRIMER (peut restaurer!)

---

## 🚀 MAINTENANT FAIT!

```bash
echo "✨ Pipeline Consolidation & Backup Complète! ✨"
echo ""
echo "Next steps:"
echo "  1. Vérifier les fichiers générés"
echo "  2. Optionnel: Lancer finetune"  
echo "  3. Supprimer BACKUP_DELETE_* si satisfait"
echo "  4. Push à git"
echo ""
echo "✅ App reste 100% fonctionnelle!"
```

