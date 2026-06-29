import os
import json
import queue
import time
import threading
import tempfile
from pathlib import Path
import re
import sys
import streamlit as st

# Supprimer les logs de sounddevice/vosk pour plus de clarté
os.environ['KMP_DUPLICATE_LIB_OK']='True'

class AssistantVocal:
    def __init__(self, model_path=None):
        self.vosk_model  = None
        self.recognizer  = None
        self.tts_engine  = None
        self.model_path  = model_path # Sera initialisé par _ensure_model_loaded
        self._audio_q    = queue.Queue()
        self.is_listening = False
        self._init_tts()

    def _init_tts(self):
        """Initialise le moteur de synthèse vocale (lazy)"""
        try:
            import pyttsx3
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 150)
            self.tts_engine.setProperty('volume', 1.0)
            for v in self.tts_engine.getProperty('voices'):
                if 'fr' in v.id.lower() or 'french' in v.name.lower():
                    self.tts_engine.setProperty('voice', v.id)
                    break
        except Exception:
            self.tts_engine = None

    def _ensure_model_loaded(self):
        """Lazy loader pour Vosk avec gestion du téléchargement automatique (depuis v2)"""
        if self.vosk_model:
            return True
            
        import zipfile
        import shutil
        
        candidates = [
            "models/vosk-model-small-fr-0.22", "models/vosk-model-fr-0.22",
        ]
        
        # Chercher un modèle existant
        if not self.model_path or not Path(self.model_path).exists():
            self.model_path = next((c for c in candidates if Path(c).exists()), None)
        
        # Télécharger le modèle français si nécessaire
        if not self.model_path:
            try:
                import requests
                fr_model_path = Path("models/vosk-model-small-fr-0.22")
                
                if not fr_model_path.exists():
                    print("[Vosk] 📥 Téléchargement du modèle français...")
                    # URLs des modèles français
                    urls_fr = [
                        "https://alphacephei.com/vosk/models/vosk-model-small-fr-0.22.zip",
                        "https://alphacephei.com/vosk/models/vosk-model-fr-0.22.zip",
                    ]
                    
                    for url in urls_fr:
                        try:
                            response = requests.get(url, timeout=30, stream=True)
                            if response.status_code == 200:
                                zip_path = Path("temp_model.zip")
                                with open(zip_path, 'wb') as f:
                                    for chunk in response.iter_content(chunk_size=8192):
                                        if chunk: f.write(chunk)
                                
                                Path("models").mkdir(exist_ok=True)
                                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                                    zip_ref.extractall("models")
                                zip_path.unlink()
                                
                                for extracted in Path("models").glob("vosk-model-*-fr-*"):
                                    if extracted.is_dir():
                                        self.model_path = str(extracted)
                                        break
                                if self.model_path: break
                        except: continue
                else:
                    self.model_path = str(fr_model_path)
            except Exception as e:
                print(f"[Vosk] Erreur téléchargement: {e}")
                return False
        
        # Charger le modèle
        if self.model_path and Path(self.model_path).exists():
            try:
                import vosk
                vosk.SetLogLevel(-1)
                self.vosk_model = vosk.Model(self.model_path)
                self.recognizer = vosk.KaldiRecognizer(self.vosk_model, 16000)
                print(f"[Vosk] [OK] Modèle chargé: {Path(self.model_path).name}")
                return True
            except Exception as e:
                print(f"[Vosk] Erreur chargement: {e}")
        return False

    def _cb(self, indata, frames, t, status):
        self._audio_q.put(bytes(indata))

    def ecouter(self, timeout=6):
        """Écoute avec amélioration de la détection vocale française (depuis v2)"""
        if not self._ensure_model_loaded():
            return None

        while not self._audio_q.empty():
            try: self._audio_q.get_nowait()
            except: break
        
        textes, t0, t_last = [], time.time(), time.time()
        try:
            import sounddevice as sd
            print(f"[Vocal] Écoute active ({timeout}s)...")
            with sd.RawInputStream(samplerate=16000, blocksize=4000,
                                   dtype='int16', channels=1, callback=self._cb):
                while time.time() - t0 < timeout:
                    try:
                        data = self._audio_q.get(timeout=0.3)
                        t_last = time.time()
                    except:
                        if textes and (time.time() - t_last) >= 1.5: break
                        continue
                    
                    if self.recognizer.AcceptWaveform(data):
                        result = json.loads(self.recognizer.Result()).get("text", "").strip()
                        if result and len(result) > 1:
                            result = self._normaliser_texte(result)
                            if result:
                                textes.append(result)
                                break
                
                final = json.loads(self.recognizer.FinalResult()).get("text", "").strip()
                if final and len(final) > 1:
                    final = self._normaliser_texte(final)
                    if final and final not in textes: textes.append(final)
        
        except Exception as e:
            print(f"[Vocal] Erreur: {e}")
        
        return " ".join(textes).strip() if textes else None

    def _normaliser_texte(self, texte):
        """Normalise le texte reconnu (depuis v2)"""
        if not texte: return None
        t = texte.lower().strip()
        t = re.sub(r'\s+', ' ', t)
        t = re.sub(r'[0-9]{2,}', '', t)
        t = re.sub(r'[^\w\sàâäèéêëîïôûùüœç\-]', '', t, flags=re.UNICODE)
        
        corrections = {
            r'\bde1\b': 'de', r'\bde 1\b': '', r'\bde\s+de\b': 'de',
            r'\bcours\b': 'cours', r'\bformation\b': 'formation',
            r'\bpython\b': 'python', r'\bdjango\b': 'django',
            r'\bfinanc\b': 'finance', r'\bfinance\b': 'finance',
        }
        for pattern, replacement in corrections.items():
            t = re.sub(pattern, replacement, t, flags=re.IGNORECASE)
        return t.strip() if len(t) > 1 else None

    def parler(self, texte):
        """Synthèse vocale experte avec nettoyage Markdown (depuis v2)"""
        if not texte or not texte.strip(): return
        
        propre = re.sub(r'https?://\S+', '', texte)
        propre = re.sub(r'```[\s\S]*?```', ' code. ', propre)
        propre = re.sub(r'`[^`]+`', '', propre)
        propre = re.sub(r'\*\*([^*]+)\*\*', r'\1', propre)
        propre = re.sub(r'\*([^*]+)\*', r'\1', propre)
        propre = re.sub(r'#+ ', '', propre)
        propre = re.sub(r'[─═•·▶◀→←✅❌⚠️🔗📂🎯🔊🎤📚💡🧠👤🤖📚🌤️📰💡⏰🎨🔢💹🇬🇧🔗#*_]', '', propre)
        propre = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', propre)
        propre = re.sub(r'\s+', ' ', propre).strip()[:2000]
        
        if not propre: return
        
        # Essayer pyttsx3
        try:
            import pyttsx3
            import pythoncom
            pythoncom.CoInitialize()
            engine = pyttsx3.init()
            engine.setProperty('rate', 145)
            for v in engine.getProperty('voices'):
                if 'fr' in v.id.lower() or 'french' in v.name.lower():
                    engine.setProperty('voice', v.id)
                    break
            engine.say(propre)
            engine.runAndWait()
            pythoncom.CoUninitialize()
            return
        except: pass
        
        # Fallback gTTS
        try:
            from gtts import gTTS
            import pygame
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            tts = gTTS(text=propre, lang='fr', slow=False)
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp:
                chemin = tmp.name
            tts.save(chemin)
            pygame.mixer.music.load(chemin)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy(): time.sleep(0.1)
            pygame.mixer.music.unload()
            os.unlink(chemin)
        except: pass

# Singletons / Wrappers
_AV_INSTANCE = None

def get_av():
    global _AV_INSTANCE
    if _AV_INSTANCE is None:
        _AV_INSTANCE = AssistantVocal()
    return _AV_INSTANCE

def parler(texte):
    def _run():
        av = get_av()
        av.parler(texte)
    threading.Thread(target=_run, daemon=True).start()

def ecouter(timeout=6):
    av = get_av()
    return av.ecouter(timeout)
