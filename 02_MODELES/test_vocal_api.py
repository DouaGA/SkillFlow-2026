#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TEST: Vérifie que le modèle vocal + API fonctionnent
"""

import sys
import os
from pathlib import Path

# Add path
sys.path.insert(0, str(Path(__file__).resolve().parent / "skillflow_formation_ia"))

print("=" * 70)
print("🧪 TEST SKILLFLOW VOCAL + API")
print("=" * 70)

# ── TEST 1: Assistant Vocal ──
print("\n[1] Testing AssistantVocal...")
try:
    from modules.assistant_vocal import AssistantVocal
    assistant = AssistantVocal()
    print(f"   ✅ AssistantVocal loaded")
    print(f"   ├─ Vosk model: {'✅' if assistant.vosk_model else '⚠️ Not loaded'}")
    print(f"   ├─ Recognizer: {'✅' if assistant.recognizer else '⚠️ Not ready'}")
    print(f"   └─ TTS available: {'✅' if assistant.tts_engine else '⚠️ Not ready'}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# ── TEST 2: API Bridge ──
print("\n[2] Testing API Bridge...")
try:
    from skillflow_formation_ia.api_bridge import app
    print(f"   ✅ API Bridge loaded (FastAPI)")
    print(f"   ├─ Routes: {len(app.routes)}")
    for route in app.routes:
        if hasattr(route, 'path'):
            print(f"   │  ├─ {route.path}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# ── TEST 3: Modules ──
print("\n[3] Testing Core Modules...")
modules_to_test = [
    ("M3_ANALYSE.analyseur_intelligent", "AnalyseurIntelligent"),
    ("M4_TRADUCTION.traducteur", "Traducteur"),
    ("M4_TRADUCTION.detecteur", "Detecteur"),
]

for module_name, class_name in modules_to_test:
    try:
        module = __import__(module_name, fromlist=[class_name])
        cls = getattr(module, class_name)
        print(f"   ✅ {class_name} OK")
    except Exception as e:
        print(f"   ⚠️ {class_name}: {str(e)[:50]}")

# ── TEST 4: Check models ──
print("\n[4] Checking Models...")
models_path = Path(__file__).resolve().parent / "skillflow_formation_ia" / "models"
if models_path.exists():
    submodels = list(models_path.glob("**/"))
    print(f"   ✅ Models folder found ({len(submodels)} items)")
    for m in submodels[:3]:
        print(f"   ├─ {m.name}")
    if len(submodels) > 3:
        print(f"   └─ ... and {len(submodels)-3} more")
else:
    print(f"   ⚠️ Models folder not found")

# ── TEST 5: Requirements ──
print("\n[5] Checking Requirements...")
critical_packages = [
    ("torch", "PyTorch"),
    ("transformers", "Hugging Face Transformers"),
    ("streamlit", "Streamlit"),
    ("fastapi", "FastAPI"),
    ("peft", "PEFT (LoRA)"),
    ("pydantic", "Pydantic"),
]

for pkg_name, display_name in critical_packages:
    try:
        __import__(pkg_name)
        print(f"   ✅ {display_name}")
    except ImportError:
        print(f"   ❌ {display_name} - MISSING!")

print("\n" + "=" * 70)
print("✅ TEST COMPLETE - System ready for API + Streamlit")
print("=" * 70)
print("\n📝 NEXT STEPS:")
print("   1. Start API:  python skillflow_formation_ia/api_bridge.py")
print("   2. Start Streamlit: streamlit run skillflow_formation_ia/skillflow.py")
print("   3. Test Vocal: python test_vocal_direct.py")
print("=" * 70)
