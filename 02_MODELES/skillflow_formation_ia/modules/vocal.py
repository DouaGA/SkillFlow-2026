"""
modules/vocal.py  —  ASSISTANT VOCAL UNIVERSEL
══════════════════════════════════════════════════════════════════════════════
Fonctionnalités :
  ✅ Reconnaissance vocale offline (Vosk) — tous sujets
  ✅ Réponse AUDIO : le modèle lit sa réponse à voix haute (pyttsx3 + gTTS)
  ✅ Couverture universelle : tech, sciences, langues, culture, maths...
  ✅ Enrichissement via awesome-lists clonées localement
  ✅ Réponse courte si demandé ("en bref"), longue sinon (20-30 lignes)
  ✅ Thread non-bloquant pour le TTS → l'UI Streamlit ne freeze pas
══════════════════════════════════════════════════════════════════════════════
"""

from __future__ import annotations
import re
import os
import json
import queue
import threading
import tempfile
import time
from pathlib import Path

# ── Imports conditionnels ──────────────────────────────────────────────────

try:
    import sounddevice as sd
    SOUNDDEVICE_OK = True
except ImportError:
    SOUNDDEVICE_OK = False

try:
    import vosk
    VOSK_OK = True
except ImportError:
    VOSK_OK = False

try:
    import pyttsx3
    TTS_OK = True
except ImportError:
    TTS_OK = False

try:
    from gtts import gTTS
    import pygame
    pygame.mixer.init()
    GTTS_OK = True
except Exception:
    GTTS_OK = False

try:
    import streamlit as st
    ST_OK = True
except ImportError:
    ST_OK = False

# ── awesome_parser (optionnel) ─────────────────────────────────────────────
try:
    import awesome_parser as _awesome
    AWESOME_OK = _awesome.awesome_disponible()
except Exception:
    AWESOME_OK = False
    class _awesome:                                         # type: ignore
        @staticmethod
        def get_resources_for(s): return {}
        @staticmethod
        def demande_reponse_courte(q): return False
        @staticmethod
        def construire_reponse(q, r, sujet=""): return r
        @staticmethod
        def awesome_disponible(): return False


# ══════════════════════════════════════════════════════════════════════════════
# MAPPING UNIVERSEL  sujet → repo awesome
# Couvre : tech, langues, sciences, culture générale, carrière, maths...
# ══════════════════════════════════════════════════════════════════════════════

UNIVERSAL_TOPIC_MAP: dict[str, str] = {
    # ── Programmation ────────────────────────────────────────────────────────
    "python":              "python",
    "django":              "django",
    "flask":               "python",
    "fastapi":             "python",
    "javascript":          "javascript",
    "js":                  "javascript",
    "typescript":          "javascript",
    "nodejs":              "nodejs",
    "node":                "nodejs",
    "react":               "react",
    "vue":                 "javascript",
    "angular":             "javascript",
    "java":                "java",
    "spring":              "java",
    "go":                  "go",
    "golang":              "go",
    "rust":                "general",
    "php":                 "general",
    "ruby":                "general",
    "c++":                 "general",
    "swift":               "ios",
    "kotlin":              "android",
    "css":                 "css",
    "html":                "css",
    "sql":                 "db",
    "postgresql":          "db",
    "mysql":               "db",
    "mongodb":             "db",
    "redis":               "db",
    # ── IA / Data ────────────────────────────────────────────────────────────
    "machine learning":    "machine-learning",
    "apprentissage":       "machine-learning",
    "deep learning":       "deep-learning",
    "neural":              "deep-learning",
    "réseau de neurones":  "deep-learning",
    "nlp":                 "nlp",
    "traitement":          "nlp",
    "langage naturel":     "nlp",
    "data science":        "machine-learning",
    "données":             "machine-learning",
    "ia":                  "machine-learning",
    "intelligence artificielle": "machine-learning",
    "llm":                 "deep-learning",
    "gpt":                 "deep-learning",
    "transformer":         "deep-learning",
    # ── DevOps / Cloud ───────────────────────────────────────────────────────
    "docker":              "docker",
    "kubernetes":          "docker",
    "devops":              "docker",
    "ci/cd":               "docker",
    "aws":                 "aws",
    "cloud":               "aws",
    "azure":               "aws",
    "gcp":                 "aws",
    "linux":               "bash",
    "bash":                "bash",
    "shell":               "bash",
    "sre":                 "sre",
    "infrastructure":      "sre",
    # ── Mobile ───────────────────────────────────────────────────────────────
    "android":             "android",
    "ios":                 "ios",
    "flutter":             "flutter",
    "mobile":              "flutter",
    "react native":        "react",
    # ── Sécurité ─────────────────────────────────────────────────────────────
    "sécurité":            "security",
    "securite":            "security",
    "pentest":             "pentest",
    "cybersécurité":       "security",
    "hacking":             "pentest",
    "ctf":                 "pentest",
    # ── Maths & Sciences ─────────────────────────────────────────────────────
    "mathématiques":       "math",
    "maths":               "math",
    "algèbre":             "math",
    "calcul":              "math",
    "statistiques":        "machine-learning",
    "probabilités":        "math",
    # ── Interviews & Carrière ────────────────────────────────────────────────
    "interview":           "interview-questions",
    "entretien":           "interview-questions",
    "algorithme":          "interview-questions",
    "structure de données":"interview-questions",
    "leetcode":            "interview-questions",
    "carrière":            "interview-questions",
    # ── Universel / autres ───────────────────────────────────────────────────
    "programmation":       "general",
    "développement":       "general",
    "logiciel":            "general",
    "git":                 "general",
    "api":                 "general",
    "rest":                "general",
    "graphql":             "general",
    "architecture":        "general",
    "design pattern":      "general",
    "agile":               "general",
    "scrum":               "general",
}

# Mapping topic-key → (dossier_repo, readme)
_REPO_FILES: dict[str, tuple[str, str]] = {
    "python":             ("awesome-python",           "README.md"),
    "django":             ("awesome-django",           "README.md"),
    "javascript":         ("awesome-javascript",       "README.md"),
    "nodejs":             ("awesome-nodejs",           "README.md"),
    "react":              ("awesome-react",            "README.md"),
    "java":               ("awesome-java",             "README.md"),
    "go":                 ("awesome-go",               "README.md"),
    "css":                ("awesome-css",              "README.md"),
    "db":                 ("awesome-db",               "README.md"),
    "machine-learning":   ("awesome-machine-learning", "README.md"),
    "deep-learning":      ("awesome-deep-learning",    "README.md"),
    "nlp":                ("awesome-nlp",              "README.md"),
    "docker":             ("awesome-docker",           "README.md"),
    "aws":                ("awesome-aws",              "README.md"),
    "bash":               ("awesome-bash",             "README.md"),
    "sre":                ("awesome-sre",              "README.md"),
    "android":            ("awesome-android",          "README.md"),
    "ios":                ("awesome-ios",              "README.md"),
    "flutter":            ("awesome-flutter",          "README.md"),
    "security":           ("awesome-security",         "README.md"),
    "pentest":            ("awesome-pentest",          "README.md"),
    "math":               ("awesome-math",             "README.md"),
    "interview-questions":("awesome-interview-questions","README.md"),
    "general":            ("awesome",                  "readme.md"),
}


# ══════════════════════════════════════════════════════════════════════════════
# CLASSE PRINCIPALE : AssistantVocal
# ══════════════════════════════════════════════════════════════════════════════

class AssistantVocal:
    """
    Assistant vocal universel :
    - Écoute le micro (Vosk offline, rapide)
    - Génère une réponse enrichie par les awesome-lists
    - Lit la réponse à voix haute (pyttsx3 → gTTS → fallback)
    """

    def __init__(self, model_path: str | None = None):
        self.vosk_model   = None
        self.recognizer   = None
        self.tts_engine   = None
        self._tts_lock    = threading.Lock()
        self._audio_q: queue.Queue = queue.Queue()
        self._speaking    = False          # flag : en train de parler

        self._init_tts()
        self._init_vosk(model_path)

    # ──────────────────────────────────────────────────────────────────────────
    # TTS — Synthèse vocale
    # ──────────────────────────────────────────────────────────────────────────

    def _init_tts(self) -> None:
        """Initialise pyttsx3 avec voix française si dispo."""
        if not TTS_OK:
            return
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty("rate", 155)
            self.tts_engine.setProperty("volume", 0.92)
            for v in self.tts_engine.getProperty("voices"):
                if "fr" in v.id.lower() or "french" in v.name.lower():
                    self.tts_engine.setProperty("voice", v.id)
                    break
        except Exception as e:
            print(f"⚠️ TTS init : {e}")
            self.tts_engine = None

    def parler(self, texte: str, async_mode: bool = True) -> None:
        """
        Lit le texte à voix haute.
        async_mode=True → thread non-bloquant (ne freeze pas Streamlit)
        Priorité : pyttsx3 (offline) → gTTS+pygame (online) → print
        """
        if not texte or not texte.strip():
            return

        # Nettoyer le texte pour la voix (supprimer emoji, liens, symboles)
        texte_propre = self._nettoyer_pour_voix(texte)
        if not texte_propre.strip():
            return

        # Log Streamlit
        if ST_OK:
            try:
                st.session_state.setdefault("logs_vocaux", []).append(
                    f"🗣️ {texte_propre[:80]}…" if len(texte_propre) > 80 else f"🗣️ {texte_propre}"
                )
            except Exception:
                pass

        def _do_speak():
            self._speaking = True
            try:
                # ── pyttsx3 offline (recommandé) ──────────────────────────
                if self.tts_engine:
                    with self._tts_lock:
                        self.tts_engine.say(texte_propre)
                        self.tts_engine.runAndWait()
                    return

                # ── gTTS + pygame (online) ────────────────────────────────
                if GTTS_OK:
                    tts = gTTS(text=texte_propre, lang="fr", slow=False)
                    with tempfile.NamedTemporaryFile(
                        delete=False, suffix=".mp3"
                    ) as tmp:
                        chemin = tmp.name
                    tts.save(chemin)
                    pygame.mixer.music.load(chemin)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        pygame.time.wait(100)
                    os.unlink(chemin)
                    return

                # ── Fallback texte ────────────────────────────────────────
                print(f"🗣️ [TTS indisponible] {texte_propre}")

            except Exception as e:
                print(f"⚠️ parler() : {e}")
            finally:
                self._speaking = False

        if async_mode:
            threading.Thread(target=_do_speak, daemon=True).start()
        else:
            _do_speak()

    @staticmethod
    def _nettoyer_pour_voix(texte: str) -> str:
        """Supprime ce qui sonne mal à l'oral : émojis, URLs, symboles de code."""
        # Supprimer URLs
        texte = re.sub(r"https?://\S+", "", texte)
        # Supprimer emojis et symboles Unicode non-latins
        texte = re.sub(
            r"[\U00010000-\U0010ffff"
            r"\U0001F300-\U0001F9FF"
            r"\U00002700-\U000027BF"
            r"\U0000FE00-\U0000FE0F"
            r"\U00002000-\U00002BFF]",
            "", texte, flags=re.UNICODE
        )
        # Supprimer les blocs de code (```) 
        texte = re.sub(r"```[\s\S]*?```", " exemple de code ", texte)
        texte = re.sub(r"`[^`]+`", "", texte)
        # Supprimer les séparateurs décoratifs
        texte = re.sub(r"─{3,}", " ", texte)
        texte = re.sub(r"={3,}", " ", texte)
        texte = re.sub(r"\*{2,}", "", texte)
        # Supprimer les puces spéciales
        texte = re.sub(r"^[\s•·▶◀→←✅❌⚠️🔗📂🎯]+", "", texte, flags=re.MULTILINE)
        # Réduire les espaces multiples
        texte = re.sub(r" {2,}", " ", texte)
        texte = re.sub(r"\n{3,}", "\n", texte)
        return texte.strip()

    def arreter_parole(self) -> None:
        """Coupe immédiatement la voix si en cours."""
        try:
            if self.tts_engine and self._speaking:
                self.tts_engine.stop()
            if GTTS_OK and pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
        except Exception:
            pass
        self._speaking = False

    # ──────────────────────────────────────────────────────────────────────────
    # VOSK — Reconnaissance vocale
    # ──────────────────────────────────────────────────────────────────────────

    def _init_vosk(self, model_path: str | None = None) -> None:
        """Charge le modèle Vosk (cherche automatiquement si path=None)."""
        if not VOSK_OK or not SOUNDDEVICE_OK:
            return

        if not model_path or not Path(model_path).exists():
            candidates = [
                "models/vosk-model-small-fr-0.22",
                "models/vosk-model-fr-0.22",
                "models/vosk-model-small-en-us-0.15",
                "models/vosk-model-en-us-0.22",
                "../models/vosk-model-small-fr-0.22",
                r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia\models\vosk-model-small-fr-0.22",
                r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia\models\vosk-model-small-en-us-0.15",
            ]
            for c in candidates:
                if Path(c).exists():
                    model_path = c
                    break

        if not model_path or not Path(model_path).exists():
            print("❌ Modèle Vosk non trouvé")
            return
        try:
            vosk.SetLogLevel(-1)
            self.vosk_model = vosk.Model(model_path)
            self.recognizer = vosk.KaldiRecognizer(self.vosk_model, 16000)
            print(f"✅ Vosk chargé : {model_path}")
        except Exception as e:
            print(f"❌ Vosk : {e}")

    def _audio_callback(self, indata, frames, time_info, status) -> None:
        self._audio_q.put(bytes(indata))

    def ecouter(self, timeout: int = 5, silence_after: float = 1.2) -> str | None:
        """
        Écoute le micro et retourne le texte reconnu.
        - S'arrête dès qu'une phrase complète est détectée
        - Timeout strict pour ne jamais bloquer
        """
        if not self.vosk_model or not self.recognizer:
            return None

        # Vider la queue
        while not self._audio_q.empty():
            try:
                self._audio_q.get_nowait()
            except queue.Empty:
                break

        textes: list[str] = []
        t0 = time.time()
        t_last = time.time()

        try:
            with sd.RawInputStream(
                samplerate=16000,
                blocksize=4000,
                dtype="int16",
                channels=1,
                callback=self._audio_callback,
            ):
                while True:
                    if time.time() - t0 >= timeout:
                        break
                    try:
                        data = self._audio_q.get(timeout=0.3)
                        t_last = time.time()
                    except queue.Empty:
                        if textes and (time.time() - t_last) >= silence_after:
                            break
                        continue

                    if self.recognizer.AcceptWaveform(data):
                        mot = json.loads(
                            self.recognizer.Result()
                        ).get("text", "").strip()
                        if mot:
                            textes.append(mot)
                            break  # phrase complète → on coupe

            final = json.loads(
                self.recognizer.FinalResult()
            ).get("text", "").strip()
            if final:
                textes.append(final)

        except Exception as e:
            print(f"❌ Écoute : {e}")
            return None

        resultat = " ".join(textes).strip()
        return resultat if resultat else None

    def ecouter_et_analyser(self, timeout: int = 5) -> str | None:
        t = self.ecouter(timeout)
        return t.lower() if t else None

    def est_disponible(self) -> bool:
        return self.vosk_model is not None and self.recognizer is not None

    # ──────────────────────────────────────────────────────────────────────────
    # RÉPONSE ENRICHIE UNIVERSELLE
    # ──────────────────────────────────────────────────────────────────────────

    def enrichir_reponse(self, question: str, reponse: str) -> str:
        """
        Enrichit la réponse avec les ressources awesome adaptées au sujet.
        Fonctionne pour TOUS les domaines (tech, sciences, langues, culture...).
        """
        return _awesome.construire_reponse(question, reponse, sujet=question)


# ══════════════════════════════════════════════════════════════════════════════
# ANALYSEUR DE COMMANDES UNIVERSEL
# Couvre : tech, maths, sciences, langues, culture, carrière...
# ══════════════════════════════════════════════════════════════════════════════

# Mots qui déclenchent réponse courte
_SHORT_KW = {
    "en bref", "résumé", "résume", "courte", "court", "vite",
    "rapidement", "brièvement", "bref", "tldr", "tl;dr",
    "en 1 phrase", "en 2 phrases", "en quelques mots", "short",
}

def demande_reponse_courte(question: str) -> bool:
    q = question.lower()
    return any(kw in q for kw in _SHORT_KW)


def detecter_sujet(texte: str) -> str:
    """Détecte le sujet principal dans une question pour orienter le repo."""
    t = texte.lower()
    for kw, sujet in sorted(UNIVERSAL_TOPIC_MAP.items(), key=lambda x: -len(x[0])):
        if kw in t:
            return sujet
    return "general"


def analyser_commande_formation(texte: str) -> dict:
    """
    Analyse une commande vocale — couverture universelle.
    Retourne {"action": str, "reponse": str, ...}
    """
    if not texte:
        return {"action": "rien", "reponse": None}

    t = texte.lower().strip()

    # ── Salutations ──────────────────────────────────────────────────────────
    if any(m in t for m in ["bonjour", "salut", "hello", "coucou", "bonsoir", "hi"]):
        return {
            "action": "salutation",
            "reponse": (
                "Bonjour ! Je suis SkillFlow, votre assistant intelligent. "
                "Je peux répondre à vos questions sur la programmation, les maths, "
                "les sciences, les langues, et bien plus encore. "
                "Dites par exemple : formation Python, explique les décorateurs, "
                "ou posez n'importe quelle question."
            ),
        }

    # ── Demande de formation / cours ─────────────────────────────────────────
    if any(m in t for m in ["formation", "cours", "apprendre", "génère", "genere", "enseigne", "tutoriel"]):
        mots = t.split()
        stop = {"formation", "cours", "sur", "en", "de", "apprendre", "genere",
                "génère", "pour", "avec", "dans", "le", "la", "les", "une", "des",
                "enseigne", "tutoriel", "moi"}
        sujet = None
        for i, mot in enumerate(mots):
            if mot in stop and i + 1 < len(mots) and mots[i + 1] not in stop:
                sujet = mots[i + 1]
                break
        if not sujet:
            candidats = [m for m in mots if len(m) > 3 and m not in stop]
            sujet = candidats[-1] if candidats else None

        if sujet:
            return {
                "action": "generer_formation",
                "sujet": sujet,
                "reponse": f"Je génère une formation complète sur {sujet}.",
            }
        return {
            "action": "demander_sujet",
            "reponse": "Sur quel sujet voulez-vous une formation ?",
        }

    # ── Questions directes (universel) ────────────────────────────────────────
    # Technologie
    if any(m in t for m in ["qu'est-ce", "quoi", "explique", "expliques",
                             "comment", "pourquoi", "différence", "define",
                             "what is", "how to", "c'est quoi", "kesako"]):
        return {
            "action": "question_directe",
            "question": texte,
            "reponse": None,   # sera rempli par repondre_ia_locale
        }

    # ── Exercices ────────────────────────────────────────────────────────────
    if any(m in t for m in ["exercice", "pratique", "entraîne", "entraine", "tp"]):
        return {"action": "exercices", "reponse": "Pour quel sujet ?"}

    # ── Quiz ─────────────────────────────────────────────────────────────────
    if any(m in t for m in ["quiz", "test", "qcm", "évaluation", "evaluation"]):
        return {"action": "quiz", "reponse": "Sur quel thème voulez-vous un quiz ?"}

    # ── Aide ─────────────────────────────────────────────────────────────────
    if any(m in t for m in ["aide", "help", "commandes", "que sais-tu", "capabilities"]):
        return {
            "action": "aide",
            "reponse": (
                "Je peux vous aider avec : "
                "la programmation Python, JavaScript, Django, React, "
                "le Machine Learning et Deep Learning, "
                "les mathématiques et statistiques, "
                "la sécurité informatique, "
                "les entretiens techniques, "
                "et toute question générale. "
                "Dites simplement votre question !"
            ),
        }

    # ── Météo, news, blague (commandes rapides) ───────────────────────────────
    if any(m in t for m in ["météo", "meteo", "temps qu'il fait"]):
        return {"action": "meteo", "reponse": None}

    if any(m in t for m in ["actualité", "news", "nouvelles"]):
        return {"action": "news", "reponse": None}

    if any(m in t for m in ["blague", "joke", "drôle"]):
        blagues = [
            "Pourquoi les plongeurs plongent-ils toujours en arrière ? Parce que sinon ils tomberaient dans le bateau !",
            "Un développeur et sa femme se disputent. Elle dit : tu ne m'écoutes jamais ! Il répond : end of line.",
            "Comment appelle-t-on un chat tombé dans un pot de peinture ? Un chat-peint !",
        ]
        import random
        return {"action": "blague", "reponse": random.choice(blagues)}

    # ── Fallback : traiter comme question directe ─────────────────────────────
    return {
        "action": "question_directe",
        "question": texte,
        "reponse": None,
    }
# ==============================================================================
# FONCTION DE LECTURE VOCALE (AJOUTER ICI)
# ==============================================================================

def lire_reponse_vocalement(reponse: str, async_mode: bool = True) -> None:
    """
    Lit une réponse à voix haute en utilisant le TTS disponible.
    Version unifiée qui utilise les mêmes méthodes que AssistantVocal.
    """
    import re as _re
    
    if not reponse or not reponse.strip():
        return
    
    # Nettoyage du texte pour la lecture
    texte = reponse
    
    # Supprimer les URLs
    texte = _re.sub(r'https?://\S+', '', texte)
    
    # Remplacer les blocs de code par un message court
    texte = _re.sub(r'```[\s\S]*?```', ' exemple de code. ', texte)
    
    # Supprimer le code inline
    texte = _re.sub(r'`[^`]+`', '', texte)
    
    # Supprimer les caractères spéciaux et emojis
    texte = _re.sub(r'[─═•·▶◀→←✅❌⚠️🔗📂🎯🔊🎤📚💡🧠👤🤖#*_]', '', texte)
    
    # Normaliser les espaces
    texte = _re.sub(r'\s+', ' ', texte).strip()
    
    # Limiter la longueur
    if len(texte) > 500:
        texte = texte[:500].rsplit('.', 1)[0] + '.'
    
    if not texte:
        return
    
    # Log dans Streamlit
    try:
        import streamlit as st
        st.session_state.setdefault("logs_vocaux", []).append(f"🔊 Lecture: {texte[:50]}...")
    except:
        pass
    
    # Utiliser les méthodes disponibles
    
    # Méthode 1: AssistantVocal global (si disponible)
    try:
        import streamlit as st
        av = st.session_state.get("assistant_vocal")
        if av and hasattr(av, 'parler'):
            av.parler(texte, async_mode=async_mode)
            return
    except:
        pass
    
    # Méthode 2: pyttsx3 direct
    try:
        import pyttsx3
        engine = pyttsx3.init()
        engine.setProperty('rate', 155)
        engine.say(texte)
        if not async_mode:
            engine.runAndWait()
        else:
            import threading
            def _say():
                engine.say(texte)
                engine.runAndWait()
            threading.Thread(target=_say, daemon=True).start()
        return
    except:
        pass
    
    # Méthode 3: gTTS
    try:
        from gtts import gTTS
        import tempfile
        import os
        import pygame
        pygame.mixer.init()
        
        tts = gTTS(text=texte, lang='fr', slow=False)
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp:
            chemin = tmp.name
        tts.save(chemin)
        
        if async_mode:
            def _play():
                pygame.mixer.music.load(chemin)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(100)
                os.unlink(chemin)
            threading.Thread(target=_play, daemon=True).start()
        else:
            pygame.mixer.music.load(chemin)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            os.unlink(chemin)
    except:
        pass