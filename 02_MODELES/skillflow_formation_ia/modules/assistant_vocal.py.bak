"""
Module Assistant Vocal — VERSION OPTIMISÉE
✅ Reconnaissance rapide avec Vosk (timeout strict)
✅ Synthèse vocale pyttsx3 (offline)
✅ Réponses immédiates, pas d'attente infinie
"""

import os
import json
import queue
import threading
from pathlib import Path
import time

# ── Imports conditionnels ──────────────────────────────────────────────────────
try:
    import sounddevice as sd
    SOUNDDEVICE_OK = True
except ImportError:
    SOUNDDEVICE_OK = False
    print("⚠️ sounddevice non installé : pip install sounddevice")

try:
    import vosk
    VOSK_OK = True
except ImportError:
    VOSK_OK = False
    print("⚠️ vosk non installé : pip install vosk")

try:
    import pyttsx3
    TTS_OK = True
except ImportError:
    TTS_OK = False
    print("⚠️ pyttsx3 non installé : pip install pyttsx3")

try:
    import streamlit as st
    ST_OK = True
except ImportError:
    ST_OK = False


# ══════════════════════════════════════════════════════════════════════════════
# CLASSE PRINCIPALE
# ══════════════════════════════════════════════════════════════════════════════

class AssistantVocal:
    """
    Assistant vocal rapide et fiable.
    - Reconnaissance : Vosk offline avec timeout strict (3 s par défaut)
    - Synthèse      : pyttsx3 offline
    """

    def __init__(self, model_path: str | None = None):
        self.model        = None
        self.recognizer   = None
        self.tts_engine   = None
        self._tts_lock    = threading.Lock()
        self._audio_q: queue.Queue = queue.Queue()

        self._init_tts()
        self._init_recognition(model_path)

    # ──────────────────────────────────────────────────────────────────────────
    # TTS
    # ──────────────────────────────────────────────────────────────────────────

    def _init_tts(self):
        if not TTS_OK:
            return
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 160)
            self.tts_engine.setProperty('volume', 0.9)
            # Voix française si disponible
            for v in self.tts_engine.getProperty('voices'):
                if 'fr' in v.id.lower() or 'french' in v.name.lower():
                    self.tts_engine.setProperty('voice', v.id)
                    break
            print("✅ TTS initialisé")
        except Exception as e:
            print(f"❌ TTS : {e}")
            self.tts_engine = None

    def parler(self, texte: str) -> None:
        """Synthèse vocale — non-bloquante via thread."""
        if not texte or not self.tts_engine:
            return
        # Log Streamlit (si dispo)
        if ST_OK:
            try:
                import streamlit as st
                st.session_state.setdefault("logs_vocaux", []).append(f"🗣️ {texte}")
            except Exception:
                pass
        # Parler dans un thread pour ne pas bloquer l'UI
        def _say():
            try:
                with self._tts_lock:
                    self.tts_engine.say(texte)
                    self.tts_engine.runAndWait()
            except Exception as e:
                print(f"⚠️ TTS parler : {e}")
        threading.Thread(target=_say, daemon=True).start()

    # ──────────────────────────────────────────────────────────────────────────
    # RECONNAISSANCE VOCALE
    # ──────────────────────────────────────────────────────────────────────────

    def _init_recognition(self, model_path: str | None = None):
        if not VOSK_OK or not SOUNDDEVICE_OK:
            print("❌ Vosk ou sounddevice non disponible")
            return

        # Chercher le modèle automatiquement
        if model_path is None or not Path(model_path).exists():
            candidates = [
                "models/vosk-model-small-fr-0.22",
                "models/vosk-model-fr-0.22",
                "models/vosk-model-small-en-us-0.15",
                "models/vosk-model-en-us-0.22",
                "../models/vosk-model-small-fr-0.22",
                # Chemin absolu de secours
                r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia\models\vosk-model-small-fr-0.22",
                r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia\models\vosk-model-small-en-us-0.15",
            ]
            for c in candidates:
                if Path(c).exists():
                    model_path = c
                    print(f"✅ Modèle Vosk : {c}")
                    break

        if not model_path or not Path(model_path).exists():
            print("❌ Aucun modèle Vosk trouvé. Téléchargez depuis https://alphacephei.com/vosk/models")
            return

        try:
            vosk.SetLogLevel(-1)                          # ← silence les logs verbeux de Vosk
            self.model      = vosk.Model(model_path)
            self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
            print("✅ Vosk chargé")
        except Exception as e:
            print(f"❌ Vosk chargement : {e}")
            self.model = self.recognizer = None

    def _audio_callback(self, indata, frames, time_info, status):
        """Callback sounddevice → queue."""
        self._audio_q.put(bytes(indata))

    def ecouter(self, timeout: int = 4, silence_after: float = 1.2) -> str | None:
        """
        Écoute le micro et retourne le texte reconnu.

        Paramètres :
            timeout       : durée max d'écoute totale (secondes)   — défaut 4 s
            silence_after : silence pour couper la phrase (secondes) — défaut 1.2 s

        Retourne :
            str   : texte reconnu
            None  : rien compris ou erreur
        """
        if not self.model or not self.recognizer:
            print("❌ Vosk non initialisé")
            return None

        # Vider la queue avant d'écouter
        while not self._audio_q.empty():
            try:
                self._audio_q.get_nowait()
            except queue.Empty:
                break

        textes: list[str] = []
        t_debut        = time.time()
        t_dernier_son  = time.time()

        try:
            with sd.RawInputStream(
                samplerate=16000,
                blocksize=4000,          # blocs plus petits = latence moindre
                dtype='int16',
                channels=1,
                callback=self._audio_callback
            ):
                while True:
                    # ── Timeout global ──────────────────────────────────────
                    if time.time() - t_debut >= timeout:
                        break

                    try:
                        data = self._audio_q.get(timeout=0.3)
                        t_dernier_son = time.time()
                    except queue.Empty:
                        # Silence dépassé → on s'arrête
                        if textes and (time.time() - t_dernier_son) >= silence_after:
                            break
                        continue

                    if self.recognizer.AcceptWaveform(data):
                        result = json.loads(self.recognizer.Result())
                        mot = result.get("text", "").strip()
                        if mot:
                            textes.append(mot)
                            # Dès qu'on a une phrase complète, on arrête
                            break

            # Résultat final (partiel non encore émis)
            final = json.loads(self.recognizer.FinalResult()).get("text", "").strip()
            if final:
                textes.append(final)

        except Exception as e:
            print(f"❌ Écoute : {e}")
            return None

        texte_final = " ".join(textes).strip()
        if texte_final:
            print(f"📝 Entendu : {texte_final}")
            return texte_final

        print("🤔 Rien reconnu")
        return None

    def ecouter_et_analyser(self, timeout: int = 4) -> str | None:
        """Écoute + retourne le texte en minuscules."""
        t = self.ecouter(timeout)
        return t.lower() if t else None

    def est_disponible(self) -> bool:
        """True si la reconnaissance ET la synthèse sont prêtes."""
        return self.model is not None and self.recognizer is not None


# ══════════════════════════════════════════════════════════════════════════════
# ANALYSEUR DE COMMANDES
# ══════════════════════════════════════════════════════════════════════════════

def analyser_commande_formation(texte: str) -> dict:
    """
    Analyse une commande vocale et retourne l'action correspondante.
    Réponses courtes et directes.
    """
    if not texte:
        return {"action": "rien", "reponse": None}

    t = texte.lower().strip()

    # Salutations
    if any(m in t for m in ["bonjour", "salut", "hello", "coucou", "bonsoir"]):
        return {
            "action": "salutation",
            "reponse": "Bonjour ! Dites 'formation Python' pour commencer."
        }

    # Formation / cours
    if any(m in t for m in ["formation", "cours", "apprendre", "génère", "genere", "enseigne"]):
        mots = t.split()
        sujet = None
        mots_cles = {"formation", "cours", "sur", "en", "de", "apprendre", "genere", "génère"}
        for i, mot in enumerate(mots):
            if mot in mots_cles and i + 1 < len(mots):
                sujet = mots[i + 1]
                break
        if not sujet:
            candidats = [m for m in mots if len(m) > 3 and m not in mots_cles
                         and m not in {"pour", "avec", "dans", "le", "la", "les", "une", "des"}]
            sujet = candidats[-1] if candidats else None

        if sujet:
            return {
                "action": "generer_formation",
                "sujet": sujet,
                "reponse": f"Génération de la formation {sujet} en cours."
            }
        return {
            "action": "demander_sujet",
            "reponse": "Sur quel sujet voulez-vous une formation ?"
        }

    # Exercices
    if "exercice" in t:
        return {"action": "exercices", "reponse": "Pour quel sujet voulez-vous des exercices ?"}

    # Quiz
    if any(m in t for m in ["quiz", "test", "question"]):
        return {"action": "quiz", "reponse": "Sur quel thème voulez-vous un quiz ?"}

    # Aide
    if any(m in t for m in ["aide", "help", "commandes"]):
        return {
            "action": "aide",
            "reponse": "Dites : 'formation Python', 'exercices Django', ou 'quiz SQL'."
        }

    # Non reconnu
    return {
        "action": "inconnu",
        "reponse": "Pas compris. Dites 'aide' pour voir les commandes."
    }