# 🔧 GUIDE DE TROUBLESHOOTING SKILLFLOW

## 📋 TABLE DES MATIÈRES
1. **Erreurs au lancement**
2. **Erreurs de modèle IA**
3. **Erreurs de dépendances**
4. **Erreurs de génération**
5. **Erreurs de fichiers**
6. **Erreurs de performance**

---

## 🚀 **1. ERREURS AU LANCEMENT**

### ❌ **Erreur: "ModuleNotFoundError: No module named 'streamlit'"**

**Quand ça arrive:** Dès qu'on lance `streamlit run app.py`

**Fichiers à vérifier:**
- `requirements.txt` → dépendances manquantes
- `.venv/Scripts/Activate.ps1` → environnement pas activé

**Diagnostic:**
```powershell
# Vérifier l'activation de l'environnement
echo $env:VIRTUAL_ENV
# Doit afficher: C:\...\skillflow_clean_v3\.venv
```

**Solution:**
```powershell
# 1. Activer l'environnement
.\.venv\Scripts\Activate.ps1

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer l'app
streamlit run skillflow_clean/app.py
```

**Explication du code (`app.py` ligne 1-50):**
```python
import streamlit as st  # ← Si cette ligne échoue = streamlit pas installé
from core.llm_engine import LLMEngine  # ← Si échoue = core/ pas accessible
```

**Fonctions impliquées:**
- `st.set_page_config()` (ligne 58) → configure Streamlit
- `get_engine_v3()` (ligne 167) → charge le moteur IA

---

### ❌ **Erreur: "ImportError: cannot import name 'LLMEngine'"**

**Quand ça arrive:** Après le lancement, lors de l'import des modules

**Fichiers à vérifier:**
- `core/llm_engine.py` → fichier corrompu/vide
- `skillflow_clean/core/__init__.py` → fichier vide (c'est normal!)

**Diagnostic:**
```bash
# Vérifier que le fichier existe
ls skillflow_clean/core/llm_engine.py

# Vérifier qu'il n'est pas vide
wc -l skillflow_clean/core/llm_engine.py  # Doit avoir > 100 lignes
```

**Solution:**
```python
# Dans app.py, vérifier l'import (ligne 40-48)
from core.llm_engine import LLMEngine  # ✅ Chemin relatif depuis app.py
from core.voice import VoiceAssistant
from core.pdf_gen import PDFGenerator
```

**Code à comprendre (`core/llm_engine.py` ligne 1-50):**
```python
"""
core/llm_engine.py
Moteur IA — PyTorch + HuggingFace Transformers
"""
from __future__ import annotations
import json
import logging
import os
import re
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# ── Constantes génération ──────────────────────────────────────────────────
MAX_INPUT_TOKENS   = 1024  # Max tokens en entrée
MAX_NEW_TOKENS     = 1024  # Max tokens en sortie (256 en CPU-only)
TEMPERATURE        = 0.7   # Créativité (0.1-1.0)
TOP_P              = 0.9   # Diversité des mots
REPETITION_PENALTY = 1.4   # Pénalité si mot répété
NO_REPEAT_NGRAM    = 4     # N-grams à ne pas répéter
```

**Explication:**
- `TEMPERATURE = 0.7` → modèle équilibré (précis + créatif)
- `MAX_NEW_TOKENS = 256` → limité pour CPU
- `REPETITION_PENALTY = 1.4` → évite les répétitions

---

## 🧠 **2. ERREURS DE MODÈLE IA**

### ❌ **Erreur: "RuntimeError: CUDA out of memory"**

**Quand ça arrive:** Lors de `engine.load()` ou première génération

**Fichiers à vérifier:**
- `core/llm_engine.py` → fonction `_load_model()` (ligne 100-150)
- `models/checkpoint-5/config.json` → taille du modèle

**Code problématique (`llm_engine.py` ligne 120-150):**
```python
def _load_model(self):
    """Charge le modèle PyTorch."""
    try:
        # ❌ PROBLÈME: charge tout le modèle en mémoire GPU
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            torch_dtype=torch.float32,  # ← Gros fichier
            device_map="auto"  # ← Peut mettre tout sur GPU
        )
    except RuntimeError as e:
        if "CUDA out of memory" in str(e):
            logger.error("GPU mémoire pleine!")
```

**Solution - Mode 1: Utiliser CPU**
```bash
# Modifier llm_engine.py ligne 130:
device_map = "cpu"  # Force CPU
# OU
device = "cpu"
self.model.to(device)
```

**Solution - Mode 2: Quantification 4-bit (GPU limité)**
```python
# Dans requirements.txt, décommenter:
bitsandbytes>=0.43.0

# Dans llm_engine.py:
from transformers import BitsAndBytesConfig

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
)
```

**Solution - Mode 3: Réduire tokens (CPU-only)**
```python
# Dans llm_engine.py ligne 35:
MAX_NEW_TOKENS = 256  # ← Réduit de 1024
# Temps: de 25 min → 2-3 min
```

**Diagnostic - Afficher l'erreur complète:**
```python
# Dans app.py sidebar (ligne 220-230):
status = engine.status
if status["loaded"]:
    st.success(f"✅ Modèle chargé ({status['device'].upper()})")
else:
    st.error(f"❌ Erreur: {engine.error}")
```

---

### ❌ **Erreur: "ModuleNotFoundError: No module named 'torch'"**

**Quand ça arrive:** Lors du `import torch` dans `llm_engine.py`

**Fichiers à vérifier:**
- `requirements.txt` → PyTorch manquant
- `.venv/` → environnement corrompu

**Code qui pose problème (`llm_engine.py` ligne 60-70):**
```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, TextIteratorStreamer
from accelerate import Accelerator
```

**Solution:**
```bash
# 1. Désinstaller ancienne version
pip uninstall torch -y

# 2. Installer PyTorch CPU
pip install torch --index-url https://download.pytorch.org/whl/cpu

# OU pour GPU NVIDIA
pip install torch --index-url https://download.pytorch.org/whl/cu118

# 3. Vérifier
python -c "import torch; print(torch.__version__)"
```

**Vérifier dans requirements.txt (ligne 7-10):**
```
torch>=2.1.0  # ← Doit être présent
transformers>=4.38.0
accelerate>=0.27.0
```

---

### ❌ **Erreur: "FileNotFoundError: [Errno 2] No such file or directory: 'models/checkpoint-5'"**

**Quand ça arrive:** Lors de `engine.load()`

**Fichiers à vérifier:**
- `models/checkpoint-5/` → dossier manquant
- `setup_models.py` → script téléchargement

**Code problématique (`llm_engine.py` ligne 80-100):**
```python
def __init__(self, model_path: str = None):
    """Initialise le moteur IA."""
    if model_path is None:
        # ← Cherche automatiquement dans /models
        model_path = Path(__file__).parent.parent / "models" / "checkpoint-5"
    
    if not model_path.exists():
        logger.error(f"Modèle non trouvé: {model_path}")
        self.status["path_exists"] = False
```

**Solution:**
```bash
# 1. Lancer le script de setup
python skillflow_clean/setup_models.py

# Cela télécharge:
# - Vosk (STT français) → models/vosk-model-small-fr-0.22/
# - TinyLlama (LLM) → models/checkpoint-5/

# 2. Attendre 15-30 min (dépend de la connexion)

# 3. Vérifier
ls models/checkpoint-5/config.json  # Doit exister
```

**Code dans `setup_models.py` (ligne 15-30):**
```python
def download_llm():
    """Télécharge TinyLlama depuis HuggingFace."""
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        print("pip install huggingface_hub")
        return
    
    models_dir = Path("models")
    llm_dir = models_dir / "checkpoint-5"
    
    if llm_dir.exists() and (llm_dir / "config.json").exists():
        print("✅ LLM déjà téléchargé")
        return
    
    print("📥 Téléchargement TinyLlama...")
    snapshot_download(
        repo_id="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
        local_dir=str(llm_dir),
        local_dir_use_symlinks=False  # ← Important sur Windows!
    )
```

---

## 📦 **3. ERREURS DE DÉPENDANCES**

### ❌ **Erreur: "ModuleNotFoundError: No module named 'vosk'"**

**Quand ça arrive:** Lors du lancement du Tab Chat avec microphone

**Fichiers à vérifier:**
- `requirements.txt` → vosk manquant
- `core/voice.py` → import vosk (ligne 50-60)

**Code problématique (`voice.py` ligne 50-80):**
```python
try:
    import vosk
    _VOSK_OK = True
except ImportError:
    logger.warning("Vosk non installé - STT Google utilisé")
    _VOSK_OK = False
```

**Solution:**
```bash
# Installer Vosk + dépendances audio
pip install vosk sounddevice pyttsx3 gtts pygame-ce

# Vérifier
python -c "import vosk; print('✅ Vosk OK')"
```

**À ajouter dans `requirements.txt` (ligne 25-30):**
```
vosk>=0.3.45
sounddevice>=0.4.6
pyttsx3>=2.90
gTTS>=2.5.0
pygame-ce>=2.4.0
```

---

### ❌ **Erreur: "No module named 'reportlab'"**

**Quand ça arrive:** Lors de clic "Télécharger PDF"

**Fichiers à vérifier:**
- `requirements.txt` → reportlab manquant
- `core/pdf_gen.py` → imports (ligne 15-25)

**Code problématique (`pdf_gen.py` ligne 15-25):**
```python
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Spacer, Paragraph, Table
# ← Si ces imports échouent = reportlab manquant
```

**Solution:**
```bash
pip install reportlab python-pptx
```

---

## 📝 **4. ERREURS DE GÉNÉRATION**

### ❌ **Erreur: "generation did not produce valid output"**

**Quand ça arrive:** Lors du clic "🚀 Générer" formation

**Fichiers à vérifier:**
- `core/llm_engine.py` → fonction `expand_topic()` (ligne 200-250)
- `app.py` → fonction `_build_formation_data()` (ligne 347-470)

**Diagnostic - Afficher l'erreur:**
```python
# Dans app.py, ligne 410 (fonction _build_formation_data):
with st.spinner("✍️ Génération en cours..."):
    content = engine.expand_topic(title, subject, level, category=category)
    
    # ← Ajouter après:
    if not content or len(content) < 50:
        st.warning(f"⚠️ Contenu très court: {len(content)} caractères")
```

**Code dans `llm_engine.py` (ligne 200-250):**
```python
def expand_topic(self, title: str, subject: str, level: str, category: str = "autres") -> str:
    """Expands a topic title into full content."""
    
    prompt = f"""Tu es un expert en {subject}.
Développe le sujet suivant en {level}:
TITRE: {title}

Fournis:
1. Définition claire
2. 3-4 concepts clés
3. Exemple pratique
4. Erreurs courantes

Contenu:"""
    
    try:
        response = self.generate(prompt, max_tokens=256)
        
        # ← VALIDATION: vérifie que c'est pas vide
        if not response or len(response.strip()) < 50:
            logger.warning(f"Contenu court pour {title}")
            return f"**{title}**\n(Contenu généré court - réessayez)"
        
        return response
    except Exception as e:
        logger.error(f"Erreur expand_topic: {e}")
        return f"Erreur: {str(e)}"
```

**Solution:**
```python
# Option 1: Relancer la génération (clic "Régénérer")
# Option 2: Utiliser "Force l'IA" dans la sidebar
st.checkbox("🤖 Forcer la génération IA")

# Option 3: Vérifier les tokens
# Dans sidebar (ligne 280):
temp = st.slider("Créativité IA", 0.1, 1.0, 0.7)
# Baisser la température = résultats plus prévisibles
```

---

### ❌ **Erreur: "Formation de mauvaise qualité / répétitive"**

**Quand ça arrive:** La formation générée contient du contenu répété

**Fichiers à vérifier:**
- `AUDIT_FORMATIONS.md` → liste les problèmes connus
- `core/llm_engine.py` → fonction `_post_process()` (ligne 280-300)
- `app.py` → fonction `_is_quality_content()` (ligne 345)

**Code de validation (`app.py` ligne 375-385):**
```python
# Vérifier la qualité avant retourner du cache
if not force:
    cached = st.session_state.get(f"cache_{cache_key}")
    if cached:
        # ← VALIDATION: vérifie que c'est pas de la poubelle
        if _is_quality_content(cached):
            st.success("✅ Formation de bonne qualité")
            return cached
        else:
            st.warning("⚠️ Cache de mauvaise qualité")
            del st.session_state[f"cache_{cache_key}"]
```

**Fonction de validation - À AJOUTER dans `app.py` après ligne 345:**
```python
def _is_quality_content(data: dict) -> bool:
    """Vérifie la qualité du contenu généré."""
    if not data or "chapters" not in data:
        return False
    
    chapters = data.get("chapters", [])
    if len(chapters) < 2:
        return False  # Trop peu de chapitres
    
    # Vérifier pas de répétition extrême
    for ch in chapters:
        sections = ch.get("sections", [])
        if len(sections) < 2:
            return False  # Pas assez de sections
        
        # Vérifier diversité du contenu
        contents = [s.get("content", "") for s in sections]
        if len(set(contents[:100])) < 3:  # Premier 100 chars
            return False  # Contenu trop similaire
    
    return True  # Qualité acceptable
```

**Solution - Régénérer en haute densité:**
```python
# Dans tab_formation (ligne 520):
if st.button("♻️ Régénérer"):
    # Force la régénération
    st.session_state["force_regen"] = True
    st.rerun()
```

---

## 📁 **5. ERREURS DE FICHIERS**

### ❌ **Erreur: "JSON decode error" lors de chargement formation**

**Quand ça arrive:** `data/formations_json/[categorie]/formation.json` corrompu

**Fichiers à vérifier:**
- `data/formations_json/` → fichiers JSON
- `data/courses.py` → fonction `get_course()` (ligne 80-120)

**Code de chargement (`courses.py` ligne 80-120):**
```python
def get_course(subject: str) -> dict | None:
    """Récupère une formation depuis les JSON locaux."""
    subject_clean = subject.lower().strip()
    
    # Chercher dans toutes les catégories
    json_dir = Path(__file__).parent / "formations_json"
    
    for category_dir in json_dir.iterdir():
        if not category_dir.is_dir():
            continue
        
        json_file = category_dir / f"{subject_clean.replace(' ', '_')}.json"
        
        if json_file.exists():
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    return json.load(f)  # ← ERREUR ICI si JSON corrompu
            except json.JSONDecodeError as e:
                logger.error(f"JSON corrompu: {json_file} - {e}")
                return None
    
    return None
```

**Diagnostic:**
```bash
# Valider le JSON
python -m json.tool data/formations_json/tech/python.json

# Si erreur = fichier corrompu
```

**Solution - Recréer les formations:**
```bash
# 1. Supprimer les formations corrompues
rm -r skillflow_clean/data/formations_json/

# 2. Régénérer toutes les formations
python skillflow_clean/data/generate_70_formations.py

# 3. Attendre ~30-60 min (dépend CPU)
```

---

### ❌ **Erreur: "Permission denied" lors de sauvegarde PDF**

**Quand ça arrive:** Lors du clic "📥 Télécharger PDF"

**Fichiers à vérifier:**
- `core/pdf_gen.py` → fonction `course()` (ligne 100-150)
- `app.py` → fonction `tab_formation()` (ligne 540-550)

**Code problématique (`pdf_gen.py` ligne 100-150):**
```python
def course(self, subject: str, level: str, days: int, data: dict) -> bytes:
    """Génère PDF du cours complet."""
    buf = io.BytesIO()
    
    try:
        doc = SimpleDocTemplate(buf, pagesize=A4)  # ← Crée en mémoire
        story = []
        
        # Ajouter contenu...
        doc.build(story)
        
    except IOError as e:
        logger.error(f"Erreur écriture PDF: {e}")
        return b""
    
    buf.seek(0)
    return buf.getvalue()  # ← Retourne les bytes
```

**Solution - Vérifier les permissions:**
```bash
# Vérifier le dossier de travail
ls -la skillflow_clean/

# Doit avoir permissions rw-
# Si pas: changer permissions
chmod 755 skillflow_clean/
```

---

## ⚡ **6. ERREURS DE PERFORMANCE**

### ❌ **Erreur: "Streamlit not responding" / Freeze

**Quand ça arrive:** Lors de génération sur CPU-only

**Fichiers à vérifier:**
- `core/llm_engine.py` → paramètres tokenization (ligne 35-45)
- `app.py` → fonction `_build_formation_data()` (ligne 410-430)

**Code à optimiser (`app.py` ligne 410-430):**
```python
# ❌ LENT: génère 5 chapitres × 512 tokens = 25+ min
for i, title in enumerate(plan):
    with st.spinner(f"Chapitre {i+1}/{len(plan)}..."):
        content = engine.expand_topic(title, subject, level)
```

**Solution - Réduire les tokens:**
```python
# ✅ RAPIDE: 3 chapitres × 256 tokens = 2-3 min

# Dans llm_engine.py ligne 35:
MAX_NEW_TOKENS = 256  # ← Changé de 1024

# Dans app.py ligne 410:
plan = full_plan[:3] if len(full_plan) > 3 else full_plan  # ← Limité à 3
```

**Afficher progression - Modifier `app.py` ligne 410-425:**
```python
progress_bar = st.progress(0)
status_container = st.empty()

for i, title in enumerate(plan):
    remaining = len(plan) - i
    
    # Afficher temps estimé
    status_container.warning(f"⏱️ ~{remaining * 30}s restants...")
    
    # Mettre à jour la barre
    progress_bar.progress((i + 1) / len(plan))
    
    with st.spinner(f"Chapitre {i+1}/{len(plan)}..."):
        content = engine.expand_topic(title, subject, level)
```

---

## 🔍 **7. FICHIERS CLÉS À COMPRENDRE**

| Fichier | Ligne clé | Fonction | Erreur courante |
|---------|----------|----------|-----------------|
| **app.py** | 167 | `get_engine_v3()` | ModuleNotFoundError |
| **app.py** | 347-470 | `_build_formation_data()` | Contenu répétitif |
| **core/llm_engine.py** | 120-150 | `_load_model()` | CUDA out of memory |
| **core/llm_engine.py** | 200-250 | `expand_topic()` | Output vide |
| **data/courses.py** | 80-120 | `get_course()` | JSON decode error |
| **core/pdf_gen.py** | 100-150 | `course()` | Permission denied |
| **core/voice.py** | 50-80 | import vosk | ModuleNotFoundError |

---

## 📊 **CHECKSUM DIAGNOSTIC RAPIDE**

```bash
# 1. Vérifier l'environnement
echo $env:VIRTUAL_ENV  # Doit montrer .venv

# 2. Vérifier les dépendances
pip list | grep streamlit  # Doit être ≥1.32.0

# 3. Vérifier les modèles
ls models/checkpoint-5/config.json
ls models/vosk-model-small-fr-0.22/

# 4. Lancer le test
python -c "import torch; import streamlit; print('✅ OK')"

# 5. Lancer l'app
streamlit run skillflow_clean/app.py
```

---

## 💡 **AIDE RAPIDE PAR ERREUR**

| Erreur | Fichier | Ligne | Fix rapide |
|--------|---------|-------|-----------|
| `ModuleNotFoundError: streamlit` | requirements.txt | 8 | `pip install -r requirements.txt` |
| `RuntimeError: CUDA out of memory` | llm_engine.py | 135 | Changer device_map="cpu" |
| `FileNotFoundError: checkpoint-5` | setup_models.py | 25 | `python setup_models.py` |
| `JSON decode error` | courses.py | 110 | Supprimer JSON corrompu |
| `generation did not produce output` | llm_engine.py | 220 | Vérifier TEMPERATURE |
| `Permission denied` | pdf_gen.py | 120 | `chmod 755 skillflow_clean/` |
| `Streamlit not responding` | app.py | 410 | Réduire MAX_NEW_TOKENS |

---

## 📚 **PROCHAINES ÉTAPES**

1. **Créer un fichier log** pour tracker les erreurs
2. **Ajouter des tests** dans `scratch/test_llm.py`
3. **Documenter les perfs** dans `CPU_OPTIMIZATION.md`
4. **Maintenir le checksum** des dépendances

Vous avez une erreur spécifique? Dites-moi le **message complet** et je vais vous aider! 🚀
