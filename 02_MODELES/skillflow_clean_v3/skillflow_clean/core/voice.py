"""
core/voice.py
══════════════════════════════════════════════════════════════
Assistant vocal — STT + TTS
  STT : Vosk offline (FR) → Google Speech Recognition (fallback)
  TTS : pyttsx3 offline    → gTTS+pygame (fallback online)

Conçu pour être non-bloquant dans Streamlit (threads séparés).
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations

import json
import logging
import os
import queue
import re
import tempfile
import threading
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Modèles Vosk à chercher (par ordre de préférence)
_BASE_DIR = Path(__file__).parent.parent
_VOSK_PATHS = [
    _BASE_DIR / "models/vosk-model-small-fr-0.22",
    _BASE_DIR / "models/vosk-model-fr-0.22",
    _BASE_DIR / "models/vosk-model-small-en-us-0.15",
]

# Corrections phonétiques françaises (Vosk confond parfois certains sons)
_CORRECTIONS: dict[str, str] = {
    r"\bde\s+de\b":    "de",
    r"\bde\s*[123]\b": "",
    r"\bfinanc\b":     "finance",
    r"\bfinances\b":   "finance",
    r"\bfinanciер\b":  "finance",
}


# ──────────────────────────────────────────────────────────────────────────
# Utilitaires texte
# ──────────────────────────────────────────────────────────────────────────
def _clean_for_tts(text: str) -> str:
    """Supprime Markdown, emojis et URLs pour la synthèse vocale."""
    t = text
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"```[\s\S]*?```", " code. ", t)
    t = re.sub(r"`[^`]+`", "", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
    t = re.sub(r"\*([^*]+)\*", r"\1", t)
    t = re.sub(r"#+\s*", "", t)
    t = re.sub(r"!\[.*?\]\(.*?\)", "", t)
    t = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", t)
    # Supprimer emojis
    t = re.sub(
        r"[📚📖🏋️❓🗓️💬⚡🧠🎓🎯📝🔊🎤💡🔗📂✅❌⚠️🔄🃏📊➕🎭🔑⏳👁️📥🚀⬡─═•·▶◀→←]",
        "", t,
    )
    return re.sub(r"\s+", " ", t).strip()[:1800]


def _normalize_stt(text: str) -> Optional[str]:
    """Normalise le texte reconnu (corrections phonétiques, nettoyage)."""
    if not text:
        return None
    t = text.lower().strip()
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\d{3,}", "", t)  # chiffres longs → bruit
    t = re.sub(r"[^\w\sàâäèéêëîïôûùüœç\-]", "", t, flags=re.UNICODE)
    for pattern, repl in _CORRECTIONS.items():
        t = re.sub(pattern, repl, t, flags=re.IGNORECASE)
    t = t.strip()
    return t if len(t) > 1 else None


# ──────────────────────────────────────────────────────────────────────────
# TTS
# ──────────────────────────────────────────────────────────────────────────
def _tts_pyttsx3(text: str) -> bool:
    """Synthèse vocale offline avec pyttsx3."""
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.setProperty("rate", 145)
        engine.setProperty("volume", 1.0)
        for voice in engine.getProperty("voices"):
            if "fr" in voice.id.lower() or "french" in voice.name.lower():
                engine.setProperty("voice", voice.id)
                break
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        return True
    except Exception as exc:
        logger.debug(f"[TTS] pyttsx3 échoué : {exc}")
        return False


def _tts_gtts(text: str) -> bool:
    """Synthèse vocale online avec gTTS + pygame."""
    try:
        from gtts import gTTS
        import pygame

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        tts = gTTS(text=text, lang="fr", slow=False)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
            path = f.name
        tts.save(path)
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
        try:
            pygame.mixer.music.unload()
            os.unlink(path)
        except Exception:
            pass
        return True
    except Exception as exc:
        logger.debug(f"[TTS] gTTS échoué : {exc}")
        return False


def speak(text: str) -> None:
    """Lance la synthèse vocale dans un thread daemon (non-bloquant)."""
    if not text or not text.strip():
        return
    clean = _clean_for_tts(text)
    if not clean:
        return

    def _run() -> None:
        if not _tts_pyttsx3(clean):
            _tts_gtts(clean)

    threading.Thread(target=_run, daemon=True).start()


# ──────────────────────────────────────────────────────────────────────────
# STT — Vosk (offline)
# ──────────────────────────────────────────────────────────────────────────
class _VoskSTT:
    def __init__(self) -> None:
        self._model      = None
        self._recognizer = None
        self._audio_q: queue.Queue[bytes] = queue.Queue()
        self._load()

    def _load(self) -> None:
        path = next((p for p in _VOSK_PATHS if Path(p).exists()), None)
        if not path:
            logger.info("[STT] Aucun modèle Vosk trouvé — STT offline désactivé.")
            return
        try:
            import vosk
            vosk.SetLogLevel(-1)
            self._model      = vosk.Model(str(path))
            self._recognizer = vosk.KaldiRecognizer(self._model, 16000)
            logger.info(f"[STT] Vosk chargé : {path}")
        except Exception as exc:
            logger.warning(f"[STT] Vosk chargement échoué : {exc}")

    @property
    def available(self) -> bool:
        return self._model is not None

    def _audio_cb(self, indata, frames, t, status) -> None:
        self._audio_q.put(bytes(indata))

    def listen(self, timeout: int = 6) -> Optional[str]:
        if not self.available:
            return None
        # Vider la queue audio résiduelle
        while not self._audio_q.empty():
            try:
                self._audio_q.get_nowait()
            except queue.Empty:
                break

        texts: list[str] = []
        t0 = t_last = time.time()
        try:
            import sounddevice as sd
            with sd.RawInputStream(
                samplerate=16000, blocksize=4000,
                dtype="int16", channels=1,
                callback=self._audio_cb,
            ):
                while time.time() - t0 < timeout:
                    try:
                        data  = self._audio_q.get(timeout=0.3)
                        t_last = time.time()
                    except queue.Empty:
                        if texts and (time.time() - t_last) >= 1.5:
                            break
                        continue

                    if self._recognizer.AcceptWaveform(data):
                        word = json.loads(self._recognizer.Result()).get("text", "").strip()
                        if word and len(word) > 1:
                            normed = _normalize_stt(word)
                            if normed:
                                texts.append(normed)
                                break  # phrase complète détectée

                final = json.loads(self._recognizer.FinalResult()).get("text", "").strip()
                if final:
                    normed = _normalize_stt(final)
                    if normed and normed not in texts:
                        texts.append(normed)
        except Exception as exc:
            logger.debug(f"[STT] Vosk écoute : {exc}")

        return " ".join(texts).strip() or None


# ──────────────────────────────────────────────────────────────────────────
# STT — Google (online fallback)
# ──────────────────────────────────────────────────────────────────────────
class _GoogleSTT:
    def listen(self, timeout: int = 6) -> Optional[str]:
        try:
            import speech_recognition as sr
            r = sr.Recognizer()
            r.energy_threshold         = 4000
            r.dynamic_energy_threshold = True
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=0.5)
                audio = r.listen(source, timeout=timeout, phrase_time_limit=10)
            text = r.recognize_google(audio, language="fr-FR").lower().strip()
            return _normalize_stt(text)
        except Exception:
            return None


# ──────────────────────────────────────────────────────────────────────────
# Façade publique
# ──────────────────────────────────────────────────────────────────────────
class VoiceAssistant:
    """
    Assistant vocal complet.

    Usage dans Streamlit :
        @st.cache_resource
        def get_voice():
            return VoiceAssistant()

        va = get_voice()
        text = va.listen()      # écoute
        va.speak("Bonjour !")   # parle
    """

    def __init__(self) -> None:
        self.available = True
        self._is_cloud = bool(os.environ.get("SPACE_ID") or os.environ.get("HF_SPACE"))
        
        # STT : Vosk + Google — dégradation gracieuse en Cloud (pas de micro serveur)
        try:
            self._vosk = _VoskSTT()
        except Exception:
            self._vosk = None
        try:
            self._google = _GoogleSTT()
        except Exception:
            self._google = None

        if self._is_cloud:
            logger.info("[VOICE] Environnement Cloud — TTS gTTS actif, STT micro désactivé.")
        else:
            logger.info("[VOICE] Environnement local — STT + TTS actifs.")

    @property
    def stt_ok(self) -> bool:
        """True si Vosk est disponible (STT offline)."""
        return not self._is_cloud and self._vosk is not None and self._vosk.available

    @property
    def tts_ok(self) -> bool:
        """True si la synthèse vocale (gTTS) est disponible."""
        try:
            from gtts import gTTS  # noqa: F401
            return True
        except ImportError:
            return False

    def listen(self, timeout: int = 6) -> Optional[str]:
        """
        Écoute le microphone et retourne le texte reconnu.
        Essaie Vosk d'abord, puis Google.
        """
        if self._is_cloud:
            return None
        
        if self._vosk and self._vosk.available:
            result = self._vosk.listen(timeout)
            if result:
                return result
        if self._google:
            return self._google.listen(timeout)
        return None

    def speak(self, text: str) -> None:
        """Synthèse vocale non-bloquante (haut-parleurs locaux)."""
        if self._is_cloud:
            return
        speak(text)

    def generate_audio_file(self, text: str) -> Optional[str]:
        """Génère un fichier audio temporaire et retourne son chemin."""
        if not text: return None
        clean = _clean_for_tts(text)
        try:
            from gtts import gTTS
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
                path = f.name
            tts = gTTS(text=clean, lang="fr")
            tts.save(path)
            return path
        except Exception:
            return None

    def transcribe_audio(self, audio_bytes: bytes) -> Optional[str]:
        """
        Transcrit des données audio brutes (WAV) reçues par exemple d'un widget Streamlit.
        """
        if not audio_bytes:
            return None
        try:
            import speech_recognition as sr
            import tempfile
            
            # Sauvegarder dans un fichier temporaire pour sr.AudioFile
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
                f.write(audio_bytes)
                temp_path = f.name
                
            try:
                r = sr.Recognizer()
                with sr.AudioFile(temp_path) as source:
                    audio = r.record(source)
                text = r.recognize_google(audio, language="fr-FR").lower().strip()
                return _normalize_stt(text)
            except sr.UnknownValueError:
                logger.info("[VOICE] Aucun mot détecté (silence/bruit).")
                return None
            except sr.RequestError as e:
                logger.warning(f"[VOICE] Erreur de service Google STT : {e}")
                return None
            finally:
                try:
                    os.unlink(temp_path)
                except Exception:
                    pass
        except Exception as exc:
            logger.error(f"[VOICE] Erreur lors de la transcription audio : {exc}")
            return None
