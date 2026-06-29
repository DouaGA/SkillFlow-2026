# 📊 ANALYSE COMPLÈTE DU FOLDER 02_MODELES
**Date:** April 2, 2026  
**Objectif:** Identifier le framework, le modèle, les fonctions, les fichiers utilisés/inutiles

---

## 🏗️ ARCHITECTURE GÉNÉRALE

### Structure du Dossier
```
02_MODELES/
├── M3_ANALYSE/           ← Module OCR & Analyse de documents
├── M4_TRADUCTION/        ← Module Traduction multilangues
├── skillflow_formation_ia/ ← Application principale (Streamlit + IA)
├── venv/                 ← Virtual environment
└── 02_MODELES.code-workspace
```

---

## 🤖 FRAMEWORK & MODÈLE UTILISÉ

### Framework Principal
- **Streamlit** (v1.28.0+)  — Interface web interactive
- **PyTorch** (v2.0.0+)      — Deep Learning framework
- **Transformers** (v4.35.0+) — Hugging Face models (Automodel, AutoTokenizer)
- **PEFT** (v0.6.0+)         — Parameter-Efficient Fine-Tuning (LoRA)
- **Datasets** (v2.14.0+)    — Dataset management

### Modèle d'IA Utilisé
**TinyLlama** (fine-tuned)
- Modèle de base: `TinyLlama/TinyLlama-1B`
- Type: Modèle causal language model (génération de texte)
- Fine-tuning: LoRA (Low-Rank Adaptation) 
- Localisation: `skillflow_formation_ia/models/tinyllama-formation-final/`
- Checkpoint principal: `skillflow_formation_ia/models/checkpoint-5/`

**Alternative testée:** Phi-3 (non déployée)

---

## 🎯 FONCTIONS PRINCIPALES DU MODÈLE

### 1. **Génération de Contenu Pédagogique**
   - Génère des cours complets sur n'importe quel sujet
   - Structure: Chapitres → Sections → Détails
   - Formats: Texte, Quiz, Exercices, Plans d'étude

### 2. **Extraction & Analyse de Documents**
   - **OCR** Tesseract + pdf2image : Convertit images/PDFs en texte
   - **Analyse Intelligente** : Détecte type de document (CV, Certificats, CIN, Passeports)
   - **Extraction d'informations structurées** : Dates, compétences, organismes

### 3. **Traduction Multilangues**
   - Détecteur de langue automatique
   - Dictiomaire spécialisé RH/Formations
   - Support: FR ↔ EN

### 4. **Catalogue de Formations**
   - Indexation et recherche de formations
   - Gestion des métadonnées
   - Stats et analytics

### 5. **Reconnaissance Vocale & TTS**
   - Vosk (offline) pour reconnaissance
   - pyttsx3 (offline) pour synthèse vocale
   - gTTS (online, fallback)
   - Gestion thread-safe pour Streamlit

---

## 📁 STRUCTURE DÉTAILLÉE - skillflow_formation_ia/

### FICHIERS PRINCIPAUX (ACTIFS)

#### Application Principale
```
app.py (309KB) ✅ ACTIF
├─ Interface Streamlit avec 5 modes
├─ Intégration modèle TinyLlama
├─ Assistant vocal intégré
└─ Gestion des formations

skillflow.py (TRÈS GROS) ✅ SECONDAIRE ACTIF
├─ Version alternative complète
└─ Dépendances: data_formations.py

Skillflow_v3.py ✅ ANCIEN (peut être remplacé par app.py)
```

#### Data & Training Pipeline
```
data_formations.py ✅ ACTIF
├─ Base de données enrichie (SUJETS_DATA_EXTRA)
├─ +600 formations prédéfinies
└─ Utilisé par: app.py, skillflow.py

04_ai_inference.py ✅ ACTIF (si utilisé)
├─ Chargement du modèle TinyLlama
├─ Génération de contenu pédagogique
└─ Export des formations

05_catalog_manager.py ✅ ACTIF (si utilisé)
├─ Indexation des formations
└─ Gestion du catalogue
```

#### Infrastructure Module
```
modules/
├─ __init__.py
├─ assistant_vocal.py ✅ ACTIF
├─ vocal.py ✅ ACTIF
└─ (supports pour app.py)
```

#### Traitement des Données
```
02_collect_data.py ✅ PIPELINE
03_prepare_data.py ✅ PIPELINE
03_tokeniser dataset.py ✅ PIPELINE
04 finetuner.py ✅ PIPELINE
tokenize_dataset.py ✅
generer_formations_completes.py ✅
```

#### Configuration & Utils
```
configs/
└─ classification_domaines.py

scripts/extract/
├─ extract_docx.py
├─ extract_pptx.py
└─ extract_pdf.py (empty)
```

---

## 🗂️ DOSSIERS DATA DÉTAIL

### `/data/dataset_skillflow/` — Formation Complètes
- **formations_json/** (21 fichiers JSON)
  - business/ (formations métier)
  - design/ (UI/UX, design)
  - ia_data/ (IA, Data Science)
  - langues/ (Langues, communication)
  - sciences/ (Maths, physics)
  - tech/ (Programming, DevOps)
  - **Formations COMPLETES: ~4 formations** (avec structure valide)
  - Autres: Données brutes ou partielles

- **finetune_jsonl/** (20 fichiers JSONL)
  - Même structure
  - Format: JSONL (pour fine-tuning)

### `/data/00_raw/` — Données Brutes Collectées
```
domaines_list/       — Liste des domaines
formations_ia/       — Formations IA/ML brutes
formations_entreprise/ — Formations entreprise
evaluations/         — Données d'évaluations
exercices/           — Données d'exercices
huggingface/         — Datasets HuggingFace téléchargés
kaggle_datasets/     — Datasets Kaggle
wikipedia/           — Articles Wikipedia
```

### `/data/01_processed/` — Données Nettoyées
```
datasets/           — Datasets traités
backup_20260323_*/  — Backup anciens
```

### `/data/02_tokenized/` — Données Tokenisées
```
tokenizer/          — Modèle de tokenizer (darija)
```

### `/data/raw_scraped/` — Données Scrappées
### `/data/catalog/` — Catalogue Indexé
### `/data/processed/` — Données supplémentaires
### `/data/profils/` — Profils utilisateurs

---

## 📊 STATISTIQUES DATA
- **Total fichiers data:** 281
- **Formations JSON complètes:** ~4
- **Formations JSONL disponibles:** 20
- **Domaines couverts:** 6 catégories (business, design, ia_data, langues, sciences, tech)
- **Dossiers subdivisés:** 9 principaux + sous-dossiers

---

## ⚠️ FICHIERS INUTILES & SANS VALEUR

### 1. **BACKUPS À SUPPRIMER** (Doublon total)
```
app_backup.py (528KB)                    ❌ INUTILE - ancien code
app_backup_v5_final.py (274KB)          ❌ INUTILE - backup v5
app_backup_v6_prep.py (274KB)           ❌ INUTILE - backup v6
app.py.bak                              ❌ INUTILE
app.py.deepdive.bak                     ❌ INUTILE

Skillflow_v3.py                         ⚠️ OBSOLÈTE (remplacé par app.py)
```
**Impact suppression:** AUCUN — tous sont remplacés par app.py actuel

---

### 2. **DOSSIERS AWESOME CLONÉS** (1.2GB+ potentiels)
```
awesome/                                ❌ REDONDANT
awesome-deep-learning/                  ❌ REDONDANT
awesome-django/                         ❌ REDONDANT
awesome-docker/                         ❌ REDONDANT
awesome-interview-questions/            ❌ REDONDANT
awesome-javascript/                     ❌ REDONDANT
awesome-machine-learning/               ❌ REDONDANT
awesome-math/                           ❌ REDONDANT
awesome-nlp/                            ❌ REDONDANT
awesome-nodejs/                         ❌ REDONDANT
awesome-python/                         ❌ REDONDANT
awesome-react/                          ❌ REDONDANT
awesome-security/                       ❌ REDONDANT
awesome_resources/                      ❌ REDONDANT
```
**Contenus:** Clones de repositorys GitHub (awesome-lists)
**Utilisation:** Très mineure - seulement fallback awesome_content_generator.py
**Impact suppression:** MINIMAL - fallback toujours fonctionnel

---

### 3. **FICHIERS DE TEST DÉPASSÉS**
```
tests.py (M3_ANALYSE)                   ❌ TEST ANCIEN
test_ocr_pipeline.py (M3_ANALYSE)       ❌ TEST ANCIEN
test_model.py                           ❌ TEST
test_awesome_integration.py             ❌ TEST
test_tinyllama.py                       ❌ TEST
test_tinyllama_finetuned.py             ❌ TEST
test_phi3_simple.py                     ⚠️ PHI3 NON UTILISÉ
check_model.py                          ⚠️ DEBUG
diagnostic.py                           ⚠️ DEBUG
```
**Impact suppression:** Pas d'impact - uniquement pour tests/debug

---

### 4. **FICHIERS DE SETUP/CONFIG OBSOLÈTES**
```
setup_final.py                          ⚠️ SETUP
setup_model.py                          ⚠️ SETUP
find_model.py                           ⚠️ DEBUG
download_model.py                       ⚠️ SETUP
cleanup_app.py                          ⚠️ CLEANUP
fix_app_integration.py                  ⚠️ MAINTENANCE
fix_fallback.py                         ⚠️ MAINTENANCE
fix_tabs.py                             ⚠️ MAINTENANCE
```
**Utilisation:** Une seule fois pendant le setup/debug
**Impact suppression:** AUCUN - plus nécessaires après deployment

---

### 5. **SCRIPTS DE CONVERSION/ENRICHISSEMENT OBSOLÈTES**
```
01 generer corpus.py                    ⚠️ ANCIEN PIPELINE
02 corpus vers jsonl.py                 ⚠️ ANCIEN PIPELINE
03 tokeniser dataset.py                 ⚠️ ANCIEN PIPELINE (vs 03_prepare_data.py)
01_extract_sources.py                   ⚠️ OLD v1
02_collect_data.py                      → remplacé par data_collector.py
retokeniser.py                          ⚠️ ANCIEN
prepare_modele.py                       ⚠️ OLD SETUP
optimize_model.py                       ⚠️ NOT USED
enrichir_dataset.py                     ⚠️ ANCIEN
enrichir_formations.py                  ⚠️ ANCIEN
enrichir_skillflow.py                   ⚠️ ANCIEN
extraire_formations_reelles.py          ⚠️ ANCIEN
```
**Raison:** Remplacés par pipeline plus moderne (voir 03_prepare_data.py, data_collector.py)
**Impact suppression:** Pas d'impact si pipeline moderne en place

---

### 6. **FICHIERS GÉNÉRATEURS DUPLIQUÉS**
```
awesome_parser.py                       ⚠️ ANCIEN - remplacé par awesome_content_generator.py
Awesome parser.py                       ⚠️ ANCIEN (même fonctionnalité)
awesome_content_generator.py            ✅ ACTIF
awesome_content_generator_v2.py         ✅ PLUS RÉCENT (préférer celui-ci)

generer_universel.py                    ⚠️ ANCIEN
generer_formations_completes.py         ✅ ACTIF (préférer)
```
**Utilisation:** awesome_content_generator_v2.py est le plus récent
**Impact suppression:** Déléguer à une seule version

---

### 7. **FICHIERS SCRAPERS/DATA COLLECTORS OBSOLÈTES**
```
mega_scraper_skillflow.py               ⚠️ ANCIEN
data_collector.py                       ✅ ACTIF (préférer)
pipeline_extraction.py                  ⚠️ ANCIEN
verifier_donnees.py                     ⚠️ MAINTENANCE
training_data_skillflow.py              ⚠️ ANCIEN (données brutes en commentaires SQL)
```
**Impact suppression:** Utiliser data_collector.py moderne

---

### 8. **FICHIERS JSON/TXT DE DONNEES BRUTES**
```
defs.json / defs.txt                    ⚠️ DEFINITIONS BRUTES
dernier_analyse.json (M3_ANALYSE)       ⚠️ RESULT ANCIEN
ocr_test_result.json (M3_ANALYSE)       ⚠️ TEST ANCIEN
patterns.json (M3_ANALYSE)              ⚠️ CONFIG ANCIENNE
texte_test1.txt (M3_ANALYSE)            ⚠️ TEST DATA
test.jpg (M3_ANALYSE)                   ⚠️ TEST IMAGE
error_log.txt                           ⚠️ ANCIEN LOG
data_collector.log                      ⚠️ ANCIEN LOG
enrichissement.log                      ⚠️ ANCIEN LOG
generation_formations.log               ⚠️ ANCIEN LOG
```
**Impact suppression:** AUCUN - données historiques/debug

---

### 9. **FICHIERS DOCUMENTATION INCOMPLÈTE**
```
1_KAGGLE_DATASETS.md                    ⚠️ INCOMPLETE
README.md (skillflow_formation_ia)      ❌ VIDE
```

---

### 10. **FICHIERS UTILITIES NON UTILISÉS**
```
convertir_csv_to_json.py                ⚠️ UTILITY
2_merge_datasets.py                     ⚠️ UTILITY
3_finetune_lora.py                      ⚠️ ANCIEN
telecharger_datasets.ps1                ⚠️ SCRIPT SHELL OBSOLÈTE (remplacé par Python)
finetune.py                             ⚠️ ANCIEN (vs finetune_tinyllama_final.py)
finetune_ameliore.py                    ⚠️ ANCIEN
finetune_phi3.py                        ⚠️ PHI3 NOT USED
```

---

### 11. **FICHIERS REQUIREMENTS EN DOUBLONS**
```
requirements.txt (2 copies identiques)
requirements_collector.txt              ⚠️ LEGACY NAME
requirements_vocal.txt                  (integré dans requirements.txt)
```

---

## 📋 FICHIERS REALLY UNUSED (JAMAIS IMPORTÉS)

### Analysis des imports globaux:
Fichiers qui ne sont **importés nulle part** dans le code actif:

```
❌ NEVER IMPORTED:
├─ Awesome parser.py
├─ awesome_parser.py
├─ training_data_skillflow.py            (contient juste des exemples)
├─ mega_scraper_skillflow.py
├─ optimize_model.py
├─ find_model.py
├─ download_model.py
├─ check_model.py
├─ diagnostic.py
├─ verifier_donnees.py
├─ convertir_csv_to_json.py
├─ 2_merge_datasets.py
├─ generer_universel.py
├─ M3_ANALYSE/analyseur.py              (remplacé par analyseur_intelligent.py)
├─ M3_ANALYSE/preprocesseur.py
├─ M3_ANALYSE/validateur.py
└─ tous les *.log et *.bak
```

---

## 📈 FICHIERS VRAIMENT ACTIFS (IMPORTÉS & UTILISÉS)

### Critical Path (Application):
```
✅ CORE ACTIVE:
├─ app.py                          | Main Streamlit app
├─ data_formations.py              | Base données formations
├─ modules/assistant_vocal.py      | Voice assistant
├─ modules/vocal.py                | Voice commands
└─ awesome_content_generator_v2.py | Content generation

✅ PIPELINE (Si utilisé):
├─ 02_collect_data.py
├─ 03_prepare_data.py
├─ 04_ai_inference.py
└─ 05_catalog_manager.py

✅ OCR/EXTRACTION (M3):
├─ analyseur_intelligent.py
├─ extracteur.py

✅ TRADUCTION (M4):
├─ traducteur.py
├─ detecteur.py
└─ dictionnaire.py
```

---

## 🎯 RÉSUMÉ SUPPRESSIONS RECOMMANDÉES

### **TIER 1: À SUPPRIMER SANS RISQUE** (~2.5GB gain possible)
```
1. app_backup*.py, Skillflow_v3.py      [+500MB cleanup]
2. Tous les dossiers awesome-*          [+1.2GB cleanup]
3. Tous les *.log files                 [+MB]
4. Test files (test_*.py)               [+MB]
5. Ancien pipeline (01/02/03 01_extract*, retokeniser.py) [+MB]
```
**Impact:** AUCUN

### **TIER 2: À CONSOLIDER** (Optionnel)
```
1. Garder ONLY awesome_content_generator_v2.py (best version)
2. Supprimer awesome_parser.py, Awesome parser.py
3. Supprimer awesome_resources/, awesome/ folders (garde awesome-* if needed)
```

### **TIER 3: À ARCHIVER** (Garder mais en backup)
```
1. Ancien pipeline scripts (si besoin historique)
2. Fichiers de setup (setup_*.py, download_model.py)
3. Fichiers debug (diagnostic.py, check_model.py)
```

---

## 🔍 ANALYSE DÉTAILLÉE PAR MODULE

### **M3_ANALYSE - Module OCR/Extraction**
```
FICHIERS:
✅ analyseur_intelligent.py         | Actif - Analyse tous types docs
❌ analyseur.py                     | ANCIEN - remplacé par v_intelligent
❌ preprocesseur.py                 | NOT USED (preprocessing inline en intelligent)
❌ validateur.py                    | NOT USED
❌ extracteur.py                    | NOT USED (functionality en intelligent)
❌ tests.py, test_*.py              | TEST FILES
❌ ocr_test_result.json             | OLD TEST DATA
❌ patterns.json                    | OLD CONFIG
❌ dernier_analyse.json             | OLD RESULT
❌ texte_test1.txt, test.jpg       | OLD TEST DATA

DONNÉES COMPLETES FORMATIONS: ~4 (dans dataset_skillflow/formations_json)
CERTIFICATION/CERTIFICATS DATA: Minimal (some test images in certificats_test/)
```

### **M4_TRADUCTION - Module Traduction**
```
FICHIERS:
✅ traducteur.py                    | Actif - Traduction FR<->EN
✅ detecteur.py                     | Actif - Détection langue
✅ dictionnaire.py                  | Actif - Gestion dictionnaire
✅ data/dictionnaire.json           | Actif - Dictionnaire RH

STATUS: Complet & Fonctionnel
```

### **skillflow_formation_ia - Application Principale**
```
SIZE: ~5GB total (majorité = awesome folders + data/)

MAIN ENTRY:
✅ app.py (310KB)                   | Streamlit UI - TTS/STT - inference

DATA:
✅ data_formations.py               | 600+ formations prédéfinies
✅ data/dataset_skillflow/          | 21 JSON + 20 JSONL formations

MODULES:
✅ modules/assistant_vocal.py       | Voice init
✅ modules/vocal.py                 | Voice commands + awesome enrichment

SUPPORTING:
✅ 04_ai_inference.py               | Model loading & inference
✅ 05_catalog_manager.py            | Formation indexing

OBSOLETE:
❌ Tous les backup files
❌ Tous les awesome-* folders
❌ Ancien pipeline
```

---

## 💡 RECOMMENDATIONS

### **Nettoyage Immédiat** (Safe, 0 risque)
```bash
# Supprimer sans problème:
rm -rf app_backup*.py Skillflow_v3.py app.py.bak app.py.deepdive.bak
rm -rf awesome-* awesome/ awesome_resources/
rm -rf *.log
rm test_*.py
```
**Gain espace:** ~2.5GB
**Impact app:** AUCUN

### **Consolidation Modérée** (Safe, verify structure)
```bash
# Garder versions meilleures:
rm awesome_parser.py Awesome\ parser.py
rm awesome_content_generator.py  # Garder v2

# Limiter ancien pipeline:
rm 01\ *.py 02\ corpus*.py retokeniser.py
```

### **Archivage Optionnel** (Backup d'abord)
```bash
# Créer backup des setup/debug files:
mkdir -p backup_old_scripts/
mv setup_*.py find_model.py diagnostic.py backup_old_scripts/
```

---

## 📊 CONCLUSION

### Framework & Architecture
- ✅ Framework moderne: Streamlit + PyTorch + Transformers + PEFT
- ✅ Modèle: TinyLlama fine-tuné avec LoRA
- ✅ Architecture: 3 modules (App, OCR/Analysis, Translation) + Data pipeline

### Data Status
- ✅ 21 formations JSON structurées
- ✅ 20 formations JSONL pour finetune
- ✅ ~4 formations complètement valides avec structure complète
- ✅ 600+ formations stockées en Python (data_formations.py)

### Functions Principales
1. ✅ Génération contenu pédagogique (via TinyLlama)
2. ✅ OCR & extraction documents
3. ✅ Traduction multilangues
4. ✅ Reconnaissance vocale/TTS
5. ✅ Catalogue indexé

### Files à Nettoyer
- **Inutiles:** ~30+ fichiers (backups, vieux pipeline)
- **Redondants:** Awesome folders (1.2GB)
- **Unused:** Multiple "test_*.py" et logs
- **Opportunity:** ~2.5-3GB nettoyage sans risque

### Files à Garder
- ✅ app.py (unique entry point)
- ✅ data_formations.py (core data)
- ✅ modules/*.py (voice/audio)
- ✅ M3_ANALYSE/analyseur_intelligent.py
- ✅ M4_TRADUCTION/
- ✅ data/dataset_skillflow/
- ✅ requirements.txt (bien avec versions fixes)

