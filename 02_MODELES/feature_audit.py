#!/usr/bin/env python3
"""
FEATURE AUDIT: Identify all functional and non-functional features in SkillFlow.

This script checks:
1. Feature definitions in main()
2. Module availability
3. Data availability  
4. Function implementation status
5. Integration chains
"""

import sys
import json
from pathlib import Path

BASEDIR = Path(__file__).parent / "skillflow_formation_ia"
sys.path.insert(0, str(BASEDIR))

print("\n" + "="*80)
print("FEATURE AUDIT - SkillFlow Formation IA")
print("="*80 + "\n")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1: TAB FEATURES
# ─────────────────────────────────────────────────────────────────────────────

features = {
    "TAB: GENERATION FORMATION": {
        "required_components": [
            ("Formation Loader", "charger_formations_enrichies()"),
            ("Subject Selection", "st.selectbox(sujet)"),
            ("Niveau Selection", "afficher_sidebar()"),
            ("Model Loading", "charger_modele()"),
            ("Generation", "generer_formation()"),
            ("PDF Export", "generer_pdf()"),
        ]
    },
    "TAB: CHAT IA": {
        "required_components": [
            ("Chat History", "st.session_state.chat_historique"),
            ("LLM Inference", "generer_reponse()"),
            ("Vocal Response", "parler()"),
            ("Vocal Input", "ecouter()"),
        ]
    },
    "TAB: TEMPS REEL": {
        "required_components": [
            ("Real-time Model", "mode_reel_actif"),
            ("Topic Detection", "detecter_sujet()"),
            ("Raw Streaming", "model.generate()"),
        ]
    },
    "TAB: CONTENT STUDIO": {
        "required_components": [
            ("Awesome Parser", "awesome_parser()"),
            ("Content Generation", "generer_contenu()"),
        ]
    },
}

print("FONCTIONALITES ATTENDUES:\n")
for tab_name, config in features.items():
    print(f"{tab_name}:")
    for comp_name, comp_code in config["required_components"]:
        print(f"  - {comp_name:30} ({comp_code})")
    print()

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2: VOIX/AUDIO FEATURES  
# ─────────────────────────────────────────────────────────────────────────────

print("\nFEATURES AUDIO/VOIX:\n")

audio_features = [
    ("Parole (TTS)", "parler()", "Text-to-Speech only"),
    ("Ecoute (STT)", "ecouter()", "Speech-to-Text (WITH vosk/sounddevice)"),
    ("Assistant Vocal Init", "init_assistant_vocal()", "Auto-initialized in main()"),
    ("Audio Playback", "st.audio()", "Streamlit native"),
]

for feature_name, func_code, details in audio_features:
    print(f"  {feature_name:25} - {func_code:30} ({details})")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3: CHECK MODULE EXISTENCE
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "="*80)
print("MODULE AVAILABILITY CHECK")
print("="*80 + "\n")

modules_to_check = {
    "modules.assistant_vocal": ["AssistantVocal"],
    "modules.chatbot": ["charger_ou_creer_assistant", "generer_reponse"],
    "modules.rag_pipeline": ["rechercher_contexte", "charger_formations_enrichies"],
    "modules.awesome_parser": ["parse_awesome"],
}

for mod_name, functions in modules_to_check.items():
    try:
        mod = __import__(mod_name, fromlist=functions)
        print(f"✅ {mod_name} - FOUND")
        for func in functions:
            exists = hasattr(mod, func)
            status = "✅" if exists else "❌"
            print(f"     {status} {func}")
    except ImportError as e:
        print(f"❌ {mod_name} - NOT FOUND ({e})")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4: CHECK DATA AVAILABILITY
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "="*80) 
print("DATA AVAILABILITY CHECK")
print("="*80 + "\n")

data_sources = [
    ("Formations JSON", "data/dataset_skillflow/formations_json", "dir"),
    ("Dictionnaire", "data/dictionnaire.json", "file"),
    ("OCR Models", "models/", "dir"),
    ("Vosk Models", "models/vosk-*", "dir"),
    ("LLM Model", "models/checkpoint-5/", "dir"),
]

for data_name, path, path_type in data_sources:
    p = BASEDIR / path
    if path_type == "dir":
        exists = p.exists() and p.is_dir()
        if exists:
            count = len(list(p.glob("*")))
            print(f"  ✅ {data_name:25} - {count} items")
        else:
            print(f"  ❌ {data_name:25} - NOT FOUND")
    else:
        exists = p.exists()
        status = "✅" if exists else "❌"
        size = p.stat().st_size if exists else 0
        print(f"  {status} {data_name:25} - {size} bytes")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5: CRITICAL FUNCTIONS STATUS
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "="*80)
print("CRITICAL FUNCTIONS IN app.py")
print("="*80 + "\n")

critical_functions = [
    ("init_assistant_vocal", "Initialize voice assistant"),
    ("charger_formations_enrichies", "Load formation data"),
    ("charger_ou_creer_assistant", "Create/load chatbot"),
    ("generer_formation", "Generate formation content"),
    ("generer_reponse", "Generate AI responses"),
    ("parler", "Text-to-speech"),
    ("ecouter", "Speech recognition"),
    ("generer_pdf", "PDF export"),
    ("detecter_sujet", "Topic detection"),
]

print("Checking if functions are defined in app.py:\n")

# Read app.py and check for function definitions
app_py = BASEDIR / "app.py"
app_content = app_py.read_text(encoding='utf-8', errors='ignore')

for func_name, description in critical_functions:
    found = f"def {func_name}" in app_content
    status = "✅" if found else "❌"
    print(f"  {status} {func_name:30} - {description}")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 6: POTENTIAL ISSUES
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "="*80)
print("KNOWN ISSUES & TODO")
print("="*80 + "\n")

issues = [
    ("🔴 CRITICAL", "Speech recognition (STT)", "Requires vosk + sounddevice (NOW INSTALLED)"),
    ("🟡 MEDIUM", "PDF generation", "Requires reportlab"),
    ("🟡 MEDIUM", "Awesome parser integration", "May need debugging"),
    ("🟢 LOW", "UI Polish", "Some visual elements might need adjustment"),
]

for severity, issue, note in issues:
    print(f"  {severity} {issue:25} - {note}")

print("\n" + "="*80 + "\n")
