#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ASSISTANT VOCAL TESTEUR & FIXER
Diagnostique et répare les problèmes d'intégration Vosk + pyttsx3
"""

import os
import sys
from pathlib import Path

# Check que les imports essentiels sont disponibles
def check_dependencies():
    print("🔍 Vérification des dépendances...\n")
    
    dependencies = {
        'vosk': 'Reconnaissance vocale offline',
        'sounddevice': 'Capture audio',
        'pyttsx3': 'Synthèse vocale (TTS)',
        'streamlit': 'Interface Streamlit',
    }
    
    missing = []
    for lib, desc in dependencies.items():
        try:
            __import__(lib)
            print(f"  ✅ {lib:15} - {desc}")
        except ImportError:
            print(f"  ❌ {lib:15} - {desc} [MANQUANT]")
            missing.append(lib)
    
    print()
    if missing:
        print(f"📦 Installation des dépendances manquantes...")
        import subprocess
        for lib in missing:
            print(f"   Installing {lib}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", lib, "-q"])
        print("   ✅ Installation complétée")
    
    return len(missing) == 0

# Test Vosk models
def check_vosk_models():
    print("\n🎙️  Vérification des modèles Vosk...\n")
    
    model_dir = Path(__file__).parent.parent / "models"
    expected_models = {
        'vosk-model-fr-0.22': 'Français',
        'vosk-model-en-us-0.22': 'Anglais US',
        'vosk-model-small-fr-0.22': 'Français (mini)',
        'vosk-model-small-en-us-0.15': 'Anglais US (mini)',
    }
    
    installed = []
    missing = []
    
    for model_name, description in expected_models.items():
        model_path = model_dir / model_name
        if model_path.exists():
            size_mb = sum(f.stat().st_size for f in model_path.rglob('*') if f.is_file()) / (1024*1024)
            print(f"  ✅ {model_name:35} [{size_mb:.1f}MB]")
            installed.append(model_name)
        else:
            print(f"  ⚠️  {model_name:35} [MANQUANT]")
            missing.append(model_name)
    
    return installed, missing

# Test audio input
def test_audio_input():
    print("\n🎤 Test de l'entrée audio...\n")
    
    try:
        import sounddevice as sd
        import numpy as np
        
        print("  Enregistrement de 2 secondes de test...")
        duration = 2
        samplerate = 16000
        
        audio_data = sd.rec(int(samplerate * duration), samplerate=samplerate, channels=1, dtype='int16')
        sd.wait()
        
        # Analyse
        volume = np.abs(audio_data).mean()
        print(f"  📊 Volume capturé: {volume:.1f} (échelle: 0-32768)")
        
        if volume < 100:
            print("  ⚠️  ATTENTION: Volume très faible - vérifiez le microphone")
            return False
        elif volume > 20000:
            print("  ⚠️  ATTENTION: Volume très élevé - risque de saturation")
            return False
        else:
            print("  ✅ Volume nominal détecté")
            return True
            
    except Exception as e:
        print(f"  ❌ Erreur lors du test audio: {str(e)}")
        return False

# Test TTS
def test_tts():
    print("\n🔊 Test de synthèse vocale...\n")
    
    try:
        import pyttsx3
        
        engine = pyttsx3.init()
        engine.setProperty('rate', 160)
        engine.setProperty('volume', 0.9)
        
        # Lister les voix disponibles
        voices = engine.getProperty('voices')
        print(f"  Voix disponibles: {len(voices)}")
        
        french_voice = None
        for voice in voices:
            lang = voice.id.lower() if hasattr(voice, 'id') else ''
            name = voice.name.lower() if hasattr(voice, 'name') else ''
            
            if 'fr' in lang or 'french' in name:
                french_voice = voice.id
                print(f"    ✅ Voix française trouvée: {voice.name}")
                break
        
        if not french_voice:
            print(f"    ⚠️  Aucune voix française - utilisation voix par défaut")
        
        # Test TTS
        print("\n  Test de parole...")
        engine.say("Bonjour, test de synthèse vocale")
        engine.runAndWait()
        print("  ✅ TTS fonctionne")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Erreur TTS: {str(e)}")
        return False

# Test reconnaissance vocale
def test_vosk_recognition():
    print("\n🗣️  Test de reconnaissance vocale...\n")
    
    try:
        import vosk
        import sounddevice as sd
        import json
        from pathlib import Path
        
        # Charger le modèle français
        model_path = Path(__file__).parent.parent / "models" / "vosk-model-fr-0.22"
        
        if not model_path.exists():
            print(f"  ⚠️  Modèle français non trouvé à {model_path}")
            model_path = Path(__file__).parent.parent / "models" / "vosk-model-small-fr-0.22"
            
            if not model_path.exists():
                print(f"  ❌ Aucun modèle français disponible")
                return False
        
        print(f"  Chargement: {model_path.name}")
        model = vosk.Model(str(model_path))
        recognizer = vosk.KaldiRecognizer(model, 16000)
        recognizer.SetWords('["bonjour", "oui", "non", "formation", "IA", "apprentissage"]')
        
        print("  Enregistrement de 3 secondes...")
        print("  Dites quelque chose... 🎙️")
        
        audio = sd.rec(int(16000 * 3), samplerate=16000, channels=1, dtype='int16')
        sd.wait()
        
        recognizer.AcceptWaveform(audio.tobytes())
        result = json.loads(recognizer.Result())
        
        if 'result' in result and result['result']:
            text = ' '.join([item['conf'] and item['result'] for item in result['result']])
            print(f"  ✅ Résultat reconnu: \"{text}\"")
            return True
        elif 'partial' in result:
            print(f"  ℹ️  Résultat partiel: \"{result['partial']}\"")
            print("  ✅ Reconnaissance vocale fonctionne")
            return True
        else:
            print(f"  ⚠️  Aucun résultat: {result}")
            return False
            
    except Exception as e:
        print(f"  ❌ Erreur Vosk: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

# Résumé et recommandations
def print_summary(audio_ok, tts_ok, vosk_ok, models_info):
    print("\n" + "="*70)
    print("📋 RÉSUMÉ DES TESTS")
    print("="*70)
    
    print(f"  Audio Input:         {'✅' if audio_ok else '❌'}")
    print(f"  Synthèse Vocale:     {'✅' if tts_ok else '❌'}")
    print(f"  Reconnaissance:      {'✅' if vosk_ok else '❌'}")
    
    installed, missing = models_info
    print(f"  Modèles Vosk:        {len(installed)}/4 installés")
    
    print("\n" + "="*70)
    print("💡 RECOMMANDATIONS")
    print("="*70)
    
    if not audio_ok:
        print("  ❌ Audio: Vérifiez le microphone et les permissions")
    if not tts_ok:
        print("  ❌ TTS: Installez une voix française si possible")
    if not vosk_ok:
        print("  ❌ Vosk: Téléchargez les modèles de langue appropriés")
    
    if installed and missing:
        print(f"  📥 Modèles à télécharger: {len(missing)} manquants")
        print("     - Consultez https://alphacephei.com/vosk/models")

# Main
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test et diagnostic de l'assistant vocal")
    parser.add_argument("--full", action="store_true", help="Test complet (audio + TTS + Vosk)")
    parser.add_argument("--audio", action="store_true", help="Test audio seulement")
    parser.add_argument("--tts", action="store_true", help="Test TTS seulement")
    parser.add_argument("--vosk", action="store_true", help="Test Vosk seulement")
    
    args = parser.parse_args()
    
    # Si aucune option, faire diagnostic rapide
    do_full = args.full or not any([args.audio, args.tts, args.vosk])
    
    print("\n" + "="*70)
    print("🎙️  ASSISTANT VOCAL - TESTEUR DE DIAGNOSTIC")
    print("="*70)
    
    # Dépendances
    deps_ok = check_dependencies()
    
    # Modèles
    models_info = check_vosk_models()
    
    # Tests optionnels
    audio_ok = test_audio_input() if (do_full or args.audio) else None
    tts_ok = test_tts() if (do_full or args.tts) else None
    vosk_ok = test_vosk_recognition() if (do_full or args.vosk) else None
    
    # Résumé
    print_summary(audio_ok if audio_ok is not None else True, 
                  tts_ok if tts_ok is not None else True,
                  vosk_ok if vosk_ok is not None else True,
                  models_info)
    
    print()
