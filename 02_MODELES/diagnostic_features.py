#!/usr/bin/env python3
"""
DIAGNOSTIC COMPLET: Vérifier tous les dépendances audio et fonctionnalités.
Exécution directe (pas de Streamlit) pour voir les vrais logs.
"""

import sys
import json
from pathlib import Path

# Basedir
BASEDIR = Path(__file__).parent / "skillflow_formation_ia"
sys.path.insert(0, str(BASEDIR))

print("\n" + "="*80)
print("🔍 DIAGNOSTIC COMPLET FEATURES + AUDIO DEPENDENCIES")
print("="*80 + "\n")

# ─────────────────────────────────────────────────────────────────────────────
# 1. VÉRIFIER LES DÉPENDANCES AUDIO
# ─────────────────────────────────────────────────────────────────────────────

deps_status = {}

print("📦 DÉPENDANCES AUDIO:")
print("-" * 80)

deps_to_check = [
    ("vosk", "Speech Recognition (Offline - French/English)"),
    ("sounddevice", "Audio Input Stream"),
    ("pyttsx3", "Text-to-Speech (Offline)"),
    ("speech_recognition", "Google Speech Recognition (Fallback)"),
    ("pyaudio", "PyAudio (Required by speech_recognition)"),
    ("gtts", "Google Text-to-Speech"),
    ("pygame", "Audio Playback"),
]

for module_name, description in deps_to_check:
    try:
        __import__(module_name)
        status = "✅"
        deps_status[module_name] = True
        print(f"  {status} {module_name:20} - {description}")
    except ImportError as e:
        status = "❌"
        deps_status[module_name] = False
        print(f"  {status} {module_name:20} - {description}")
        print(f"     └─ {str(e)}")

# ─────────────────────────────────────────────────────────────────────────────
# 2. VÉRIFIER LES MODÈLES VOSK
# ─────────────────────────────────────────────────────────────────────────────

print("\n📁 MODÈLES VOSK:")
print("-" * 80)

vosk_models = [
    "models/vosk-model-small-fr-0.22",
    "models/vosk-model-fr-0.22",
    "models/vosk-model-small-en-us-0.15",
    "models/vosk-model-en-us-0.22",
]

models_found = []
for model in vosk_models:
    if Path(model).exists():
        models_found.append(model)
        print(f"  ✅ {model}")

if not models_found:
    print(f"  ❌ Aucun modèle Vosk trouvé")

# ─────────────────────────────────────────────────────────────────────────────
# 3. TEST: INITIALISER ASSISTANT VOCAL
# ─────────────────────────────────────────────────────────────────────────────

print("\n🎤 INITIALISATION ASSISTANT VOCAL:")
print("-" * 80)

try:
    from modules.assistant_vocal import AssistantVocal
    print(f"  ✅ Import: modules.assistant_vocal.AssistantVocal")
    
    # Créer instance
    av = AssistantVocal()
    print(f"  ✅ Instance créée")
    
    # Vérifier disponibilité
    is_available = av.est_disponible()
    print(f"  {'✅' if is_available else '❌'} est_disponible(): {is_available}")
    
    # Tester TTS
    if deps_status.get("pyttsx3", False):
        print(f"  ✅ TTS (pyttsx3) disponible")
    else:
        print(f"  ❌ TTS (pyttsx3) manquant")
    
    # Tester reconnaissance
    if av.recognizer is not None:
        print(f"  ✅ Reconnaissance Vosk initialisée")
    else:
        print(f"  ⚠️  Reconnaissance Vosk non disponible (modèle manquant?)")
        
except Exception as e:
    print(f"  ❌ Erreur initialisation AssistantVocal: {e}")
    import traceback
    traceback.print_exc()

# ─────────────────────────────────────────────────────────────────────────────
# 4. VÉRIFIER LES DOSSIERS DONNÉES
# ─────────────────────────────────────────────────────────────────────────────

print("\n📂 DOSSIERS DONNÉES:")
print("-" * 80)

data_folders = [
    ("Formations", "data/dataset_skillflow/formations_json"),
    ("Dictionnaire", "data/dictionnaire.json"),
]

for name, path in data_folders:
    p = Path(BASEDIR / path)
    if p.exists():
        if p.is_dir():
            count = len(list(p.glob("*.json")))
            print(f"  ✅ {name:20} - {path} ({count} fichiers)")
        else:
            size = p.stat().st_size
            print(f"  ✅ {name:20} - {path} ({size} bytes)")
    else:
        print(f"  ❌ {name:20} - {path} (NOT FOUND)")

# ─────────────────────────────────────────────────────────────────────────────
# 5. VÉRIFIER LES MODULES CALLABLES
# ─────────────────────────────────────────────────────────────────────────────

print("\n⚙️  MODULES CALLABLE:")
print("-" * 80)

modules_to_check = {
    "modules.vocal": ["AssistantVocal", "analyser_commande_formation", "detecter_sujet"],
    "modules.chatbot": ["charger_ou_creer_assistant"],
    "modules.rag_pipeline": ["charger_formations_enrichies", "rechercher_contexte"],
}

for module_name, functions in modules_to_check.items():
    try:
        mod = __import__(module_name, fromlist=functions)
        print(f"  ✅ {module_name}")
        for func_name in functions:
            if hasattr(mod, func_name):
                print(f"     ├─ {func_name}: ✅")
            else:
                print(f"     └─ {func_name}: ❌")
    except Exception as e:
        print(f"  ❌ {module_name}: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# 6. RÉSUMÉ ET RECOMMANDATIONS
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "="*80)
print("📋 RÉSUMÉ")
print("="*80 + "\n")

# Vérification audio complète
audio_ok = all([
    deps_status.get("sounddevice", False),
    deps_status.get("pyttsx3", False),
])

speech_ok = deps_status.get("vosk", False) or deps_status.get("speech_recognition", False)

print(f"  Dépendances Audio:     {'✅ OK' if audio_ok else '❌ MANQUANTES'}")
print(f"  Speech Recognition:    {'✅ OK' if speech_ok else '❌ MANQUANTE'}")
print(f"  Modèles Vosk:          {'✅ OK' if models_found else '⚠️  MANQUANTS'}")

if not audio_ok:
    print("\n⚠️  ACTIONS RECOMMANDÉES:")
    missing = []
    if not deps_status.get("sounddevice"):
        missing.append("sounddevice")
    if not deps_status.get("pyttsx3"):
        missing.append("pyttsx3")
    if missing:
        cmd = f"pip install {' '.join(missing)}"
        print(f"  1. Installer dépendances audio:")
        print(f"     {cmd}")

if not speech_ok:
    print(f"  2. Pour la reconnaissance vocale, installer vosk OU speech_recognition")

print("\n" + "="*80 + "\n")
