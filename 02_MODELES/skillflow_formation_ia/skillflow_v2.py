#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW FORMATION IA — VERSION FINALE PROPRE
5 modes PDF + Chat IA + Vocal (Vosk) + Flashcards (Leitner)
+ Tuteur Socratique + Cartes Mentales + Notebook + Sources + Temps Réel
100% Local & Offline
"""

import io, json, os, queue, random, re, tempfile, threading, time, uuid, zipfile, base64, requests
from datetime import datetime
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

# Lazy imports for torch and transformers
try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    TORCH_OK = True
except (ImportError, OSError) as e:
    TORCH_OK = False
    print(f"[WARNING] Torch/Transformers not available: {e}")
    # Create stubs to prevent errors
    class AutoTokenizer:
        @staticmethod
        def from_pretrained(*args, **kwargs):
            return None
    class AutoModelForCausalLM:
        @staticmethod
        def from_pretrained(*args, **kwargs):
            return None

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (HRFlowable, PageBreak, Paragraph,
                                 SimpleDocTemplate, Spacer, Table, TableStyle)

# ── Imports optionnels ─────────────────────────────────────────────────────────
try:
    import plotly.graph_objects as go
    PLOTLY_OK = True
except ImportError:
    PLOTLY_OK = False

_GTTS_OK = _REQUESTS_OK = _RANDFACTS_OK = False
try:
    from gtts import gTTS
    import pygame; pygame.mixer.init()
    _GTTS_OK = True
except Exception: pass
try:
    import requests as _requests; _REQUESTS_OK = True
except ImportError: pass
try:
    import randfacts; _RANDFACTS_OK = True
except ImportError: pass

NEWS_API_KEY    = os.environ.get("NEWS_API_KEY", "")
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")

# ==============================================================================
# CONVERSION EMOJI → LUCIDE ICONS
# ==============================================================================
EMOJI_TO_LUCIDE = {
    "📚": "books", "📖": "book", "🏋️": "dumbbell", "❓": "help-circle", 
    "🗓️": "calendar", "💬": "message-circle", "⚡": "zap", "🧠": "brain",
    "🎓": "graduation-cap", "🎯": "target", "📝": "pen-tool", "🔊": "volume-2",
    "🎤": "microphone", "💡": "lightbulb", "🔗": "link", "📂": "folder",
    "✅": "check", "❌": "x", "⚠️": "alert-circle", "🔄": "rotate-cw",
    "🃏": "layers", "📊": "bar-chart-3", "➕": "plus", "🎭": "mask",
    "🔑": "key", "⏳": "hourglass", "👁️": "eye", "📥": "download",
    "🚀": "rocket", "⬡": "hexagon",
}

def emoji_to_lucide_html(text):
    """Convertit les emojis en icônes Lucide HTML"""
    for emoji, icon in EMOJI_TO_LUCIDE.items():
        text = text.replace(emoji, f"")
    return text

# ==============================================================================
# CONFIGURATION GLOBALE
# ==============================================================================
st.set_page_config(page_title="SkillFlow Formation IA", page_icon="🎯", layout="wide")

DOSSIER_MODELE    = Path("models/checkpoint-5")
DOSSIER_PROCESSED = Path("data/01_processed")
DOSSIER_SORTIE    = Path("data/00_raw/formations_entreprise")
DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)

MODES = {
    "Cours Complet":     "cours",
    "Exercices":         "exercices",
    " Quiz":               "quiz",
    "Plan Détaillé":     "plan",
    " PDFs par Chapitre": "chapitres_pdf",
}

RESSOURCES = {
    "docs":          "https://www.google.com/search?q={s}+documentation",
    "tutoriel":      "https://www.google.com/search?q={s}+tutorial",
    "exercices":     "https://www.google.com/search?q={s}+exercises",
    "video":         "https://www.youtube.com/results?search_query={s}+tutorial",
    "livre":         "https://www.google.com/search?q={s}+book",
    "certification": "https://www.google.com/search?q={s}+certification",
}

ROLES = {
    "tuteur":     "Guide l'apprenant par questions sans donner la réponse.",
    "expert":     "Répond avec des détails techniques avancés.",
    "débutant":   "Explique simplement comme à un novice.",
    "stratège":   "Donne un plan d'action concret et stratégique.",
    "socratique": "Pose des questions ouvertes pour stimuler la réflexion.",
}

# ==============================================================================
# ASSISTANT VOCAL — Vosk offline + pyttsx3/gTTS
# ==============================================================================
class AssistantVocal:
    def __init__(self, model_path=None):
        self.vosk_model  = None
        self.recognizer  = None
        self.tts_engine  = None
        self._audio_q    = queue.Queue()
        self._init_tts()
        self._init_vosk(model_path)

    def _init_tts(self):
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

    def _init_vosk(self, model_path):
        """Initialise Vosk avec téléchargement automatique du modèle français"""
        import zipfile
        import shutil
        
        candidates = [
            "models/vosk-model-small-fr-0.22", "models/vosk-model-fr-0.22",
        ]
        
        # Chercher un modèle existant
        if not model_path or not Path(model_path).exists():
            model_path = next((c for c in candidates if Path(c).exists()), None)
        
        # Télécharger le modèle français si nécessaire
        if not model_path:
            try:
                import requests
                fr_model_path = Path("models/vosk-model-small-fr-0.22")
                
                if not fr_model_path.exists():
                    st.session_state.setdefault("logs_vocaux", []).append("📥 Téléchargement modèle Vosk FR...")
                    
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
                                        if chunk:
                                            f.write(chunk)
                                
                                # Extraire et organiser
                                Path("models").mkdir(exist_ok=True)
                                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                                    zip_ref.extractall("models")
                                
                                zip_path.unlink()
                                
                                # Renommer si nécessaire
                                for extracted in Path("models").glob("vosk-model-*-fr-*"):
                                    if extracted.is_dir():
                                        model_path = str(extracted)
                                        break
                                
                                if model_path:
                                    st.session_state.setdefault("logs_vocaux", []).append(f"✅ Modèle FR téléchargé: {Path(model_path).name}")
                                    break
                        except Exception as e:
                            st.session_state.setdefault("logs_vocaux", []).append(f"⚠️ URL échouée: {str(e)[:50]}")
                            continue
                else:
                    model_path = str(fr_model_path)
                    
            except Exception as e:
                st.session_state.setdefault("logs_vocaux", []).append(f"⚠️ Téléchargement Vosk: {e}")
                return
        
        # Charger le modèle
        if model_path and Path(model_path).exists():
            try:
                import vosk
                vosk.SetLogLevel(-1)
                self.vosk_model = vosk.Model(model_path)
                self.recognizer = vosk.KaldiRecognizer(self.vosk_model, 16000)
                st.session_state.setdefault("logs_vocaux", []).append(f"✅ Vosk Français: {Path(model_path).name}")
            except Exception as e:
                st.session_state.setdefault("logs_vocaux", []).append(f"⚠️ Vosk chargement: {e}")
        else:
            st.session_state.setdefault("logs_vocaux", []).append("❌ Aucun modèle Vosk trouvé")

    def _cb(self, indata, frames, t, status):
        self._audio_q.put(bytes(indata))

    def ecouter(self, timeout=5):
        """Écoute avec amélioration de la détection vocale française"""
        if self.vosk_model and self.recognizer:
            while not self._audio_q.empty():
                try: self._audio_q.get_nowait()
                except: break
            
            textes, t0, t_last = [], time.time(), time.time()
            try:
                import sounddevice as sd
                with sd.RawInputStream(samplerate=16000, blocksize=4000,
                                       dtype='int16', channels=1, callback=self._cb):
                    while time.time() - t0 < timeout:
                        try:
                            data = self._audio_q.get(timeout=0.3)
                            t_last = time.time()
                        except:
                            if textes and (time.time() - t_last) >= 1.5:
                                break
                            continue
                        
                        if self.recognizer.AcceptWaveform(data):
                            result = json.loads(self.recognizer.Result()).get("text", "").strip()
                            if result and len(result) > 1:
                                # Amélioration : normaliser et corriger
                                result = self._normaliser_texte(result)
                                if result:
                                    textes.append(result)
                                    break
                    
                    # Résultat final
                    final = json.loads(self.recognizer.FinalResult()).get("text", "").strip()
                    if final and len(final) > 1:
                        final = self._normaliser_texte(final)
                        if final and final not in textes:
                            textes.append(final)
            
            except Exception as e:
                print(f"[Vosk Error] {e}")
            
            resultat = " ".join(textes).strip() if textes else None
            if resultat:
                return resultat
        
        # Fallback Google Speech Recognition avec français
        try:
            import speech_recognition as sr
            r = sr.Recognizer()
            r.energy_threshold = 8000  # Réduit pour meilleure sensibilité
            r.dynamic_energy_threshold = True
            
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=0.5)
                audio = r.listen(source, timeout=timeout, phrase_time_limit=10)
            
            # Essayer Google Speech Recognition en français
            try:
                text = r.recognize_google(audio, language='fr-FR').lower().strip()
                return self._normaliser_texte(text)
            except sr.UnknownValueError:
                return None
            except sr.RequestError:
                return None
        
        except Exception:
            return None
    
    def _normaliser_texte(self, texte):
        """Normalise le texte reconnu (supprime bruits, accents problématiques)"""
        if not texte:
            return None
        
        t = texte.lower().strip()
        
        # Supprimer caractères parasites
        t = re.sub(r'\s+', ' ', t)
        t = re.sub(r'[0-9]{2,}', '', t)  # Supprimer longs chiffres
        t = re.sub(r'[^\w\sàâäèéêëîïôûùüœç\-]', '', t, flags=re.UNICODE)
        
        # Corrections phonétiques courantes en français
        corrections = {
            r'\bde1\b': 'de',
            r'\bde2\b': 'de',
            r'\bde3\b': 'de',
            r'\bde 1\b': '',
            r'\bde 2\b': '',
            r'\bde\s+de\b': 'de',
            r'\bou\b': 'ou',
            r'\bé\s+é\b': 'é',
            r'\bcours\b': 'cours',
            r'\bformation\b': 'formation',
            r'\bpython\b': 'python',
            r'\bdjango\b': 'django',
            r'\bfinanc\b': 'finance',
            r'\bfinance\b': 'finance',
            r'\bfinancier\b': 'finance',
            r'\bfinances\b': 'finance',
            r'\btnance\b': 'finance',
        }
        
        for pattern, replacement in corrections.items():
            t = re.sub(pattern, replacement, t, flags=re.IGNORECASE)
        
        t = t.strip()
        return t if len(t) > 1 else None

    def parler(self, texte):
        """Synthèse vocale avec nettoyage du texte"""
        if not texte or not texte.strip():
            return
        
        # Supprimer Markdown et HTML
        propre = re.sub(r'https?://\S+', '', texte)
        propre = re.sub(r'```[\s\S]*?```', ' code. ', propre)
        propre = re.sub(r'`[^`]+`', '', propre)
        propre = re.sub(r'\*\*([^*]+)\*\*', r'\1', propre)  # **bold** → bold
        propre = re.sub(r'\*([^*]+)\*', r'\1', propre)      # *italic* → italic
        propre = re.sub(r'#+ ', '', propre)                  # # Headers
        
        # Supprimer emojis, Unicode, symboles
        propre = re.sub(r'[─═•·▶◀→←✅❌⚠️🔗📂🎯🔊🎤📚💡🧠👤🤖📚🌤️📰💡⏰🎨🔢💹🇬🇧🔗#*_]', '', propre)
        propre = re.sub(r'!\[.*?\]\(.*?\)', '', propre)      # Images Markdown
        propre = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', propre)  # [text](url) → text
        
        # Normaliser les espaces
        propre = re.sub(r'\s+', ' ', propre).strip()[:2000]
        
        if not propre:
            return
        
        # pyttsx3 avec gestion COM Windows
        engine = None
        pythoncom_ok = False
        try:
            import pyttsx3
            try:
                import pythoncom
                pythoncom.CoInitialize()
                pythoncom_ok = True
            except ImportError: pass
            
            engine = pyttsx3.init()
            engine.setProperty('rate', 140)  # Vitesse (140-160 pour français)
            engine.setProperty('volume', 1.0)
            
            # Chercher voix française
            for v in engine.getProperty('voices'):
                if 'fr' in v.id.lower() or 'french' in v.name.lower():
                    engine.setProperty('voice', v.id)
                    break
            
            engine.say(propre)
            engine.runAndWait()
            return
        except Exception as e:
            pass
        finally:
            if engine:
                try: engine.stop()
                except: pass
            if pythoncom_ok:
                try:
                    import pythoncom
                    pythoncom.CoUninitialize()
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
            
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            
            try:
                pygame.mixer.music.unload()
                os.unlink(chemin)
            except: pass
        except Exception:
            pass

    def est_disponible(self):
        return self.vosk_model is not None


# ── Fonctions vocales globales ─────────────────────────────────────────────────
def parler(texte):
    """Lance la synthèse vocale dans un thread séparé pour ne pas bloquer Streamlit."""
    if not texte: return
    
    av = st.session_state.get("assistant_vocal")
    if av:
        t = threading.Thread(target=av.parler, args=(texte,), daemon=True)
        t.start()
    else:
        # Fallback pyttsx3 + gTTS
        def _tts(txt):
            if not txt or not txt.strip():
                return
            
            # Nettoyage
            propre = re.sub(r'https?://\S+', '', txt)
            propre = re.sub(r'```[\s\S]*?```', ' code. ', propre)
            propre = re.sub(r'`[^`]+`', '', propre)
            propre = re.sub(r'\*\*([^*]+)\*\*', r'\1', propre)
            propre = re.sub(r'\*([^*]+)\*', r'\1', propre)
            propre = re.sub(r'#+ ', '', propre)
            propre = re.sub(r'[─═•·▶◀→←✅❌⚠️🔗📂🎯🔊🎤📚💡🧠👤🤖📚🌤️📰💡⏰🎨🔢💹🇬🇧#*_]', '', propre)
            propre = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', propre)
            propre = re.sub(r'\s+', ' ', propre).strip()[:1500]
            
            if not propre:
                return
            
            # Essayer pyttsx3 d'abord
            try:
                import pyttsx3
                e = pyttsx3.init()
                e.setProperty('rate', 140)
                for v in e.getProperty('voices'):
                    if 'fr' in v.id.lower() or 'french' in v.name.lower():
                        e.setProperty('voice', v.id)
                        break
                e.say(propre)
                e.runAndWait()
                e.stop()
                return
            except Exception:
                pass
            
            # Fallback gTTS
            try:
                from gtts import gTTS
                import pygame
                
                if not pygame.mixer.get_init():
                    pygame.mixer.init()
                
                tts = gTTS(text=propre, lang='fr', slow=False)
                with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as f:
                    chemin = f.name
                
                tts.save(chemin)
                pygame.mixer.music.load(chemin)
                pygame.mixer.music.play()
                
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(100)
                
                try: os.unlink(chemin)
                except: pass
            except Exception:
                pass
        
        t = threading.Thread(target=_tts, args=(texte,), daemon=True)
        t.start()

def ecouter(timeout=6):
    """Écoute la voix avec support du français amélioré"""
    av = st.session_state.get("assistant_vocal")
    if av: 
        result = av.ecouter(timeout)
        if result:
            return av._normaliser_texte(result)
        return result
    
    # Fallback Google Speech Recognition
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        r.energy_threshold = 8000  # Sensibilité augmentée
        r.dynamic_energy_threshold = True
        
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, 0.5)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=10)
        
        text = r.recognize_google(audio, language='fr-FR').lower().strip()
        
        # Normalisation basique
        text = re.sub(r'\s+', ' ', text)
        if text:
            return text
    
    except Exception:
        return None


# ── Utilitaires news/météo/fait ────────────────────────────────────────────────
def get_news_fr():
    if not _REQUESTS_OK or not NEWS_API_KEY:
        return ["⚠️ Clé NewsAPI non configurée"]
    try:
        d = _requests.get(f"https://newsapi.org/v2/top-headlines?country=fr&pageSize=3&apiKey={NEWS_API_KEY}", timeout=5).json()
        if d.get('status') == 'ok':
            return [f"📰 {a['title']}" for a in d['articles'][:3]]
    except: pass
    return ["❌ Actualités indisponibles"]

def get_meteo(ville="Paris"):
    if not _REQUESTS_OK or not WEATHER_API_KEY:
        return "⚠️ Clé OpenWeatherMap non configurée"
    try:
        d = _requests.get(f"http://api.openweathermap.org/data/2.5/weather?q={ville}&appid={WEATHER_API_KEY}&lang=fr&units=metric", timeout=5).json()
        if d.get('cod') == 200:
            return f"{round(d['main']['temp'])}°C, {d['weather'][0]['description']} à {ville}"
    except: pass
    return f"❌ Météo indisponible pour {ville}"

def get_fait():
    if _RANDFACTS_OK:
        try: return randfacts.getFact()
        except: pass
    return random.choice([
        "Python a été créé en 1991 par Guido van Rossum.",
        "Le premier ordinateur pesait 27 tonnes.",
        "90% des données mondiales ont été créées ces 2 dernières années.",
        "Le bug vient d'un vrai insecte trouvé en 1947.",
    ])


# ── Commande vocale avec fuzzy matching ───────────────────────────────────────
from difflib import SequenceMatcher

def similarity(a, b):
    """Calcule la similarité entre deux chaînes 0-1"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def trouver_domaine_proche(texte, threshold=0.6):
    """Trouve le domaine le plus proche par fuzzy matching"""
    t_norm = texte.lower().strip()
    
    # Aliases et variations
    variations_domaines = {
        "django": ["django", "djanggo", "diango", "jango"],
        "python": ["python", "pithon", "pitôn", "python3"],
        "machine learning": ["machine learning", "machine léarning", "machinal", "ml", "machine l"],
        "deep learning": ["deep learning", "deep leurning", "deep l", "deeplearning"],
        "devops": ["devops", "dévops", "dev ops", "devop"],
        "cloud": ["cloud", "cloude", "clou", "aws", "azure", "gcp"],
        "project management": ["project management", "projet management", "management", "agile", "scrum"],
        "marketing": ["marketing", "marke", "mark", "digital", "seo", "publicité"],
        "microsoft excel": ["excel", "excelle", "excel", "microsoft", "xlsm"],
        "comptabilité": ["comptabilité", "compta", "comptable", "finance", "bilan"],
        "ressources humaines": ["ressources humaines", "rh", "human resources", "hr", "recruitement", "recrutement"],
        "anglais": ["anglais", "english", "langue", "toeic", "toefl"],
        "ux/ui design": ["design", "ui", "ux", "figma", "design ui", "uxui"],
        "mathématiques": ["mathématiques", "math", "maths", "mathéma"],
        "finance": ["finance", "financier", "bourse", "portefeuille", "investissem"],
    }
    
    # Chercher la meilleure correspondance
    best_domaine = None
    best_score = threshold
    
    for domaine, variations in variations_domaines.items():
        for var in variations:
            score = similarity(t_norm, var)
            if score > best_score:
                best_score = score
                best_domaine = domaine
    
    return best_domaine, best_score

def extraire_question_sur_domaine(texte, domaine):
    """Extrait la question relative au domaine"""
    t_lower = texte.lower()
    
    # Mots déclencheurs
    declencheurs = ["sur", "c'est quoi", "c'est", "explique", "comment", "pourquoi", "apprendre", "formation", "cours"]
    
    for decl in declencheurs:
        if decl in t_lower:
            idx = t_lower.find(decl)
            reste = texte[idx + len(decl):].strip()
            if reste:
                return reste
    
    return texte

def repondre_avec_domaine(domaine, tokenizer=None, modele=None):
    """Génère une réponse riche en utilisant le modèle IA"""
    if domaine not in DOMAINES_ETENDUS:
        return f"Désolé, je ne trouve pas de formation sur {domaine}."
    
    info = DOMAINES_ETENDUS[domaine]
    
    # Essayer de générer du contenu réel avec le modèle IA
    if tokenizer and modele:
        try:
            contenu_genere = gen_formation_ia(
                tokenizer, modele, 
                domaine, 
                niveau="Débutant",
                temperature=0.7
            )
            if contenu_genere and len(contenu_genere) > 50:
                # Le contenu généré est bon
                reponse = f"📚 **{info['titre']}**\n\n"
                reponse += contenu_genere[:1500] + "\n\n"  # Limiter la longueur
                reponse += f"💡 Commencez votre formation complète dans l'onglet **Générer** !"
                return reponse
        except Exception as e:
            print(f"[GEN] Erreur génération: {e}")
            pass  # Fallback au résumé statique
    
    # Fallback: Résumé statique
    reponse = f"📚 **{info['titre']}**\n\n"
    reponse += f"{info['description']}\n\n"
    reponse += f"**Domaine:** {info['domaine']}\n"
    reponse += f"**Prérequis:** {info.get('prerequis', 'Aucun')}\n"
    
    # Compétences principales
    if 'competences' in info:
        reponse += f"\n**Compétences à acquérir:**\n"
        for comp in info['competences'][:3]:
            reponse += f"• {comp}\n"
    
    # Débouchés
    if 'debouches' in info:
        reponse += f"\n**Débouchés professionnels:**\n"
        for debs in info['debouches'][:3]:
            reponse += f"• {debs}\n"
    
    # Quiz rapide (1-2 questions)
    if 'quiz_qa' in info and info['quiz_qa']:
        qa = random.choice(info['quiz_qa'])
        reponse += f"\n**Question rapide:** {qa[0]}\n"
        reponse += f"*Réponse:* {qa[1]}\n"
    
    reponse += f"\n💡 Commencez votre formation complète dans l'onglet **Générer** !"
    return reponse

def traiter_commande_vocale(texte, tokenizer, modele):
    """Traite la commande vocale avec détection de domaines et génération de réponses"""
    t = texte.lower().strip()
    
    # Commands utilitaires
    if any(w in t for w in ["météo", "meteo", "température", "temp"]):
        ville = "Paris"
        mots = t.split()
        for i, m in enumerate(mots):
            if m in ["à","a","pour"] and i+1 < len(mots):
                ville = mots[i+1].capitalize(); break
        return {"action": "meteo", "reponse": f"🌤️ Météo de {ville} : {get_meteo(ville)}"}
    
    if any(w in t for w in ["actualité","news","nouvelles", "actualités"]):
        return {"action": "news", "reponse": "📰 Actualités:\n" + "\n".join(get_news_fr())}
    
    if any(w in t for w in ["fait aléatoire","anecdote","fun fact", "saviez vous"]):
        return {"action": "fait", "reponse": f"💡 Le saviez-vous ? {get_fait()}"}
    
    if any(w in t for w in ["heure","quelle heure", "l'heure"]):
        return {"action": "heure", "reponse": f"⏰ Il est {datetime.now().strftime('%H:%M')}."}
    
    # 1. Priorité: Questions sur le contenu généré en cours
    import streamlit as st
    last_data = st.session_state.get("last_data", "")
    last_sujet = st.session_state.get("last_sujet", "")
    
    if last_data and len(t) > 3:
        # Si le texte ressemble à une question directe
        if any(q in t for q in ["c'est quoi", "explique", "comment", "pourquoi", "qu'est ce", "quel"]):
            contexte = f"Tu es un expert. Utilise CE contenu généré pour répondre à la question: \n{last_data[:2000]}\n"
            rep = repondre_ia(tokenizer, modele, t, contexte=contexte)
            return {"action": "qna_cours", "reponse": rep}
        
        # Vérifier si l'utilisateur nomme directement le sujet en cours
        domaine_actuel, _ = trouver_domaine_proche(last_sujet, threshold=0.5)
        domaine_dit, score_dit = trouver_domaine_proche(t, threshold=0.5)
        if (domaine_actuel and domaine_dit == domaine_actuel) or (last_sujet.lower() in t) or ("finance" in t and "finance" in last_sujet.lower()):
            contexte = f"Fais un résumé très concis et engageant de ce cours pour l'utilisateur: \n{last_data[:2000]}\n"
            rep = repondre_ia(tokenizer, modele, f"Parle-moi de {last_sujet}", contexte=contexte)
            return {"action": "qna_cours", "reponse": rep}

    # 2. Détection de domaines avec fuzzy matching
    domaine, score = trouver_domaine_proche(t, threshold=0.5)
    if domaine and score >= 0.55:
        reponse = repondre_avec_domaine(domaine, tokenizer, modele)
        return {"action": "formation", "domaine": domaine, "reponse": reponse}
    
    # 3. Mots-clés formation
    for mc in ["formation sur", "cours sur", "apprendre", "formation", "enseigne moi"]:
        if mc in t:
            idx = t.find(mc) + len(mc)
            reste = t[idx:].strip()
            sujet = reste.split(" et ")[0].split(",")[0].strip() if reste else ""
            if sujet and len(sujet) > 2:
                # Chercher le sujet dans les domaines
                domaine, score = trouver_domaine_proche(sujet, threshold=0.4)
                if domaine and score >= 0.45:
                    reponse = repondre_avec_domaine(domaine, tokenizer, modele)
                    return {"action": "formation", "domaine": domaine, "reponse": reponse}
                else:
                    return {"action": "formation", "sujet": sujet, 
                           "reponse": f"📚 Formation sur {sujet} - cherche dans l'onglet Générer !"}
    
    # 4. Fallback IA locale
    contexte_fallback = ""
    if last_data:
        contexte_fallback = f"Contexte actuel (utilise-le si pertinent pour la réponse): \n{last_data[:1500]}\n"
    return {"action": "ia", "reponse": repondre_ia(tokenizer, modele, texte, contexte=contexte_fallback)}


# ==============================================================================
# IA LOCALE
# ==============================================================================
def repondre_ia(tokenizer, modele, question, contexte=""):
    if not tokenizer or not modele:
        return _fallback(question)
    prompt = f"Tu es SkillFlow, expert pédagogique. Réponds en français.\n\n{contexte}Question: {question}\n\nRéponse:"
    try:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            out = modele.generate(**inputs, max_new_tokens=700, temperature=0.7,
                                   do_sample=True, top_p=0.9, repetition_penalty=1.15,
                                   pad_token_id=tokenizer.pad_token_id)
        full = tokenizer.decode(out[0], skip_special_tokens=True)
        rep = full.split("Réponse:")[-1].strip() if "Réponse:" in full else full[len(prompt):].strip()
        return rep if rep and len(rep) > 20 else _fallback(question)
    except Exception as e:
        return _fallback(question)

def _fallback(q):
    q = q.lower()
    if "machine learning" in q or " ml " in q:
        return ("**Machine Learning** : sous-domaine IA qui apprend à partir de données.\n\n"
                "**Types :** Supervisé (classification, régression), Non supervisé (clustering), "
                "Renforcement.\n\n**Bibliothèques :** scikit-learn, TensorFlow, PyTorch.")
    if "python" in q:
        return "Python est un langage interprété, multi-paradigme, créé en 1991. Syntaxe claire, riche bibliothèque standard."
    if "django" in q:
        return "Django est un framework web Python MVT haute productivité. ORM, admin auto, auth intégrée."
    if "docker" in q:
        return "Docker conteneurise les applications. `docker build`, `docker run`, `docker compose`."
    return f"Je n'ai pas pu générer une réponse pour '{q}'. Reformulez ou consultez la documentation officielle."

def gen_formation_ia(tokenizer, modele, sujet, niveau, temperature):
    """Génère du contenu de formation structuré avec exercices et corrections"""
    if not tokenizer or not modele: return ""
    
    # Prompt structuré pour générer des formations de qualité
    prompt = f"""Génère du contenu de formation STRUCTURÉ sur '{sujet}' pour niveau {niveau}.

FORMAT OBLIGATOIRE:
[CONTENU]
Explication détaillée avec concepts clés.

[EXERCICE]
Énoncé: (précis et clair)
Indice: (pour aider l'apprenant)
Réponse: (avec explications)
Critères: (liste de validation)

[ERREURS À ÉVITER]
- Erreur 1: ... → Solution: ...
- Erreur 2: ... → Solution: ...

[RESSOURCES]
- Documentation officielle
- Tutoriels recommandés
- Livres de référence

CONTENU:"""
    
    try:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            out = modele.generate(**inputs, max_new_tokens=800, temperature=temperature,
                                   do_sample=True, top_p=0.9, repetition_penalty=1.2,
                                   pad_token_id=tokenizer.pad_token_id)
        full = tokenizer.decode(out[0], skip_special_tokens=True)
        # Extraire le contenu après le prompt
        content = full[len(prompt):].strip() if full.startswith(prompt) else full
        # Nettoyer et formater
        return content[:1500] if content else "Contenu indisponible"
    except Exception as e:
        print(f"[ERROR] Génération IA échouée: {e}")
        return ""


# ==============================================================================
# CLASSES NOTEBOOK / FLASHCARDS / TUTEUR / MULTIMODAL / SOURCES / AGENT
# ==============================================================================
class SystemeFlashcards:
    def __init__(self):
        self.boites = {
            1: {"intervalle": 1,  "cartes": [], "nom": "📦 Quotidien"},
            2: {"intervalle": 3,  "cartes": [], "nom": "📦 3 jours"},
            3: {"intervalle": 7,  "cartes": [], "nom": "📦 1 semaine"},
            4: {"intervalle": 14, "cartes": [], "nom": "📦 2 semaines"},
            5: {"intervalle": 30, "cartes": [], "nom": "📦 1 mois"},
        }

    def ajouter_carte(self, question, reponse, chapitre=""):
        carte = {"id": str(uuid.uuid4()), "question": question, "reponse": reponse,
                 "chapitre": chapitre, "boite": 1, "date_creation": datetime.now(),
                 "derniere_revision": None, "nb_revisions": 0}
        self.boites[1]["cartes"].append(carte)
        return carte

    def cartes_a_reviser(self):
        aujourd = datetime.now().date()
        res = []
        for num, boite in self.boites.items():
            for c in boite["cartes"]:
                if c["derniere_revision"]:
                    if (aujourd - c["derniere_revision"].date()).days >= boite["intervalle"]:
                        res.append(c)
                else:
                    res.append(c)
        return res

    def repondre(self, carte_id, correct):
        for num, boite in self.boites.items():
            for i, c in enumerate(boite["cartes"]):
                if c["id"] == carte_id:
                    c["derniere_revision"] = datetime.now()
                    c["nb_revisions"] += 1
                    nv = min(num+1, 5) if correct else 1
                    c["boite"] = nv
                    if nv != num:
                        boite["cartes"].pop(i)
                        self.boites[nv]["cartes"].append(c)
                    return correct
        return None

    def stats(self):
        total = sum(len(b["cartes"]) for b in self.boites.values())
        return {"total": total,
                "par_boite": {n: len(b["cartes"]) for n, b in self.boites.items()},
                "a_reviser": len(self.cartes_a_reviser()),
                "maitrisees": len(self.boites[5]["cartes"])}


class TuteurSocratique:
    QUESTIONS = [
        "Que comprenez-vous déjà sur **{c}** ?",
        "Pouvez-vous donner un exemple concret de **{c}** ?",
        "Quelle différence entre **{c}** et un concept similaire ?",
        "Comment appliqueriez-vous **{c}** dans un projet réel ?",
        "Quels pièges éviter avec **{c}** ?",
    ]

    def __init__(self, tokenizer, modele, sujet):
        self.tokenizer = tokenizer
        self.modele = modele
        self.sujet = sujet
        self.niveaux = {}
        self.maitrises = []

    def question_sur(self, concept):
        return random.choice(self.QUESTIONS).format(c=concept)

    def evaluer(self, reponse, concept):
        score = min(10, max(1, len(reponse.strip().split()) // 3))
        self.niveaux[concept] = score
        if score >= 7:
            self.maitrises.append(concept)
            feedback = f"✅ Excellent ! Vous maîtrisez **{concept}**."
            suite = self.question_sur(f"concept avancé lié à {concept}")
        elif score >= 4:
            feedback = f"👍 Bien ! Approfondissons **{concept}**."
            suite = self.question_sur(concept)
        else:
            feedback = f"💡 Reprenons **{concept}** depuis le début."
            suite = f"Décrivez **{concept}** en une seule phrase."
        return {"score": score, "feedback": feedback, "suite": suite}


class FormationNotebook:
    def __init__(self, sujet):
        self.sujet = sujet
        self.sources = []
        self.notes = []
        self.flashcards = []

    def ajouter_source(self, nom, type_src, contenu=""):
        self.sources.append({"id": str(uuid.uuid4())[:6], "nom": nom,
                              "type": type_src, "date": datetime.now(), "contenu": contenu})

    def ajouter_note(self, titre, contenu):
        self.notes.append({"id": str(uuid.uuid4())[:6], "titre": titre,
                            "contenu": contenu, "date": datetime.now()})

    def generer_flashcards(self, n=10):
        self.flashcards = [
            {"id": str(uuid.uuid4())[:6], "question": f"Q{i+1} sur {self.sujet}",
             "reponse": f"Réponse {i+1}", "difficulte": random.choice(["facile","moyen","difficile"])}
            for i in range(n)]
        return self.flashcards

    def rechercher(self, req):
        return [s for s in self.sources if req.lower() in s.get("contenu","").lower()]

    def exporter(self, fmt="json"):
        if fmt == "json":
            return json.dumps(
                {"sujet": self.sujet,
                 "sources": [{k: (v.isoformat() if isinstance(v, datetime) else v) for k,v in s.items()} for s in self.sources],
                 "notes":   [{k: (v.isoformat() if isinstance(v, datetime) else v) for k,v in n.items()} for n in self.notes]},
                indent=2, ensure_ascii=False)
        md = f"# Notebook : {self.sujet}\n\n## Sources\n"
        for s in self.sources: md += f"- {s['nom']} ({s['type']})\n"
        md += "\n## Notes\n"
        for n in self.notes: md += f"### {n['titre']}\n{n['contenu']}\n\n"
        return md


class GestionnaireSources:
    def __init__(self):
        self.sources = []

    def ajouter_source(self, titre, contenu, type_src="texte"):
        self.sources.append({"id": str(uuid.uuid4())[:8], "titre": titre,
                              "contenu": contenu, "type": type_src,
                              "date": datetime.now(), "nb_citations": 0})

    def rechercher(self, req):
        res = []
        for s in self.sources:
            if req.lower() in s["contenu"].lower():
                pos = s["contenu"].lower().find(req.lower())
                ctx = s["contenu"][max(0,pos-80):min(len(s["contenu"]),pos+len(req)+80)]
                res.append({"source": s, "contexte": ctx})
        return res

    def reponse_citee(self, rep_base, sources):
        rep = rep_base + "\n\n**Sources :**\n"
        for r in sources[:3]:
            rep += f"- *{r['source']['titre']}*\n"
            r["source"]["nb_citations"] += 1
        return rep


class GenerateurMultimodal:
    def __init__(self, tokenizer, modele):
        self.tokenizer = tokenizer
        self.modele = modele

    def carte_mentale(self, ch):
        concepts = list(set(m for s in ch.get('sections', []) for m in s.get('contenu', '').split() if len(m) > 5))[:6]
        code = f"```mermaid\nmindmap\n  root(({ch['titre'][:30]}))\n"
        for c in concepts: code += f"    {c}\n"
        return code + "```"

    def podcast(self, ch):
        return {"texte": f"Bienvenue dans ce podcast sur {ch['titre']}. "
                         + " ".join(s.get('contenu', '')[:200] for s in ch.get('sections', [])[:2])}

    def presentation(self, ch):
        slides = [f"# {ch['titre']}\n\n*Présentation générée*\n\n"]
        for i, s in enumerate(ch.get('sections', [])[:4]):
            titre = s.get('titre', f'Section {i+1}')
            contenu = s.get('contenu', '').replace('\n', ' ')[:300]
            slides.append(f"## Slide {i+2}: {titre}\n\n{contenu}...\n\n")
        slides.append("## Conclusion\n\nMerci !")
        return slides


class AgentVocal:
    def __init__(self, tokenizer, modele, av):
        self.tokenizer = tokenizer
        self.modele = modele
        self.av = av
        self.is_listening = self.is_speaking = self.is_processing = False
        self.tq = queue.Queue()
        self.rq = queue.Queue()
        self.conversation = []

    def start(self):
        if self.is_listening: return
        self.is_listening = self.is_processing = True
        for tgt in (self._listen, self._process, self._speak):
            t = threading.Thread(target=tgt, daemon=True)
            t.start()

    def stop(self):
        self.is_listening = self.is_processing = self.is_speaking = False

    def _listen(self):
        buf, t_last = [], time.time()
        while self.is_listening:
            if self.is_speaking: time.sleep(0.2); continue
            txt = self.av.ecouter(2) if self.av else ecouter(2)
            if txt and txt.strip():
                buf.append(txt); t_last = time.time()
            elif buf and (time.time() - t_last) > 1.5:
                self.tq.put(" ".join(buf)); buf.clear()

    def _process(self):
        while self.is_processing:
            try:
                txt = self.tq.get(timeout=1)
                self.conversation.append({"role": "user", "content": txt})
                ctx = "".join(f"{'U' if m['role']=='user' else 'A'}: {m['content']}\n"
                              for m in self.conversation[-3:-1])
                rep = repondre_ia(self.tokenizer, self.modele, txt, ctx)
                self.conversation.append({"role": "assistant", "content": rep})
                self.rq.put(rep)
            except queue.Empty: continue
            except Exception: time.sleep(0.5)

    def _speak(self):
        while self.is_listening:
            try:
                rep = self.rq.get(timeout=1)
                if rep:
                    self.is_speaking = True
                    if self.av: self.av.parler(rep)
                    else: parler(rep[:500])
                    self.is_speaking = False
            except: continue


# ==============================================================================
# BASE DE DONNÉES DE FORMATIONS
# ==============================================================================
SUJETS_DATA = {
    "django": {
        "titre": "DJANGO — Framework Web Python",
        "description": "Framework web Python haute productivité, basé sur MVT. Utilisé par Instagram, Pinterest, Mozilla, NASA.",
        "chapitres": [
            {
                "titre": "Installation, Projet et Architecture MVT",
                "sections": [
                    ("Qu'est-ce que Django ?",
                     "Django est un framework web Python open-source créé en 2005, basé sur MVT "
                     "(Model-View-Template). Il fournit ORM, admin automatique, authentification, "
                     "formulaires, migrations et protection CSRF. Utilisé par Instagram, Pinterest et la NASA.",
                     "python -m venv venv\nsource venv/bin/activate\npip install django pillow\n"
                     "django-admin startproject monsite .\npython manage.py startapp blog\n"
                     "python manage.py runserver  # → http://127.0.0.1:8000/"),
                    ("Structure d'un projet Django",
                     "Un projet Django contient manage.py et un dossier de configuration. "
                     "Chaque fonctionnalité est isolée dans une app. INSTALLED_APPS liste toutes les apps.",
                     "# settings.py\nINSTALLED_APPS = [\n    'django.contrib.admin',\n"
                     "    'django.contrib.auth',\n    'blog',  # votre app\n]\n\n"
                     "DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}\n"
                     "LANGUAGE_CODE = 'fr-fr'\nTIME_ZONE = 'Europe/Paris'"),
                ],
                "exercices": [
                    {"titre": "Créer un projet Django 'boutique'", "difficulte": "Débutant", "duree": "30 min",
                     "enonce": "1. Créer un venv et installer Django\n2. Créer le projet boutique\n"
                               "3. Créer l'app catalogue\n4. L'enregistrer dans INSTALLED_APPS\n5. Lancer le serveur",
                     "solution": "python -m venv venv && source venv/bin/activate\npip install django\n"
                                 "django-admin startproject boutique .\npython manage.py startapp catalogue\n"
                                 "python manage.py migrate && python manage.py runserver"},
                    {"titre": "Séparer settings dev/prod", "difficulte": "Intermédiaire", "duree": "45 min",
                     "enonce": "1. Séparer settings en base.py, dev.py, prod.py\n"
                               "2. SECRET_KEY via variable d'environnement\n3. DEBUG=False en prod",
                     "solution": "# settings/base.py\nimport os\n"
                                 "SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'changeme')\n\n"
                                 "# settings/prod.py\nfrom .base import *\nDEBUG = False\n"
                                 "ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')"},
                ],
                "erreurs": [
                    "Oublier d'enregistrer l'app dans INSTALLED_APPS → modèles non détectés",
                    "Lancer migrate sans makemigrations → BDD incohérente",
                    "DEBUG=True en production → fuite d'informations sensibles",
                ],
                "objectifs": ["Installer et configurer Django", "Comprendre l'architecture MVT"],
                "concepts_cles": ["manage.py", "settings.py", "INSTALLED_APPS", "MVT", "migrations"],
            },
            {
                "titre": "Modèles et ORM",
                "sections": [
                    ("Définir des modèles",
                     "Chaque classe héritant de models.Model devient une table SQL. "
                     "Les attributs sont des champs. La classe Meta configure le tri.",
                     "from django.db import models\nfrom django.contrib.auth.models import User\n\n"
                     "class Article(models.Model):\n    STATUTS = [('brouillon','Brouillon'),('publie','Publié')]\n"
                     "    titre   = models.CharField(max_length=200)\n"
                     "    auteur  = models.ForeignKey(User, on_delete=models.CASCADE)\n"
                     "    contenu = models.TextField()\n"
                     "    statut  = models.CharField(max_length=20, choices=STATUTS, default='brouillon')\n"
                     "    vues    = models.PositiveIntegerField(default=0)\n"
                     "    class Meta:\n        ordering = ['-id']\n    def __str__(self): return self.titre"),
                    ("QuerySet et ORM",
                     "Le QuerySet est paresseux. select_related et prefetch_related évitent le problème N+1.",
                     "Article.objects.create(titre='Test', auteur=user)\n"
                     "Article.objects.filter(statut='publie').select_related('auteur')\n"
                     "Article.objects.filter(vues__gt=100).update(statut='archive')"),
                ],
                "exercices": [
                    {"titre": "Modèles Produit, Commande, LigneCommande",
                     "difficulte": "Intermédiaire", "duree": "60 min",
                     "enonce": "Créer 3 modèles liés avec méthodes total() et sous_total()",
                     "solution": "class Produit(models.Model):\n    nom  = models.CharField(max_length=200)\n"
                                 "    prix = models.DecimalField(max_digits=10, decimal_places=2)\n\n"
                                 "class Commande(models.Model):\n    client = models.ForeignKey(User, on_delete=models.CASCADE)\n"
                                 "    def total(self): return sum(l.sous_total() for l in self.lignes.all())\n\n"
                                 "class LigneCommande(models.Model):\n"
                                 "    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='lignes')\n"
                                 "    produit  = models.ForeignKey(Produit, on_delete=models.PROTECT)\n"
                                 "    quantite = models.PositiveIntegerField()\n"
                                 "    def sous_total(self): return self.produit.prix * self.quantite"},
                ],
                "erreurs": [
                    "Utiliser .get() quand plusieurs objets correspondent → MultipleObjectsReturned",
                    "Oublier select_related en boucle → problème N+1",
                    "Modifier sans .save() → changements non persistés",
                ],
                "objectifs": ["Définir des modèles Django", "Maîtriser le QuerySet API"],
                "concepts_cles": ["Model", "CharField", "ForeignKey", "QuerySet", "select_related"],
            },
            {
                "titre": "Vues, URLs et Templates",
                "sections": [
                    ("Vues FBV et CBV",
                     "FBV = fonctions simples. CBV = classes réutilisables pour CRUD standard.",
                     "from django.views.generic import ListView\nfrom django.contrib.auth.decorators import login_required\n\n"
                     "class ArticleListView(ListView):\n    model = Article\n    paginate_by = 10\n"
                     "    def get_queryset(self): return Article.objects.filter(statut='publie')\n\n"
                     "@login_required\ndef creer(request):\n    if request.method == 'POST':\n"
                     "        form = ArticleForm(request.POST)\n        if form.is_valid():\n"
                     "            form.save()\n    return render(request, 'form.html', {'form': ArticleForm()})"),
                    ("URLs et Templates",
                     "urls.py mappe les chemins vers les vues. Les templates utilisent {{ }} et {% %}.",
                     "app_name = 'blog'\nurlpatterns = [\n"
                     "    path('', views.ArticleListView.as_view(), name='liste'),\n"
                     "    path('<slug:slug>/', views.detail, name='detail'),\n]\n\n"
                     "# Template\n{% extends 'base.html' %}\n{% block content %}\n"
                     "{% for a in articles %}\n  <h2>{{ a.titre }}</h2>\n{% endfor %}\n{% endblock %}"),
                ],
                "exercices": [
                    {"titre": "ListView paginée + DetailView avec compteur de vues",
                     "difficulte": "Intermédiaire", "duree": "60 min",
                     "enonce": "1. ListView paginée (10/page)\n2. DetailView avec compteur de vues\n3. URLs avec namespace 'blog'",
                     "solution": "class ArticleListView(ListView):\n    queryset = Article.objects.filter(statut='publie')\n"
                                 "    paginate_by = 10\n\ndef detail(request, slug):\n"
                                 "    article = get_object_or_404(Article, slug=slug)\n"
                                 "    article.vues += 1\n    article.save(update_fields=['vues'])\n"
                                 "    return render(request, 'detail.html', {'article': article})"},
                ],
                "erreurs": ["Oublier as_view() sur une CBV → TypeError",
                            "Oublier enctype='multipart/form-data' → fichiers non reçus"],
                "objectifs": ["Créer des vues FBV et CBV", "Configurer les URLs avec namespaces"],
                "concepts_cles": ["FBV", "CBV", "ListView", "urls.py", "templates"],
            },
            {
                "titre": "Authentification, Admin et Déploiement",
                "sections": [
                    ("Authentification Django",
                     "Django fournit login, logout, register, permissions et groupes.",
                     "from django.contrib.auth import views as auth_views\n\nurlpatterns += [\n"
                     "    path('login/', auth_views.LoginView.as_view(), name='login'),\n"
                     "    path('logout/', auth_views.LogoutView.as_view(), name='logout'),\n]\n\n"
                     "def register(request):\n    if request.method == 'POST':\n"
                     "        form = UserCreationForm(request.POST)\n        if form.is_valid():\n"
                     "            user = form.save()\n            login(request, user)\n"
                     "    return render(request, 'register.html', {'form': UserCreationForm()})"),
                    ("Admin et déploiement",
                     "L'admin est personnalisable. Gunicorn + Nginx pour la production.",
                     "@admin.register(Article)\nclass ArticleAdmin(admin.ModelAdmin):\n"
                     "    list_display  = ['titre', 'auteur', 'statut', 'vues']\n"
                     "    list_filter   = ['statut']\n    search_fields = ['titre']\n\n"
                     "# Déploiement\ngunicorn monsite.wsgi:application --bind 0.0.0.0:8000 --workers 3"),
                ],
                "exercices": [
                    {"titre": "Déploiement Gunicorn + Nginx", "difficulte": "Expert", "duree": "120 min",
                     "enonce": "1. settings prod.py (DEBUG=False, PostgreSQL)\n2. collectstatic\n3. Gunicorn + Nginx",
                     "solution": "pip install gunicorn psycopg2-binary\ngunicorn monsite.wsgi:application --bind 0.0.0.0:8000\n\n"
                                 "# /etc/nginx/sites-available/monsite\nserver {\n    listen 80;\n"
                                 "    location /static/ { alias /var/www/staticfiles/; }\n"
                                 "    location / { proxy_pass http://127.0.0.1:8000; }\n}"},
                ],
                "erreurs": ["DEBUG=True en production", "Ne pas collecter les statiques",
                            "SECRET_KEY en dur dans le code"],
                "objectifs": ["Implémenter l'authentification", "Déployer en production"],
                "concepts_cles": ["auth", "login_required", "admin", "Gunicorn", "Nginx"],
            },
        ],
        "quiz": [
            ("Que signifie MVT ?", "Model (données), View (logique), Template (HTML)."),
            ("Différence null=True et blank=True ?", "null=True : NULL en BDD. blank=True : vide autorisé dans les formulaires."),
            ("Comment récupérer un objet ou renvoyer 404 ?", "get_object_or_404(Model, pk=pk)"),
            ("À quoi sert select_related() ?", "JOIN SQL pour ForeignKey. Évite le problème N+1."),
            ("Différence FBV vs CBV ?", "FBV = fonctions simples. CBV = classes réutilisables pour CRUD."),
            ("Comment protéger une vue ?", "@login_required pour FBV, LoginRequiredMixin pour CBV."),
            ("Que fait form.save(commit=False) ?", "Crée l'objet en mémoire sans BDD. Permet d'ajouter des champs."),
            ("Comment afficher une URL dans un template ?", "{% url 'blog:detail' slug=article.slug %}"),
            ("Commandes migrations ?", "python manage.py makemigrations puis python manage.py migrate."),
            ("Différence MEDIA et STATIC ?", "STATIC : fichiers du code source. MEDIA : fichiers uploadés."),
            ("Qu'est-ce que le CSRF ?", "Protection Cross-Site Request Forgery. Exige {% csrf_token %} dans les formulaires POST."),
            ("Qu'est-ce que l'ORM Django ?", "Interagit avec la BDD via Python sans SQL."),
        ],
        "plan_jours": [
            ("Jour 1", "Installation, projet, apps, Hello World", ["startproject","runserver"]),
            ("Jour 2", "Modèles, migrations, QuerySet, shell", ["makemigrations","migrate","shell"]),
            ("Jour 3", "Vues FBV/CBV, URLs avec namespaces", ["views.py","urls.py","path()"]),
            ("Jour 4", "Templates : héritage, filtres, tags", ["extends","block","for"]),
            ("Jour 5", "Formulaires, validation, login/logout", ["ModelForm","is_valid()","login_required"]),
            ("Jour 6", "Admin avancé, fichiers statiques, settings prod", ["admin.register","collectstatic"]),
            ("Jour 7", "Projet blog complet + déploiement", ["Gunicorn","Nginx","PostgreSQL"]),
        ],
    },
    "python": {
        "titre": "PYTHON — Langage de Programmation Polyvalent",
        "description": "Python est un langage de haut niveau, lisible et polyvalent. Utilisé en IA, web, data science, automation.",
        "chapitres": [
            {
                "titre": "Fondamentaux Python",
                "sections": [
                    ("Variables, Types et Fonctions",
                     "Python est dynamiquement typé. Types de base : int, float, str, bool, list, dict, tuple, set.",
                     "nom = 'Alice'\nage = 30\n\n# f-strings\nprint(f'Bonjour {nom}, tu as {age} ans')\n\n"
                     "def calculer_tva(prix, taux=0.20):\n    return prix * (1 + taux)\n\n"
                     "doubler = lambda x: x * 2\na, b, *reste = [1, 2, 3, 4, 5]"),
                    ("Structures de contrôle",
                     "Python utilise if/elif/else, for, while. Les comprehensions créent des collections en une ligne.",
                     "if age >= 18:\n    print('Majeur')\n\n"
                     "for i in range(10): print(i)\n\n"
                     "carres = [x**2 for x in range(10) if x % 2 == 0]\n"
                     "double = {k: v*2 for k, v in d.items()}"),
                ],
                "exercices": [
                    {"titre": "Calculateur de notes", "difficulte": "Débutant", "duree": "30 min",
                     "enonce": "Créer une fonction retournant : moyenne, min, max, médiane, nb > moyenne",
                     "solution": "def analyser_notes(notes):\n    if not notes: return None\n"
                                 "    triees = sorted(notes)\n    n = len(notes)\n"
                                 "    moyenne = sum(notes) / n\n"
                                 "    mediane = triees[n//2] if n%2 else (triees[n//2-1]+triees[n//2])/2\n"
                                 "    return {'moyenne': round(moyenne,2), 'min': min(notes),\n"
                                 "            'max': max(notes), 'mediane': mediane,\n"
                                 "            'au_dessus': sum(1 for x in notes if x > moyenne)}"},
                ],
                "erreurs": ["Utiliser == pour None → utiliser 'is None'",
                            "Modifier une liste en l'itérant",
                            "def f(lst=[]) comme argument mutable par défaut"],
                "objectifs": ["Maîtriser les types Python", "Écrire des fonctions claires"],
                "concepts_cles": ["int","str","list","dict","def","f-strings","comprehensions"],
            },
            {
                "titre": "Programmation Orientée Objet",
                "sections": [
                    ("Classes et Objets",
                     "Python supporte la POO complète : classes, héritage, encapsulation, polymorphisme.",
                     "class CompteBancaire:\n    def __init__(self, titulaire, solde=0):\n"
                     "        self.titulaire = titulaire\n        self._solde = solde\n\n"
                     "    @property\n    def solde(self): return self._solde\n\n"
                     "    def deposer(self, montant):\n        if montant <= 0: raise ValueError('Montant invalide')\n"
                     "        self._solde += montant\n\n"
                     "    def __str__(self): return f'Compte {self.titulaire}: {self._solde}€'"),
                ],
                "exercices": [
                    {"titre": "Système de bibliothèque", "difficulte": "Intermédiaire", "duree": "90 min",
                     "enonce": "Classes : Livre (titre,auteur,isbn,disponible), Membre (max 3 emprunts), Bibliotheque",
                     "solution": "class Livre:\n    def __init__(self, titre, auteur, isbn):\n"
                                 "        self.titre = titre; self.auteur = auteur\n"
                                 "        self.isbn = isbn; self.disponible = True\n\n"
                                 "class Membre:\n    QUOTA = 3\n    def __init__(self, nom, email):\n"
                                 "        self.nom = nom; self.email = email; self.emprunts = []\n"
                                 "    def peut_emprunter(self): return len(self.emprunts) < self.QUOTA\n\n"
                                 "class Bibliotheque:\n    def __init__(self):\n        self.catalogue = {}; self.membres = {}\n\n"
                                 "    def emprunter(self, isbn, email):\n"
                                 "        l = self.catalogue.get(isbn)\n        m = self.membres.get(email)\n"
                                 "        if not l: raise ValueError('Livre introuvable')\n"
                                 "        if not l.disponible: raise ValueError('Non disponible')\n"
                                 "        if not m.peut_emprunter(): raise ValueError('Quota atteint')\n"
                                 "        l.disponible = False; m.emprunts.append(isbn)"},
                ],
                "erreurs": ["Oublier 'self' → TypeError",
                            "Attributs de classe mutables partagés → bugs subtils",
                            "Ne pas appeler super().__init__() → attributs du parent manquants"],
                "objectifs": ["Concevoir des classes bien structurées", "Maîtriser l'héritage"],
                "concepts_cles": ["class","__init__","self","héritage","@property","__str__"],
            },
            {
                "titre": "Modules Avancés et Bonnes Pratiques",
                "sections": [
                    ("Exceptions et Décorateurs",
                     "Python gère les exceptions avec try/except. Les décorateurs modifient les fonctions.",
                     "import functools, time\n\ndef retry(n=3, delay=1):\n    def decorator(func):\n"
                     "        @functools.wraps(func)\n        def wrapper(*args, **kwargs):\n"
                     "            for attempt in range(n):\n                try: return func(*args, **kwargs)\n"
                     "                except Exception as e:\n                    if attempt == n-1: raise\n"
                     "                    time.sleep(delay)\n        return wrapper\n    return decorator\n\n"
                     "@retry(n=3, delay=0.5)\ndef appel_api(endpoint): ..."),
                ],
                "exercices": [
                    {"titre": "Context Managers et Générateurs", "difficulte": "Avancé", "duree": "60 min",
                     "enonce": "1. Décorateur @timer avec contextlib\n2. Générateur pour lire un gros CSV ligne par ligne",
                     "solution": "from contextlib import contextmanager\n\n@contextmanager\ndef timer(label):\n"
                                 "    import time\n    debut = time.time()\n    try: yield\n"
                                 "    finally: print(f'{label}: {time.time()-debut:.3f}s')\n\n"
                                 "def lire_csv(fichier):\n    with open(fichier, encoding='utf-8') as f:\n"
                                 "        for ligne in f:\n            yield ligne.strip().split(',')"},
                ],
                "erreurs": ["Attraper Exception trop largement → masque les vraies erreurs",
                            "Oublier @functools.wraps → perd __name__ et __doc__",
                            "Ne pas fermer les fichiers → fuites de ressources"],
                "objectifs": ["Gérer les exceptions", "Créer des décorateurs réutilisables"],
                "concepts_cles": ["try/except","with","décorateurs","générateurs","functools"],
            },
        ],
        "quiz": [
            ("Différence list et tuple ?", "List : mutable []. Tuple : immuable (). Tuples hashables et plus rapides."),
            ("Qu'est-ce que GIL ?", "Global Interpreter Lock — empêche l'exécution parallèle de threads."),
            ("Différence == et 'is' ?", "== compare les valeurs. 'is' compare les références mémoire."),
            ("Qu'est-ce qu'un générateur ?", "Fonction avec 'yield' produisant des valeurs à la demande."),
            ("À quoi sert @property ?", "Accéder à une méthode comme un attribut avec getter/setter."),
            ("Différence *args et **kwargs ?", "*args : positionnels variables (tuple). **kwargs : nommés variables (dict)."),
            ("Qu'est-ce qu'une comprehension ?", "[x*2 for x in range(10) if x%2==0] — liste en une ligne."),
            ("Qu'est-ce que 'with' ?", "Context manager : garantit __exit__ même en cas d'exception."),
            ("Différence deepcopy et copy ?", "copy : superficielle (imbriqués partagés). deepcopy : récursive complète."),
            ("Qu'est-ce que __slots__ ?", "Liste fixe d'attributs. Réduit l'utilisation mémoire."),
        ],
        "plan_jours": [
            ("Jour 1", "Variables, types, opérateurs, f-strings", ["int","str","list","print"]),
            ("Jour 2", "Structures de contrôle, boucles, fonctions", ["if","for","while","def"]),
            ("Jour 3", "Listes, tuples, dicts, sets, comprehensions", ["list","dict","set","zip"]),
            ("Jour 4", "POO : classes, héritage, méthodes spéciales", ["class","__init__","@property"]),
            ("Jour 5", "Fichiers, exceptions, modules", ["open()","try/except","import"]),
            ("Jour 6", "Décorateurs, générateurs, fonctions avancées", ["@decorator","yield","functools"]),
            ("Jour 7", "Projet final avec tests et documentation", ["unittest","pytest","argparse"]),
        ],
    },
}

ALIAS = {
    "js":"javascript","nodejs":"javascript","reactjs":"react","vuejs":"vue",
    "flask":"python","fastapi":"python","mysql":"sql","postgresql":"sql",
    "postgres":"sql","sqlite":"sql","mongodb":"nosql","redis":"nosql",
    "ml":"machine learning","ia":"machine learning","ai":"machine learning",
    "tensorflow":"deep learning","pytorch":"deep learning",
    "docker":"devops","kubernetes":"devops","k8s":"devops",
    "aws":"cloud","azure":"cloud","gcp":"cloud",
    "excel":"microsoft excel","vba":"microsoft excel",
    "agile":"project management","scrum":"project management",
    "rh":"ressources humaines","hr":"ressources humaines",
    "compta":"comptabilité","maths":"mathématiques","stats":"statistiques",
    "ui":"ux/ui design","ux":"ux/ui design","figma":"ux/ui design",
    "mkt":"marketing","seo":"marketing",
    "english":"anglais","español":"espagnol",
}

DOMAINES_ETENDUS = {
    "machine learning": {
        "domaine": "Intelligence Artificielle", "icone": "🤖",
        "description": "Apprentissage automatique : supervised, unsupervised, scikit-learn, déploiement.",
        "prerequis": "Python, mathématiques de base",
        "debouches": ["Data Scientist","ML Engineer","Analyste Data"],
        "chapitres_titres": ["Fondamentaux ML et workflow","Algorithmes supervisés","Algorithmes non supervisés","Pipeline et déploiement"],
        "competences": ["Implémenter des modèles supervisés","Évaluer et optimiser","Feature engineering","Déployer un modèle"],
        "outils": ["scikit-learn","pandas","numpy","MLflow","FastAPI"],
        "exercices_types": ["Classification iris","Régression prix immobilier","Clustering K-means","API de prédiction"],
        "quiz_qa": [
            ("Différence overfitting et underfitting ?","Overfitting : trop adapté au train, mauvais en test. Underfitting : trop simple, mauvais partout."),
            ("Qu'est-ce que la validation croisée ?","Diviser en k folds, entraîner k fois. Estimation plus robuste des performances."),
            ("Différence classification et régression ?","Classification : prédire une catégorie. Régression : prédire une valeur numérique."),
            ("Qu'est-ce que le feature engineering ?","Créer ou transformer des variables : normalisation, encodage, nouvelles features."),
            ("À quoi sert la matrice de confusion ?","Évaluer un classifieur : vrais/faux positifs/négatifs. Calcule précision, rappel, F1."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Introduction ML, types, workflow, pandas/numpy"),
            ("Jour 2","Régression linéaire, évaluation, métriques"),
            ("Jour 3","Classification : KNN, SVM, Random Forest"),
            ("Jour 4","Feature engineering, preprocessing, pipelines"),
            ("Jour 5","Validation croisée, GridSearch, RandomSearch"),
            ("Jour 6","Clustering K-means, PCA"),
            ("Jour 7","Projet final : pipeline ML + API FastAPI"),
        ],
    },
    "deep learning": {
        "domaine": "Intelligence Artificielle", "icone": "🧠",
        "description": "Réseaux de neurones profonds : CNN, RNN, Transformers, LLM. PyTorch, TensorFlow.",
        "prerequis": "Machine Learning, Python, algèbre linéaire",
        "debouches": ["ML Engineer","Research Scientist","NLP Engineer"],
        "chapitres_titres": ["Réseaux de neurones et backprop","CNN pour la vision","RNN, LSTM et Transformers","LLM et Fine-tuning"],
        "competences": ["Implémenter des réseaux avec PyTorch","Construire modèles vision/NLP","Fine-tuner des LLM","Déployer en production"],
        "outils": ["PyTorch","TensorFlow/Keras","Hugging Face","MLflow","FastAPI"],
        "exercices_types": ["CNN CIFAR-10","BERT fine-tuné sentiment","GPT-2 génération","Pipeline MLOps"],
        "quiz_qa": [
            ("Qu'est-ce que la rétropropagation ?","Calcul des gradients par la règle de la chaîne. Ajuste les poids pour minimiser la loss."),
            ("Qu'est-ce que le dropout ?","Désactiver aléatoirement p% de neurones. Régularisation contre l'overfitting."),
            ("Différence CNN et RNN ?","CNN : grilles spatiales (images). RNN : séquences temporelles, état caché."),
            ("Qu'est-ce que l'attention ?","Pondère l'importance de chaque token. Attention(Q,K,V) = softmax(QK^T/√d)V."),
            ("Différence GPT et BERT ?","GPT : auto-regressif, génère. BERT : bidirectionnel, meilleur pour la compréhension."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Perceptron, réseau fully connected, backprop"),
            ("Jour 2","PyTorch : tenseurs, autograd, training loop"),
            ("Jour 3","CNN : convolutions, pooling, ResNet"),
            ("Jour 4","NLP : tokenization, embeddings, LSTM"),
            ("Jour 5","Transformers, BERT, GPT, Hugging Face"),
            ("Jour 6","Fine-tuning LLM, LoRA, évaluation"),
            ("Jour 7","Projet final : fine-tuner + API + Docker"),
        ],
    },
    "devops": {
        "domaine": "DevOps & Infrastructure", "icone": "⚙️",
        "description": "Docker, Kubernetes, CI/CD, Infrastructure as Code.",
        "prerequis": "Linux de base, notions de réseau",
        "debouches": ["DevOps Engineer","SRE","Platform Engineer"],
        "chapitres_titres": ["Docker : conteneurs et images","CI/CD : GitHub Actions","Kubernetes : orchestration","IaC : Terraform et Ansible"],
        "competences": ["Conteneuriser avec Docker","Créer des pipelines CI/CD","Orchestrer avec Kubernetes","Gérer l'infra avec Terraform"],
        "outils": ["Docker","Kubernetes","GitHub Actions","Terraform","Ansible","Prometheus"],
        "exercices_types": ["Dockeriser une app","Pipeline CI/CD complet","Déploiement K8s","Infra cloud Terraform"],
        "quiz_qa": [
            ("Différence VM et conteneur ?","VM : OS complet, lourd. Conteneur : partage le kernel host, léger, rapide."),
            ("Qu'est-ce qu'un Dockerfile ?","Fichier pour construire une image Docker. Chaque instruction crée un layer mis en cache."),
            ("Qu'est-ce que Docker Compose ?","Outil YAML pour applications multi-conteneurs. Idéal en développement local."),
            ("Qu'est-ce qu'un Pod Kubernetes ?","Plus petite unité déployable. 1+ conteneurs partageant réseau et stockage."),
            ("Différence Terraform et Ansible ?","Terraform : provisionning cloud. Ansible : configuration de serveurs existants."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Linux, Docker : images, conteneurs, Dockerfile"),
            ("Jour 2","Docker Compose, réseaux, volumes, registry"),
            ("Jour 3","CI/CD : GitHub Actions, tests automatisés"),
            ("Jour 4","Kubernetes : pods, deployments, services"),
            ("Jour 5","Helm, ConfigMaps, Secrets, HPA"),
            ("Jour 6","Terraform, Ansible, Prometheus + Grafana"),
            ("Jour 7","Projet : app CI/CD + déploiement K8s"),
        ],
    },
    "cloud": {
        "domaine": "Cloud Computing", "icone": "☁️",
        "description": "AWS, Azure ou GCP. Compute, stockage, BDD managées, serverless, IAM.",
        "prerequis": "Réseaux de base, Linux",
        "debouches": ["Cloud Architect","Cloud Engineer","Solutions Architect"],
        "chapitres_titres": ["Fondamentaux et IAM","Compute & Networking","Stockage & BDD managées","Serverless et HA"],
        "competences": ["Déployer sur AWS/Azure/GCP","Configurer réseau et sécurité","Utiliser services managés","Architecturer pour la HA"],
        "outils": ["AWS / Azure / GCP","Terraform","Lambda","S3","RDS","CloudWatch"],
        "exercices_types": ["App web avec LB","Serverless Lambda + API Gateway","Multi-région HA"],
        "quiz_qa": [
            ("Différence IaaS, PaaS, SaaS ?","IaaS : infra virtualisée. PaaS : plateforme gérée. SaaS : logiciel complet."),
            ("Qu'est-ce que IAM ?","Identity and Access Management : gestion des permissions. Moindre privilège."),
            ("Qu'est-ce que le serverless ?","Pas de serveur à gérer. Facturation à l'invocation. Auto-scaling natif."),
            ("Qu'est-ce qu'une VPC ?","Virtual Private Cloud : réseau privé isolé. Subnets, security groups, NAT gateway."),
            ("Différence horizontal et vertical scaling ?","Vertical : ajouter RAM/CPU. Horizontal : ajouter des machines."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Compte cloud, IAM, régions, AZ"),
            ("Jour 2","Compute : VM, auto-scaling, load balancer"),
            ("Jour 3","Réseau : VPC, subnets, security groups"),
            ("Jour 4","Stockage : S3, EBS — BDD : RDS, DynamoDB"),
            ("Jour 5","Serverless : Lambda, API Gateway"),
            ("Jour 6","CI/CD cloud, monitoring, coûts"),
            ("Jour 7","Architecture 3-tiers haute disponibilité"),
        ],
    },
    "project management": {
        "domaine": "Management", "icone": "📋",
        "description": "Agile, Scrum, Kanban, planification et livraison de projets.",
        "prerequis": "Aucun prérequis",
        "debouches": ["Chef de Projet","Scrum Master","Product Owner"],
        "chapitres_titres": ["Fondamentaux et triangle des contraintes","Agile & Scrum","Planification WBS et Gantt","Leadership et clôture"],
        "competences": ["Planifier avec WBS/Gantt","Animer des sprints Scrum","Gérer les risques","Livrer dans les délais"],
        "outils": ["Jira","Trello","Asana","MS Project","Confluence","Monday.com"],
        "exercices_types": ["Backlog priorisé","Sprint 2 semaines","Matrice des risques","Plan de communication"],
        "quiz_qa": [
            ("Triangle des contraintes ?","Scope, Time, Cost. Changer l'un impacte les deux autres."),
            ("Différence Agile et Waterfall ?","Waterfall : séquentiel. Agile : itératif, adaptatif, livraisons fréquentes."),
            ("Qu'est-ce qu'un sprint ?","Itération 1-4 semaines : Planning, Daily, Review, Retrospective."),
            ("Rôles Scrum ?","Product Owner (backlog), Scrum Master (facilite), Development Team."),
            ("Definition of Done ?","Critères qu'un incrément doit satisfaire. Partagée par toute l'équipe."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Fondamentaux, parties prenantes, charte"),
            ("Jour 2","Planification : WBS, Gantt, estimation"),
            ("Jour 3","Risques, qualité, communication"),
            ("Jour 4","Agile : valeurs, User Stories, backlog"),
            ("Jour 5","Scrum : rôles, ceremonies, sprint"),
            ("Jour 6","Kanban, Lean, outils, métriques"),
            ("Jour 7","Projet final : planifier de A à Z"),
        ],
    },
    "marketing": {
        "domaine": "Business & Communication", "icone": "📣",
        "description": "Marketing digital : SEO, réseaux sociaux, email marketing, publicité payante, analytics.",
        "prerequis": "Aucun prérequis",
        "debouches": ["Digital Marketer","Community Manager","SEO Manager"],
        "chapitres_titres": ["Fondamentaux et 4P","SEO & Content Marketing","Réseaux sociaux & Paid","Email et analytics"],
        "competences": ["Stratégie marketing digitale","Optimiser le SEO","Créer des campagnes","Mesurer le ROI"],
        "outils": ["Google Analytics 4","Google Ads","Meta Ads","Semrush","Mailchimp","HubSpot"],
        "exercices_types": ["Audit SEO","Calendrier éditorial","Campagne Meta Ads","Dashboard analytics"],
        "quiz_qa": [
            ("Les 4P ?","Product, Price, Place, Promotion."),
            ("Différence SEO et SEA ?","SEO : naturel, gratuit, long terme. SEA : payant, immédiat."),
            ("Qu'est-ce que le CTR ?","(clics / impressions) × 100."),
            ("Qu'est-ce que le ROAS ?","Return On Ad Spend : revenus / budget pub."),
            ("Qu'est-ce que le growth hacking ?","Croissance rapide avec budget limité : A/B tests, viral loops."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Stratégie, personas, positionnement"),
            ("Jour 2","SEO : mots-clés, on-page, technique"),
            ("Jour 3","Content marketing, copywriting"),
            ("Jour 4","Réseaux sociaux, community management"),
            ("Jour 5","Google Ads, Meta Ads, LinkedIn Ads"),
            ("Jour 6","Email marketing, automation, CRM"),
            ("Jour 7","Analytics, A/B testing, reporting ROI"),
        ],
    },
    "microsoft excel": {
        "domaine": "Bureautique", "icone": "📊",
        "description": "Formules avancées, TCD, Power Query, macros VBA.",
        "prerequis": "Utilisation de base d'un ordinateur",
        "debouches": ["Analyste Business","Contrôleur de Gestion","Data Analyst"],
        "chapitres_titres": ["Formules avancées","TCD et graphiques","Power Query","VBA"],
        "competences": ["Maîtriser les formules","Créer des TCD","Automatiser avec Power Query/VBA"],
        "outils": ["Excel 365","Power Query","Power Pivot","VBA"],
        "exercices_types": ["Dashboard commercial TCD","Power Query multi-sources","Macro rapport","Modèle financier"],
        "quiz_qa": [
            ("Différence RECHERCHEV et INDEX/EQUIV ?","RECHERCHEV : première colonne. INDEX/EQUIV : flexible, cherche n'importe où."),
            ("Qu'est-ce qu'un TCD ?","Tableau Croisé Dynamique : résume des données par drag & drop."),
            ("Qu'est-ce que Power Query ?","ETL intégré : importe, nettoie, transforme sans formules."),
            ("À quoi sert SIERREUR ?","Capture les erreurs (#N/A, #DIV/0!) et retourne une valeur alternative."),
            ("Qu'est-ce que XLOOKUP ?","Successeur de RECHERCHEV (Excel 365). Cherche dans n'importe quel sens."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Interface, formules de base, mise en forme"),
            ("Jour 2","Formules avancées : RECHERCHEV, INDEX/EQUIV"),
            ("Jour 3","TCD, graphiques dynamiques, slicers"),
            ("Jour 4","Power Query : import, nettoyage"),
            ("Jour 5","Fonctions statistiques, financières, date"),
            ("Jour 6","VBA : macros, procédures, boucles"),
            ("Jour 7","Tableau de bord complet automatisé"),
        ],
    },
    "comptabilité": {
        "domaine": "Finance & Gestion", "icone": "💰",
        "description": "Comptabilité générale, analytique. PCG, états financiers, fiscalité.",
        "prerequis": "Mathématiques de base",
        "debouches": ["Comptable","Assistant Comptable","Contrôleur de Gestion"],
        "chapitres_titres": ["Plan comptable et débit/crédit","Bilan et compte de résultat","Comptabilité analytique","TVA et fiscalité"],
        "competences": ["Enregistrer les opérations","Lire un bilan","Calculer coûts et marges","Gérer la TVA"],
        "outils": ["Sage","Ciel Compta","QuickBooks","Excel"],
        "exercices_types": ["Saisie d'un mois","Bilan et CR","Coûts de revient","Déclaration TVA"],
        "quiz_qa": [
            ("Principe de la partie double ?","Tout enregistrement au débit ET au crédit. Total débit = Total crédit."),
            ("Différence bilan et compte de résultat ?","Bilan : photo du patrimoine. CR : film des opérations sur une période."),
            ("Fonctionnement de la TVA ?","TVA collectée - TVA déductible = TVA à payer à l'État."),
            ("Qu'est-ce que l'amortissement ?","Perte de valeur d'une immobilisation dans le temps. Charge non décaissée."),
            ("Qu'est-ce que le BFR ?","Besoin en Fonds de Roulement = Actif circulant - Dettes circulantes."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Plan comptable, débit/crédit, premières écritures"),
            ("Jour 2","Achats, ventes, banque, caisse"),
            ("Jour 3","TVA : collectée, déductible, déclaration"),
            ("Jour 4","Bilan et compte de résultat"),
            ("Jour 5","Amortissements, provisions, régularisations"),
            ("Jour 6","Comptabilité analytique, coûts, marges"),
            ("Jour 7","Révision complète : liasse fiscale"),
        ],
    },
    "ressources humaines": {
        "domaine": "Management & RH", "icone": "👥",
        "description": "Recrutement, formation, paie, droit du travail, GPEC.",
        "prerequis": "Aucun prérequis",
        "debouches": ["RH Généraliste","Responsable Recrutement","DRH"],
        "chapitres_titres": ["Recrutement et onboarding","Droit du travail","Formation et GPEC","Paie et marque employeur"],
        "competences": ["Mener un recrutement","Appliquer le droit","Construire un plan de formation","Gérer la paie"],
        "outils": ["SIRH (SAP, Workday)","LinkedIn Recruiter","ATS","Silae"],
        "exercices_types": ["Fiche de poste et grille","Contrat CDI","Plan de développement","Tableau de bord RH"],
        "quiz_qa": [
            ("Différence CDI, CDD et intérim ?","CDI : sans terme fixe. CDD : durée limitée max 18 mois. Intérim : via agence."),
            ("Qu'est-ce que le CPF ?","Compte Personnel de Formation : 500€/an, max 5000€."),
            ("Qu'est-ce que la GPEC ?","Gestion Prévisionnelle des Emplois et Compétences. Obligatoire > 300 salariés."),
            ("Qu'est-ce que le CSE ?","Comité Social et Économique : obligatoire dès 11 salariés."),
            ("Taux d'absentéisme ?","(Nb jours absents / Nb jours théoriques) × 100. Benchmark : 3-5%."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Rôle RH, organisation, indicateurs"),
            ("Jour 2","Recrutement : sourcing, entretien, décision"),
            ("Jour 3","Contrats, droit du travail, intégration"),
            ("Jour 4","Formation : plan, financement, évaluation"),
            ("Jour 5","Paie : éléments, déclarations, avantages"),
            ("Jour 6","Relations sociales, conflits, discipline"),
            ("Jour 7","Plan RH annuel complet"),
        ],
    },
    "anglais": {
        "domaine": "Langues", "icone": "🇬🇧",
        "description": "Anglais professionnel : emails, réunions, présentations, TOEIC/TOEFL.",
        "prerequis": "Niveau A2-B1",
        "debouches": ["Tout professionnel international","Préparation TOEIC/TOEFL"],
        "chapitres_titres": ["Business Communication","Meetings & Negotiations","Small Talk et entretiens","TOEIC/TOEFL"],
        "competences": ["Écrire des emails efficaces","Animer des réunions","Négocier en anglais","TOEIC 785+"],
        "outils": ["Anki","Grammarly","BBC Learning English","ELSA Speak"],
        "exercices_types": ["5 types d'emails","Simulation réunion","Présentation 5 min","Test TOEIC blanc"],
        "quiz_qa": [
            ("Différence Present Perfect et Simple Past ?","Simple Past : moment précis passé. Present Perfect : lien avec le présent."),
            ("Comment commencer un email formel ?","Dear Mr/Ms [Name] ou Dear Sir/Madam."),
            ("Interrompre poliment ?","'Sorry to interrupt, but...' / 'If I may add...'"),
            ("Exprimer le désaccord ?","'I see your point, however...' / 'With all due respect...'"),
            ("Score TOEIC niveaux ?","785+ : C1. 945+ : C2. 550+ : B2."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Grammaire : tenses, modal verbs, conditionals"),
            ("Jour 2","Business writing : emails, memos, rapports"),
            ("Jour 3","Meetings : langage, phrases, prendre la parole"),
            ("Jour 4","Présentations : structure, slides, delivery"),
            ("Jour 5","Négociation, small talk, networking"),
            ("Jour 6","TOEIC/TOEFL : stratégies Listening + Reading"),
            ("Jour 7","Simulation entretien + test blanc TOEIC"),
        ],
    },
    "ux/ui design": {
        "domaine": "Design", "icone": "🎨",
        "description": "UX Research, wireframes, Figma, design system, tests utilisateurs.",
        "prerequis": "Curiosité créative",
        "debouches": ["UX Designer","UI Designer","Product Designer"],
        "chapitres_titres": ["UX Research et personas","UI Design visuel","Prototypage Figma","Tests et design system"],
        "competences": ["Mener une recherche utilisateur","Créer des maquettes Figma","Construire un design system","Tester et itérer"],
        "outils": ["Figma","FigJam","Maze","Hotjar","Notion"],
        "exercices_types": ["Audit UX","Wireframes low-fi","Maquette hi-fi Figma","Test 5 utilisateurs"],
        "quiz_qa": [
            ("Différence UX et UI ?","UX : expérience globale, fonctionnalité. UI : apparence visuelle, couleurs."),
            ("Qu'est-ce que le Design Thinking ?","Empathize → Define → Ideate → Prototype → Test. Itératif, centré utilisateur."),
            ("Qu'est-ce qu'un wireframe ?","Maquette basse fidélité. Structure sans design visuel."),
            ("Qu'est-ce qu'un design system ?","Bibliothèque de composants réutilisables avec règles d'utilisation."),
            ("Contraste minimum WCAG AA ?","4.5:1 pour texte normal. 3:1 pour texte large (18pt+)."),
        ],
        "plan_jours_texte": [
            ("Jour 1","UX Research : interviews, personas, user journey"),
            ("Jour 2","Architecture info, sitemap, flux utilisateur"),
            ("Jour 3","UI Design : couleurs, typographie, grilles"),
            ("Jour 4","Figma : composants, auto-layout, design system"),
            ("Jour 5","Prototypage interactif, micro-interactions"),
            ("Jour 6","Tests utilisateurs : planning, sessions, itération"),
            ("Jour 7","App mobile complète de A à Z"),
        ],
    },
    "mathématiques": {
        "domaine": "Sciences", "icone": "🔢",
        "description": "Algèbre linéaire, analyse, statistiques, probabilités et maths pour l'IA.",
        "prerequis": "Lycée ou équivalent",
        "debouches": ["Data Scientist","Ingénieur","Chercheur"],
        "chapitres_titres": ["Algèbre linéaire","Analyse et dérivées","Probabilités","Maths pour l'IA"],
        "competences": ["Manipuler matrices et vecteurs","Dérivées et intégrales","Probabilités et distributions","Appliquer les maths à l'IA"],
        "outils": ["Python (NumPy, SciPy)","Wolfram Alpha","GeoGebra","Jupyter"],
        "exercices_types": ["Système d'équations linéaires","Gradient et optimisation","Test d'hypothèse","Régression from scratch"],
        "quiz_qa": [
            ("Qu'est-ce qu'une matrice transposée ?","Échange lignes et colonnes. Si A est (m×n), A^T est (n×m)."),
            ("Différence dérivée et intégrale ?","Dérivée : taux de variation instantané. Intégrale : accumulation, aire sous la courbe."),
            ("Qu'est-ce que le gradient ?","Vecteur des dérivées partielles. Pointe vers la montée maximale."),
            ("Différence corrélation et causalité ?","Corrélation : variables varient ensemble. Causalité : l'une provoque l'autre."),
            ("Qu'est-ce que la p-value ?","Proba d'observer un résultat aussi extrême si H0 est vraie. Si p<0.05, on rejette H0."),
        ],
        "plan_jours_texte": [
            ("Jour 1","Algèbre linéaire : vecteurs, matrices, systèmes"),
            ("Jour 2","Valeurs propres, SVD, décompositions"),
            ("Jour 3","Analyse : dérivées, règles de différentiation"),
            ("Jour 4","Intégrales, équations différentielles"),
            ("Jour 5","Probabilités : distributions, espérance, variance"),
            ("Jour 6","Statistiques : tests, régression"),
            ("Jour 7","Maths pour l'IA : optimisation avec NumPy"),
        ],
    },
    "finance": {
        "domaine": "Finance & Économie", "icone": "💹",
        "description": "Finance d'entreprise, marchés financiers, évaluation, gestion de portefeuille.",
        "prerequis": "Notions de comptabilité",
        "debouches": ["Analyste Financier","Gestionnaire de Portefeuille","Contrôleur Financier"],
        "chapitres_titres": ["Diagnostic financier","VAN et TRI","Marchés financiers","Gestion de portefeuille"],
        "competences": ["Analyser les états financiers","Évaluer des projets","Comprendre les marchés","Gérer un portefeuille"],
        "outils": ["Excel (fonctions financières)","Bloomberg","Python (yfinance)"],
        "exercices_types": ["Diagnostic financier","Business plan 3 ans","VAN/TRI investissement","Portefeuille optimisé"],
        "quiz_qa": [
            ("Qu'est-ce que la VAN ?","Valeur Actuelle Nette : flux actualisés - investissement. VAN > 0 : projet créateur de valeur."),
            ("Différence actions et obligations ?","Action : propriété, dividendes variables. Obligation : dette, coupon fixe."),
            ("Qu'est-ce que le WACC ?","Coût moyen pondéré du capital. Taux d'actualisation pour évaluer une entreprise."),
            ("Qu'est-ce que le bêta ?","Sensibilité d'un actif aux mouvements du marché. Bêta=1 : suit le marché."),
            ("Qu'est-ce que le ROE ?","Return on Equity : résultat net / capitaux propres."),
        ],
        "plan_jours_texte": [
            ("Jour 1","États financiers, ratios, diagnostic"),
            ("Jour 2","Valeur temps de l'argent, actualisation"),
            ("Jour 3","VAN, TRI, payback, analyse sensibilité"),
            ("Jour 4","Marchés : actions, obligations, dérivés"),
            ("Jour 5","Risque et rentabilité : CAPM, bêta"),
            ("Jour 6","Gestion de portefeuille, diversification"),
            ("Jour 7","Valorisation complète d'une entreprise"),
        ],
    },
}


# ==============================================================================
# BASE DE RESSOURCES RÉELLES PAR SUJET
# ==============================================================================
RESSOURCES_REELLES = {
    "python": {
        "youtube": [
            ("Corey Schafer — Python complet", "https://www.youtube.com/playlist?list=PL-osiE80TeTt2d9bfVyTiXJA-UTHn6WwU"),
            ("Tech With Tim — Python débutant", "https://www.youtube.com/playlist?list=PLzMcBGfZo4-mFu00qxl0a67RhjjZj3jXm"),
            ("CS Dojo — Python pour débutants", "https://www.youtube.com/playlist?list=PLBZBJbE_rGRWeh5mIBhD-hhDwSEDxogDg"),
            ("CS50P — Harvard Python (EN)", "https://www.youtube.com/playlist?list=PLhQjrBD2T382_R182iC2gNZI9HzWFMC_8"),
        ],
        "docs": [
            ("Documentation officielle Python FR", "https://docs.python.org/fr/3/"),
            ("Real Python — Tutoriels avancés", "https://realpython.com/"),
            ("Automate the Boring Stuff (gratuit)", "https://automatetheboringstuff.com/"),
        ],
        "github": [
            ("TheAlgorithms/Python — Algorithmes", "https://github.com/TheAlgorithms/Python"),
            ("vinta/awesome-python", "https://github.com/vinta/awesome-python"),
            ("donnemartin/interactive-coding-challenges", "https://github.com/donnemartin/interactive-coding-challenges"),
        ],
        "cours": [
            ("CS50P — Harvard (GRATUIT)", "https://cs50.harvard.edu/python/"),
            ("Kaggle Python — Gratuit", "https://www.kaggle.com/learn/python"),
            ("exercism.io — Exercices Python", "https://exercism.org/tracks/python"),
            ("OpenClassrooms — Python débutant", "https://openclassrooms.com/fr/courses/7168871-apprenez-les-bases-du-langage-python"),
        ],
        "livres": [
            ("Python Crash Course — Eric Matthes", "https://www.amazon.fr/Python-Crash-Course-2nd-Edition/dp/1593279280"),
            ("Fluent Python — Luciano Ramalho", "https://www.amazon.fr/Fluent-Python-Luciano-Ramalho/dp/1491946008"),
            ("Automate the Boring Stuff (PDF gratuit)", "https://automatetheboringstuff.com/"),
        ],
        "pratique": [
            ("LeetCode — Challenges Python", "https://leetcode.com/problemset/"),
            ("HackerRank Python", "https://www.hackerrank.com/domains/python"),
            ("Codecademy Python", "https://www.codecademy.com/learn/learn-python-3"),
        ],
    },
    "django": {
        "youtube": [
            ("Dennis Ivy — Django complet", "https://www.youtube.com/playlist?list=PL-51WBLyFTg2vW-_6XBoUpE7vpmoR3ztO"),
            ("Traversy Media — Django Crash Course", "https://www.youtube.com/watch?v=e1IyzVyrLSU"),
            ("Corey Schafer — Django", "https://www.youtube.com/playlist?list=PL-osiE80TeTtoQCKZ03TU5NvkT-Rf0o7c"),
            ("Tech With Tim — Django REST API", "https://www.youtube.com/playlist?list=PLzMcBGfZo4-kQkZp-j9PsuVB0C_aFbbaD"),
        ],
        "docs": [
            ("Documentation officielle Django FR", "https://docs.djangoproject.com/fr/"),
            ("Django Girls Tutorial (français)", "https://tutorial.djangogirls.org/fr/"),
            ("Django REST Framework", "https://www.django-rest-framework.org/"),
            ("Simple is Better Than Complex — Blog", "https://simpleisbetterthancomplex.com/"),
        ],
        "github": [
            ("django/django — Code source officiel", "https://github.com/django/django"),
            ("wsvincent/awesome-django", "https://github.com/wsvincent/awesome-django"),
            ("HackSoftware/Django-Styleguide — Bonnes pratiques", "https://github.com/HackSoftware/Django-Styleguide"),
            ("encode/django-rest-framework", "https://github.com/encode/django-rest-framework"),
        ],
        "cours": [
            ("Django for Beginners (gratuit en ligne)", "https://djangoforbeginners.com/"),
            ("testdriven.io — Django avancé", "https://testdriven.io/blog/django/"),
            ("OpenClassrooms — Django", "https://openclassrooms.com/fr/courses/7172076-debutez-avec-le-framework-django"),
        ],
        "livres": [
            ("Django for Beginners — W.S. Vincent", "https://www.amazon.fr/Django-Beginners-Build-websites-Python/dp/1735467200"),
            ("Two Scoops of Django — Audrey Roy", "https://www.feldroy.com/books/two-scoops-of-django-3-x"),
        ],
        "pratique": [
            ("Django Exercices — w3resource", "https://www.w3resource.com/django/"),
            ("Awesome Django Projects — GitHub", "https://github.com/topics/django"),
        ],
    },
    "machine learning": {
        "youtube": [
            ("StatQuest — ML expliqué visuellement", "https://www.youtube.com/c/joshstarmer"),
            ("3Blue1Brown — Réseaux de neurones", "https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi"),
            ("Sentdex — ML Python", "https://www.youtube.com/playlist?list=PLQVvvaa0QuDfKTOs3Keq_kaG2P55YRn5v"),
            ("Andrej Karpathy — Neural Nets Zero to Hero", "https://www.youtube.com/playlist?list=PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ"),
        ],
        "docs": [
            ("scikit-learn Documentation", "https://scikit-learn.org/stable/user_guide.html"),
            ("Google ML Crash Course (gratuit)", "https://developers.google.com/machine-learning/crash-course"),
            ("Kaggle Learn — ML gratuit", "https://www.kaggle.com/learn/intro-to-machine-learning"),
        ],
        "github": [
            ("scikit-learn/scikit-learn", "https://github.com/scikit-learn/scikit-learn"),
            ("ageron/handson-ml3 — Livre Géron (notebooks)", "https://github.com/ageron/handson-ml3"),
            ("aladdinpersson/Machine-Learning-Collection", "https://github.com/aladdinpersson/Machine-Learning-Collection"),
            ("jakevdp/PythonDataScienceHandbook", "https://github.com/jakevdp/PythonDataScienceHandbook"),
        ],
        "cours": [
            ("fast.ai — ML pratique (GRATUIT)", "https://www.fast.ai/"),
            ("Coursera — ML Andrew Ng (Classique)", "https://www.coursera.org/learn/machine-learning"),
            ("Made With ML — Goku Mohandas", "https://madewithml.com/"),
        ],
        "livres": [
            ("Hands-On ML — Aurélien Géron (Incontournable)", "https://www.amazon.fr/Hands-Machine-Learning-Scikit-Learn-TensorFlow/dp/1098125975"),
            ("The Hundred-Page ML Book — Burkov", "https://themlbook.com/"),
            ("Pattern Recognition — Bishop (PDF gratuit)", "https://www.microsoft.com/en-us/research/uploads/prod/2006/01/Bishop-Pattern-Recognition-and-Machine-Learning-2006.pdf"),
        ],
        "pratique": [
            ("Kaggle Competitions", "https://www.kaggle.com/competitions"),
            ("Papers With Code", "https://paperswithcode.com/"),
            ("ML From Scratch (GitHub)", "https://github.com/eriklindernoren/ML-From-Scratch"),
        ],
    },
    "deep learning": {
        "youtube": [
            ("Andrej Karpathy — Neural Nets Zero to Hero", "https://www.youtube.com/playlist?list=PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ"),
            ("3Blue1Brown — Réseaux de neurones", "https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi"),
            ("Yannic Kilcher — Papers expliqués", "https://www.youtube.com/c/YannicKilcher"),
            ("Hugging Face — Transformers", "https://www.youtube.com/@HuggingFace"),
        ],
        "docs": [
            ("PyTorch Documentation", "https://pytorch.org/docs/stable/index.html"),
            ("Hugging Face Course (gratuit)", "https://huggingface.co/learn/nlp-course/"),
            ("d2l.ai — Dive Into Deep Learning (gratuit)", "https://d2l.ai/"),
        ],
        "github": [
            ("pytorch/pytorch", "https://github.com/pytorch/pytorch"),
            ("huggingface/transformers", "https://github.com/huggingface/transformers"),
            ("karpathy/nanoGPT — GPT minimal", "https://github.com/karpathy/nanoGPT"),
            ("labmlai/annotated_deep_learning_paper_implementations", "https://github.com/labmlai/annotated_deep_learning_paper_implementations"),
        ],
        "cours": [
            ("fast.ai — Practical Deep Learning (GRATUIT)", "https://course.fast.ai/"),
            ("Stanford CS231n — Vision par ordinateur", "https://cs231n.stanford.edu/"),
            ("Stanford CS224N — NLP avec Deep Learning", "https://web.stanford.edu/class/cs224n/"),
        ],
        "livres": [
            ("Deep Learning — Goodfellow, Bengio, Courville (PDF GRATUIT)", "https://www.deeplearningbook.org/"),
            ("Hands-On ML — Aurélien Géron", "https://www.amazon.fr/Hands-Machine-Learning-Scikit-Learn-TensorFlow/dp/1098125975"),
        ],
        "pratique": [
            ("Kaggle — Deep Learning", "https://www.kaggle.com/learn/intro-to-deep-learning"),
            ("Papers With Code — SOTA", "https://paperswithcode.com/sota"),
            ("Weights & Biases — MLOps", "https://wandb.ai/"),
        ],
    },
    "devops": {
        "youtube": [
            ("TechWorld with Nana — DevOps complet", "https://www.youtube.com/@TechWorldwithNana"),
            ("KodeKloud — Kubernetes/Docker", "https://www.youtube.com/@KodeKloud"),
            ("Fireship — DevOps en 100 secondes", "https://www.youtube.com/@Fireship"),
        ],
        "docs": [
            ("Docker Documentation", "https://docs.docker.com/"),
            ("Kubernetes Documentation FR", "https://kubernetes.io/fr/docs/"),
            ("GitHub Actions Documentation FR", "https://docs.github.com/fr/actions"),
            ("Terraform Documentation", "https://developer.hashicorp.com/terraform/docs"),
        ],
        "github": [
            ("docker/compose", "https://github.com/docker/compose"),
            ("kubernetes/kubernetes", "https://github.com/kubernetes/kubernetes"),
            ("hashicorp/terraform", "https://github.com/hashicorp/terraform"),
            ("awesome-devops", "https://github.com/wmariuss/awesome-devops"),
        ],
        "cours": [
            ("Play with Docker (Sandbox gratuit)", "https://labs.play-with-docker.com/"),
            ("Play with Kubernetes (Sandbox gratuit)", "https://labs.play-with-k8s.com/"),
            ("roadmap.sh — DevOps Roadmap", "https://roadmap.sh/devops"),
            ("KodeKloud — K8s Beginners (gratuit)", "https://kodekloud.com/courses/kubernetes-for-the-absolute-beginners-hands-on/"),
        ],
        "livres": [
            ("The DevOps Handbook — Kim, Humble", "https://www.amazon.fr/DevOps-Handbook-Second-World-Class-Organizations/dp/1950508404"),
            ("Kubernetes in Action — Marko Luksa", "https://www.amazon.fr/Kubernetes-Action-Marko-Luksa/dp/1617293725"),
        ],
        "pratique": [
            ("Docker Hub — Images officielles", "https://hub.docker.com/"),
            ("Kubernetes by Example", "https://kubernetesbyexample.com/"),
        ],
    },
    "marketing": {
        "youtube": [
            ("Neil Patel — Marketing digital", "https://www.youtube.com/@neilpatel"),
            ("HubSpot Marketing", "https://www.youtube.com/@HubSpot"),
            ("Ahrefs — SEO & Content", "https://www.youtube.com/@Ahrefscom"),
        ],
        "docs": [
            ("Google Analytics Help", "https://support.google.com/analytics/"),
            ("Semrush Academy — Cours gratuits", "https://www.semrush.com/academy/"),
            ("HubSpot Blog — Marketing", "https://blog.hubspot.com/marketing"),
        ],
        "github": [
            ("awesome-marketing", "https://github.com/marketingtoolslist/awesome-marketing"),
        ],
        "cours": [
            ("Google Digital Garage — GRATUIT", "https://learndigital.withgoogle.com/digitalgarage/"),
            ("HubSpot Academy — Certifications GRATUITES", "https://academy.hubspot.com/"),
            ("Meta Blueprint — Formation GRATUITE", "https://www.facebook.com/business/learn"),
            ("Coursera — Marketing Digital IBM", "https://www.coursera.org/professional-certificates/ibm-digital-marketing"),
        ],
        "livres": [
            ("This Is Marketing — Seth Godin", "https://www.amazon.fr/This-Marketing-Cant-Until-Learn/dp/0525540830"),
            ("Traction — Gabriel Weinberg", "https://www.amazon.fr/Traction-Startup-Achieve-Explosive-Customer/dp/1591848369"),
        ],
        "pratique": [
            ("Google Trends", "https://trends.google.com/"),
            ("Ubersuggest — Mots-clés gratuit", "https://neilpatel.com/fr/ubersuggest/"),
            ("Semrush — Audit SEO gratuit", "https://www.semrush.com/"),
        ],
    },
    "microsoft excel": {
        "youtube": [
            ("Leila Gharani — Excel avancé", "https://www.youtube.com/@LeilaGharani"),
            ("ExcelJet", "https://www.youtube.com/@exceljet"),
            ("Kevin Stratvert — Excel complet", "https://www.youtube.com/@KevinStratvert"),
            ("MrExcel — Bill Jelen", "https://www.youtube.com/@MrExcel"),
        ],
        "docs": [
            ("Microsoft Support Excel FR", "https://support.microsoft.com/fr-fr/excel"),
            ("ExcelJet — 500+ formules", "https://exceljet.net/"),
            ("Chandoo.org — Excel intermédiaire/avancé", "https://chandoo.org/wp/"),
        ],
        "github": [
            ("xlwings — Python + Excel", "https://github.com/xlwings/xlwings"),
            ("openpyxl", "https://github.com/theorchard/openpyxl"),
        ],
        "cours": [
            ("Microsoft Learn — Excel GRATUIT", "https://learn.microsoft.com/fr-fr/training/paths/excel-2019-associate/"),
            ("GCFGlobal — Excel débutant GRATUIT", "https://edu.gcfglobal.org/fr/excel2016/"),
            ("Coursera — Excel Skills", "https://www.coursera.org/specializations/excel"),
        ],
        "livres": [
            ("Excel 2021 Bible — Michael Alexander", "https://www.amazon.fr/Excel-2019-Bible-Michael-Alexander/dp/1119514789"),
        ],
        "pratique": [
            ("Excel Practice Online", "https://excelpracticeonline.com/"),
            ("w3resource Excel Exercises", "https://www.w3resource.com/excel-exercises/"),
        ],
    },
    "ux/ui design": {
        "youtube": [
            ("DesignCourse — UI/UX complet", "https://www.youtube.com/@DesignCourse"),
            ("Figma — Chaîne officielle", "https://www.youtube.com/@Figma"),
            ("AJ&Smart — Design Thinking", "https://www.youtube.com/@AJSmart"),
            ("Flux Academy — Design Web", "https://www.youtube.com/@FluxAcademy"),
        ],
        "docs": [
            ("Figma Documentation", "https://help.figma.com/"),
            ("Material Design — Google", "https://m3.material.io/"),
            ("Human Interface Guidelines — Apple", "https://developer.apple.com/design/human-interface-guidelines/"),
            ("Nielsen Norman Group — UX Research", "https://www.nngroup.com/articles/"),
        ],
        "github": [
            ("awesome-design-systems", "https://github.com/alexpate/awesome-design-systems"),
            ("design-resources-for-developers — Traversy", "https://github.com/bradtraversy/design-resources-for-developers"),
        ],
        "cours": [
            ("Google UX Design Certificate — Coursera", "https://www.coursera.org/professional-certificates/google-ux-design"),
            ("Figma Learn — GRATUIT", "https://www.figma.com/resources/learn-design/"),
            ("Interaction Design Foundation", "https://www.interaction-design.org/"),
        ],
        "livres": [
            ("Don't Make Me Think — Steve Krug", "https://www.amazon.fr/Dont-Make-Me-Think-Usability/dp/0321965515"),
            ("The Design of Everyday Things — Don Norman", "https://www.amazon.fr/Design-Everyday-Things-Revised-Expanded/dp/0465050654"),
        ],
        "pratique": [
            ("Dribbble — Inspiration UI", "https://dribbble.com/"),
            ("Daily UI — Challenges quotidiens", "https://www.dailyui.co/"),
            ("Awwwards — Sites primés", "https://www.awwwards.com/"),
        ],
    },
    "finance": {
        "youtube": [
            ("Aswath Damodaran — Valorisation", "https://www.youtube.com/@AswathDamodaranonValuation"),
            ("The Plain Bagel — Finance expliquée", "https://www.youtube.com/@ThePlainBagel"),
            ("Patrick Boyle — Finance quantitative", "https://www.youtube.com/@PatrickBoyleonFinance"),
        ],
        "docs": [
            ("Investopedia — Encyclopédie finance", "https://www.investopedia.com/"),
            ("Damodaran Online — Cours gratuits", "https://pages.stern.nyu.edu/~adamodar/"),
        ],
        "github": [
            ("ranaroussi/yfinance — Yahoo Finance API", "https://github.com/ranaroussi/yfinance"),
            ("yhilpisch/py4fi — Python for Finance", "https://github.com/yhilpisch/py4fi"),
        ],
        "cours": [
            ("Khan Academy Finance — GRATUIT", "https://www.khanacademy.org/economics-finance-domain/core-finance"),
            ("Coursera — Financial Markets — Yale (R. Shiller)", "https://www.coursera.org/learn/financial-markets-global"),
        ],
        "livres": [
            ("The Intelligent Investor — Benjamin Graham", "https://www.amazon.fr/Intelligent-Investor-Definitive-Investing-Essentials/dp/0060555661"),
            ("Valuation — McKinsey & Company", "https://www.amazon.fr/Valuation-Measuring-Managing-Companies-Finance/dp/1119610885"),
        ],
        "pratique": [
            ("Yahoo Finance", "https://finance.yahoo.com/"),
            ("Kaggle — Finance Datasets", "https://www.kaggle.com/datasets?tags=14101-Finance"),
        ],
    },
    "comptabilité": {
        "youtube": [
            ("Compta Facile — France", "https://www.youtube.com/@comptafacile"),
            ("AccountingStuff — Très clair", "https://www.youtube.com/@AccountingStuff"),
        ],
        "docs": [
            ("Compta-Facile.fr — Cours gratuits", "https://www.compta-facile.com/"),
            ("Plan Comptable Général officiel", "https://www.anc.gouv.fr/index.php/publications/plan-comptable-general"),
        ],
        "github": [
            ("Odoo — ERP open source", "https://github.com/odoo/odoo"),
        ],
        "cours": [
            ("OpenClassrooms — Comptabilité débutant", "https://openclassrooms.com/fr/courses/6331796-decouvrez-les-bases-de-la-comptabilite"),
            ("Khan Academy — Accounting", "https://www.khanacademy.org/economics-finance-domain/core-finance/accounting-and-financial-stateme"),
        ],
        "livres": [
            ("DCG 9 — Comptabilité Approfondie — Dunod", "https://www.amazon.fr/DCG-9-Comptabilité-approfondie/dp/2100841513"),
        ],
        "pratique": [
            ("Pennylane — Compta en ligne", "https://www.pennylane.com/"),
        ],
    },
    "ressources humaines": {
        "youtube": [
            ("SHRM — RH professionnel", "https://www.youtube.com/@SHRMnext"),
            ("Josh Bersin — Future of Work", "https://www.youtube.com/@JoshBersin"),
        ],
        "docs": [
            ("Légifrance — Code du travail", "https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006072050/"),
            ("Service-Public.fr — Droit du travail", "https://www.service-public.fr/particuliers/vosdroits/N19806"),
        ],
        "github": [
            ("Odoo HR Module", "https://github.com/odoo/odoo/tree/16.0/addons/hr"),
        ],
        "cours": [
            ("OpenClassrooms — Gestion RH", "https://openclassrooms.com/fr/courses/5774826-faites-les-bons-choix-en-gestion-des-ressources-humaines"),
            ("Coursera — Human Resource Management", "https://www.coursera.org/specializations/human-resource-management"),
        ],
        "livres": [
            ("GRH — Jean-Marc Le Gall", "https://www.amazon.fr/GRH-Jean-Marc-Gall/dp/2130739806"),
        ],
        "pratique": [
            ("LinkedIn Recruiter", "https://business.linkedin.com/talent-solutions/recruiter"),
        ],
    },
    "anglais": {
        "youtube": [
            ("BBC Learning English", "https://www.youtube.com/@bbclearningenglish"),
            ("English with Lucy", "https://www.youtube.com/@EnglishwithLucy"),
            ("Speak English with Vanessa", "https://www.youtube.com/@SpeakEnglishWithVanessa"),
            ("engVid — Grammaire", "https://www.youtube.com/@engvid"),
        ],
        "docs": [
            ("Cambridge Dictionary", "https://dictionary.cambridge.org/"),
            ("British Council — Learning English", "https://learnenglish.britishcouncil.org/"),
            ("TOEIC Official — ETS", "https://www.ets.org/toeic/"),
        ],
        "github": [
            ("English Learning Resources", "https://github.com/topics/english-learning"),
        ],
        "cours": [
            ("BBC Learning English — GRATUIT", "https://www.bbc.co.uk/learningenglish/"),
            ("Business English Pod", "https://www.businessenglishpod.com/"),
            ("Duolingo English", "https://www.duolingo.com/"),
        ],
        "livres": [
            ("English Grammar in Use — Raymond Murphy", "https://www.amazon.fr/English-Grammar-Use-Raymond-Murphy/dp/1108457657"),
        ],
        "pratique": [
            ("TOEIC Practice Test — ETS", "https://www.ets.org/toeic/test-takers/listening-reading/about/sample-questions/"),
            ("Anki — Flashcards vocabulaire", "https://apps.ankiweb.net/"),
            ("iTalki — Conversation pratique", "https://www.italki.com/"),
        ],
    },
    "project management": {
        "youtube": [
            ("PMI — Project Management Institute", "https://www.youtube.com/@PMInstitute"),
            ("Mike Clayton — Project Management", "https://www.youtube.com/@mikeclayton"),
            ("Atlassian — Jira & Agile", "https://www.youtube.com/@AtlassianSoftware"),
        ],
        "docs": [
            ("Scrum Guide officiel FR (PDF)", "https://scrumguides.org/docs/scrumguide/v2020/2020-Scrum-Guide-French.pdf"),
            ("Atlassian Agile Documentation FR", "https://www.atlassian.com/fr/agile"),
        ],
        "github": [
            ("awesome-agile", "https://github.com/lorabv/awesome-agile"),
        ],
        "cours": [
            ("Google Project Management — Coursera", "https://www.coursera.org/professional-certificates/google-project-management"),
            ("Scrum.org — Free training", "https://www.scrum.org/resources/scrum-training-series"),
            ("OpenClassrooms — Gestion de projet", "https://openclassrooms.com/fr/courses/4296701-gerez-un-projet-de-la-demande-a-la-livraison"),
        ],
        "livres": [
            ("Scrum: Art of Doing Twice Work in Half Time", "https://www.amazon.fr/Scrum-Doing-Twice-Work-Half/dp/038534645X"),
        ],
        "pratique": [
            ("Trello — Kanban gratuit", "https://trello.com/"),
            ("Jira — Scrum Software", "https://www.atlassian.com/fr/software/jira"),
            ("Notion — Wiki & Project", "https://www.notion.so/"),
        ],
    },
    "mathématiques": {
        "youtube": [
            ("3Blue1Brown — Maths visuelles", "https://www.youtube.com/@3blue1brown"),
            ("Khan Academy Maths FR", "https://fr.khanacademy.org/math"),
            ("Numberphile", "https://www.youtube.com/@numberphile"),
            ("StatQuest — Stats visuelles", "https://www.youtube.com/@statquest"),
        ],
        "docs": [
            ("MIT OpenCourseWare — Maths", "https://ocw.mit.edu/courses/mathematics/"),
            ("Wolfram MathWorld", "https://mathworld.wolfram.com/"),
        ],
        "github": [
            ("numpy/numpy", "https://github.com/numpy/numpy"),
            ("sympy/sympy — Maths symboliques", "https://github.com/sympy/sympy"),
        ],
        "cours": [
            ("MIT 18.06 — Algèbre Linéaire — Gilbert Strang", "https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/"),
            ("Coursera — Mathematics for ML", "https://www.coursera.org/specializations/mathematics-machine-learning"),
            ("Khan Academy — Calcul diff.", "https://fr.khanacademy.org/math/calculus-1"),
        ],
        "livres": [
            ("Introduction to Linear Algebra — Strang (GRATUIT online)", "https://math.mit.edu/~gs/linearalgebra/"),
            ("Mathematics for ML — Deisenroth (PDF GRATUIT)", "https://mml-book.github.io/"),
        ],
        "pratique": [
            ("Brilliant.org — Maths interactives", "https://brilliant.org/"),
            ("Wolfram Alpha", "https://www.wolframalpha.com/"),
            ("GeoGebra", "https://www.geogebra.org/"),
        ],
    },
}

def get_ressources_reelles(sujet: str) -> dict:
    """Retourne les ressources réelles pour un sujet donné."""
    s = sujet.lower().strip()
    for key, val in RESSOURCES_REELLES.items():
        if key == s or key in s or s in key:
            return val
    sujet_url = sujet.replace(" ", "+")
    return {
        "youtube": [(f"YouTube : tutoriels {sujet}", f"https://www.youtube.com/results?search_query={sujet_url}+tutorial+francais")],
        "docs": [(f"Documentation officielle", f"https://www.google.com/search?q={sujet_url}+documentation+officielle")],
        "github": [(f"GitHub : {sujet}", f"https://github.com/search?q={sujet_url}&type=repositories")],
        "cours": [
            (f"Coursera : {sujet}", f"https://www.coursera.org/search?query={sujet_url}"),
            (f"OpenClassrooms : {sujet}", f"https://openclassrooms.com/fr/search?q={sujet_url}"),
            (f"edX : {sujet}", f"https://www.edx.org/search?q={sujet_url}"),
        ],
        "livres": [(f"Livres Amazon : {sujet}", f"https://www.amazon.fr/s?k={sujet_url}+formation")],
        "pratique": [(f"Exercices pratiques", f"https://www.google.com/search?q={sujet_url}+exercices+pratiques")],
    }


# Charger les formations depuis les fichiers JSON
# (remplace data_formations.py qui a été supprimé)
try:
    from load_formations_json import get_sujets_data_from_json
    
    print("[INFO] Chargement des formations depuis data/00_raw/formations_ia/...")
    formations_from_json = get_sujets_data_from_json()
    
    # Ajoute les formations JSON à SUJETS_DATA
    SUJETS_DATA.update(formations_from_json)
    
    print(f"[OK] {len(formations_from_json)} formations chargées depuis JSON")
except Exception as e:
    print(f"[WARNING] Erreur chargement formations JSON: {e}")
    #     DOMAINES_ETENDUS[_k].update({
    #         "chapitres_titres": [ch["titre"] for ch in _v["chapitres"]],
    #         "competences": [ch["objectifs"][0] if ch.get("objectifs") else "" for ch in _v["chapitres"]],
    #     })
# Ajouter TOUS les nouveaux domaines (ecommerce, js, sql, data science, cybersec)
# for _k, _v in DOMAINES_EXTRA.items():
#     SUJETS_DATA[_k] = _v
# Ajouter les langues (arabe, français, etc.)
# for _k, _v in DOMAINES_LANGUES.items():
#     SUJETS_DATA[_k] = _v
# ALIAS.update(ALIAS_LANGUES)
# Ajouter mathématiques avec vrai contenu
# SUJETS_DATA["mathématiques"] = MATH_DATA
# SUJETS_DATA["maths"] = MATH_DATA
# SUJETS_DATA["math"] = MATH_DATA
# Appliquer tous les alias manquants
# ALIAS.update(ALIAS_FIXES)
# Mapping direct pour "math", "maths" etc.
# for _math_key in ["math", "maths", "mathématique", "mathématiques",
#                    "algèbre", "statistiques", "stats", "calcul", "géométrie", "probabilités"]:
#     if _math_key not in SUJETS_DATA:
#         SUJETS_DATA[_math_key] = MATH_DATA
    ALIAS[_math_key] = "mathématiques"


# ── Résolution de sujets ───────────────────────────────────────────────────────
def _resoudre_sujet(sl):
    sl = sl.lower().strip()
    if sl in SUJETS_DATA: return "sujets", sl
    if sl in DOMAINES_ETENDUS: return "domaines", sl
    for alias, cle in ALIAS.items():
        if alias in sl:
            if cle in SUJETS_DATA: return "sujets", cle
            if cle in DOMAINES_ETENDUS: return "domaines", cle
    for cle in SUJETS_DATA:
        if cle in sl: return "sujets", cle
    for cle in DOMAINES_ETENDUS:
        if cle in sl: return "domaines", cle
    return None, None

def get_ressources(sujet):
    return {k: v.format(s=sujet.replace(" ","+")) for k, v in RESSOURCES.items()}
def _sanitize_data(data):
    if not data or not isinstance(data, dict): return data
    for ch in data.get("chapitres", []):
        if "sections" in ch:
            new_secs = []
            for j, s in enumerate(ch["sections"], 1):
                if isinstance(s, dict):
                    new_secs.append(s)
                elif isinstance(s, (list, tuple)):
                    titre = s[0] if len(s) > 0 else f"Section {j}"
                    contenu = s[1] if len(s) > 1 else ""
                    new_secs.append({"titre": titre, "contenu": contenu})
                else:
                    new_secs.append({"titre": f"Section {j}", "contenu": str(s)})
            ch["sections"] = new_secs
    return data

def construire_data_domaine(sujet, niveau, duree, d):
    chapitres = []
    for idx, titre in enumerate(d["chapitres_titres"]):
        comp  = d["competences"][idx] if idx < len(d["competences"]) else ""
        outil = d["outils"][idx] if idx < len(d["outils"]) else d["outils"][0] if d["outils"] else sujet
        ex_t  = d["exercices_types"][idx] if idx < len(d.get("exercices_types",[])) else f"Exercice {idx+1}"
        chapitres.append({
            "titre": titre,
            "sections": [
                (f"Introduction : {titre}",
                 f"Ce chapitre couvre : {titre}. Objectif : {comp}. Prérequis : {d['prerequis']}.",
                 f"# {sujet} — {titre}\n# Outil : {outil}\n# Objectif : {comp}"),
                ("Concepts clés et bonnes pratiques",
                 f"Fondamentaux de {titre.lower()} dans le domaine {d['domaine']}.",
                 f"# 1. Comprendre la théorie\n# 2. Appliquer les bonnes pratiques\n# Outils : {', '.join(d['outils'][:3])}"),
            ],
            "exercices": [{
                "titre": ex_t,
                "difficulte": ["Débutant","Intermédiaire","Avancé","Expert"][min(idx,3)],
                "duree": ["45 min","90 min","2h","3h"][min(idx,3)],
                "enonce": f"1. Préparer l'environnement ({outil})\n2. Implémenter la fonctionnalité\n3. Tester\n4. Documenter",
                "solution": f"# Solution — {ex_t}\n# Setup {outil}\n# Implémentation\n# Tests",
            }],
            "erreurs": [f"Ne pas lire la doc de {outil}", f"Sauter les fondamentaux de {titre.lower()}"],
            "objectifs": [comp, f"Maîtriser {outil}"],
            "concepts_cles": [outil] + d["outils"][1:3],
        })
    plan = [(j[0], j[1], []) for j in d.get("plan_jours_texte",[]) if isinstance(j,tuple) and len(j)>=2]
    return {
        "titre": f"{sujet.upper()} — Formation Complète",
        "description": d["description"],
        "chapitres": chapitres,
        "quiz": list(d.get("quiz_qa",[])),
        "plan_jours": plan[:min(len(plan),duree)],
    }

def generer_data_generique(sujet, niveau, duree):
    """Génère une formation avec exercices corrigés et explications détaillées.
    Charge d'abord depuis les fichiers JSON riches, sinon génère du contenu structuré."""
    
    # ===== Étape 1: Chercher dans les fichiers JSON de formations =====
    import re as _re
    formations_dir = Path("data/dataset_skillflow/formations_json")
    if formations_dir.exists():
        sujet_norm = sujet.lower().strip()
        sujet_slug = _re.sub(r'[^a-z0-9]+', '_', sujet_norm).strip('_')
        
        for json_file in formations_dir.rglob("*.json"):
            try:
                filename = json_file.stem.lower()
                # Correspondance par nom de fichier ou cle
                if sujet_slug in filename or sujet_norm.replace(' ', '_') in filename:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    if isinstance(data, dict) and data.get('chapitres'):
                        # Adapter au format attendu par generer_data_generique
                        chapitres = []
                        for ch in data.get('chapitres', []):
                            chapitre = {
                                "titre": ch.get("titre", ""),
                                "sections": ch.get("sections", []),
                                "quiz": ch.get("quiz", []),
                                "exercices": [ch.get("exercice", {})] if ch.get("exercice") else [],
                                "erreurs_frequentes": [],
                                "objectifs": [],
                                "concepts_cles": [],
                                "resume": ch.get("introduction", "")
                            }
                            chapitres.append(chapitre)
                        
                        quiz_global = data.get("quiz_global", [])
                        
                        plan_jours = []
                        for j in range(1, min(duree + 1, len(chapitres) + 1)):
                            plan_jours.append({
                                "jour": j,
                                "theme": f"Jour {j} — {chapitres[j-1]['titre'] if j <= len(chapitres) else 'Révision'}",
                                "activites": [f"• Étudier: {chapitres[j-1]['titre']}" if j <= len(chapitres) else "• Révision générale"],
                                "duree_heures": 4
                            })
                        
                        return {
                            "titre": data.get("sujet", f"{sujet.upper()} — Formation Complète ({niveau})"),
                            "description": data.get("description", f"Formation sur {sujet}"),
                            "chapitres": chapitres,
                            "quiz": quiz_global,
                            "plan_jours": plan_jours,
                            "ressources": data.get("ressources", []),
                            "stats": {
                                "nb_chapitres": len(chapitres),
                                "nb_exercices": sum(len(ch.get("exercices", [])) for ch in chapitres),
                                "nb_quiz": len(quiz_global),
                                "duree_totale": f"{duree} jours"
                            },
                            "source": "formations_json"
                        }
            except Exception:
                continue
    
    # ===== Étape 2: Fallback — génération structurée =====
    chapitres = []
    
    # Mapping difficulté
    difficultes = ["Débutant", "Intermédiaire", "Avancé", "Expert"]
    
    for i in range(1, min(5, duree+1)):
        exercices_chapitre = []
        for j in range(1, 3):  # 2 exercices par chapitre
            diff = difficultes[(i + j) % len(difficultes)]
            exercices_chapitre.append({
                "titre": f"Exercice {i}.{j} — {sujet}",
                "difficulte": diff,
                "duree": f"{15 + 15*j} min",
                "enonce": f"Appliquez les concepts du chapitre {i} sur {sujet}.\n\nInstructions:\n• Lisez attentivement\n• Analysez le problème\n• Proposez une solution\n• Vérifiez votre réponse",
                "solution": f"# ✅ Solution Chapitre {i}.{j}\n\n## Approche:\n1. Comprendre les données\n2. Implémenter la logique\n3. Tester\n\n## Code:\nresult = solve_{sujet.lower()}_{i}()\nprint(f'Résultat: {{result}}')\n\n## Explication:\nCette solution applique les principes appris au chapitre {i}.",
                "criteres": [
                    "✓ Code fonctionnel",
                    "✓ Logique correcte",
                    "✓ Gestion des erreurs",
                    "✓ Performance acceptable"
                ]
            })
        
        chapitres.append({
            "titre": f"Chapitre {i} — {sujet}",
            "sections": [
                {
                    "titre": f"Introduction & Fondamentaux",
                    "contenu": f"Ce chapitre explore les fondamentaux du {sujet}.\n\n**Concepts clés:**\n• Notion 1: Définition et usage\n• Notion 2: Principes fondamentaux\n• Notion 3: Cas d'usage courants\n\n**Objectifs pédagogiques:**\n- Comprendre les concepts de base\n- Maîtriser la terminologie\n- Reconnaître les patterns courants",
                    "points_cles": [
                        f"Le {sujet} est fondamental en {niveau}",
                        "Comprendre le contexte d'utilisation",
                        "Mémoriser les concepts clés"
                    ],
                    "source": "Formation SkillFlow"
                },
                {
                    "titre": f"Pratique & Cas d'Usage",
                    "contenu": f"Application pratique des concepts du chapitre {i}.\n\n**Cas d'usage réels:**\n1. Cas simple: Introduction\n2. Cas intermédiaire: Combinaison\n3. Cas avancé: Optimisation\n\n**Démonstration:**\nExemple concret du {sujet} en action",
                    "points_cles": [
                        "Application directe des concepts",
                        "Résolution de problèmes réels",
                        "Bonnes pratiques"
                    ],
                    "source": "Formation SkillFlow"
                }
            ],
            "exercices": exercices_chapitre,
            "quiz": [
                {
                    "question": f"Qu'est-ce que {sujet} implique pour niveau {niveau} ?",
                    "reponse": f"Le {sujet} pour {niveau} signifie maîtriser les concepts fondamentaux et pouvoir les appliquer dans des cas pratiques réels."
                },
                {
                    "question": f"Nommez 3 cas d'usage du {sujet}",
                    "reponse": f"1. Développement et mise en œuvre de projets\n2. Analyse et résolution de problèmes complexes\n3. Optimisation et amélioration des processus"
                }
            ],
            "erreurs_frequentes": [
                f"❌ Erreur 1: Confondre les concepts fondamentaux → ✓ Solution: Réviser les définitions",
                f"❌ Erreur 2: Ignorer les bonnes pratiques → ✓ Solution: Suivre les patterns éprouvés",
                f"❌ Erreur 3: Ne pas tester suffisamment → ✓ Solution: Validation exhaustive obligatoire"
            ],
            "objectifs": [
                f"Maîtriser les concepts de {sujet}",
                f"Appliquer les principes du chapitre {i}",
                f"Résoudre des problèmes pratiques"
            ],
            "concepts_cles": [sujet, "programmation", "bonnes pratiques", "cas d'usage"],
            "resume": f"Le chapitre {i} couvre les fondamentaux du {sujet} avec des exercices pratiques et des solutions expliquées."
        })
    
    # Quiz global
    quiz_global = [
        {"question": f"Définissez brièvement le {sujet}", 
         "reponse": f"Le {sujet} est un domaine clé qui englobe les concepts fondamentaux, les outils et les méthodologies nécessaires pour résoudre des problèmes dans ce champ disciplinaire."},
        {"question": f"Quels sont les 3 principes clés du {sujet} ?",
         "reponse": f"1. Comprendre les bases théoriques et les fondamentaux\n2. Maîtriser les outils et les techniques pratiques\n3. Appliquer les bonnes pratiques et optimiser les processus"},
        {"question": f"Comment appliquer le {sujet} en {niveau} ?",
         "reponse": f"Pour le niveau {niveau}, on commence par maîtriser les concepts de base, puis on progresse vers des exercices pratiques de complexité croissante, en s'appuyant sur des projets réels et des études de cas."},
    ]
    
    # Plan de formation
    plan_jours = []
    for j in range(1, min(duree+1, 8)):
        theme = ["Fondamentaux", "Approfondissement", "Pratique", "Projets", "Optimisation", "Maîtrise", "Révision"][j-1]
        plan_jours.append({
            "jour": j,
            "theme": f"Jour {j} — {theme}",
            "activites": [f"• Étudier le chapitre {(j-1) % 4 + 1}", "• Faire les exercices", "• Réviser les erreurs fréquentes"],
            "duree_heures": 3 + j
        })
    
    return {
        "titre": f"{sujet.upper()} — Formation Complète ({niveau})",
        "description": f"Formation professionnelle complète sur {sujet}. Niveau: {niveau}. Durée: {duree} jours. Inclus: {len(chapitres)*2} exercices corrigés, {len(quiz_global)} quiz, plan détaillé.",
        "chapitres": chapitres,
        "quiz": quiz_global,
        "plan_jours": plan_jours,
        "stats": {
            "nb_chapitres": len(chapitres),
            "nb_exercices": len(chapitres) * 2,
            "nb_quiz": len(quiz_global),
            "duree_totale": f"{duree} jours"
        }
    }



# ==============================================================================
# UTILITAIRES MODÈLE
# ==============================================================================
def lister_fichiers():
    if not DOSSIER_MODELE.exists(): return []
    return [(f.name, f.stat().st_size/1024/1024)
            for f in sorted(DOSSIER_MODELE.glob("*")) if f.is_file()]

@st.cache_data(show_spinner=False)
def charger_donnees_reelles():
    index = {}
    for nom in ["training_data_new.json","training_data.json"]:
        chemin = DOSSIER_PROCESSED / nom
        if not chemin.exists(): continue
        try:
            with open(chemin, encoding="utf-8") as f: data = json.load(f)
            exemples = data.get("train",data) if isinstance(data,dict) else data
            if not isinstance(exemples, list): continue
            for ex in exemples:
                sujet = re.sub(r"^(formation_|exercices_|qcm_)", "", ex.get("source",""))
                sujet = sujet.replace("_"," ").strip() or "general"
                index.setdefault(sujet,{}).setdefault(ex.get("type",""),[]).append(ex)
            return index
        except: continue
    return index

@st.cache_resource(show_spinner=False)
def charger_modele():
    if not TORCH_OK:
        st.warning("⚠️ PyTorch/Transformers non disponibles. Fonctionnalités IA désactivées.")
        return None, None
    if not DOSSIER_MODELE.exists():
        st.error(f"❌ Dossier modèle introuvable : {DOSSIER_MODELE}")
        return None, None
    try:
        tokenizer = AutoTokenizer.from_pretrained(str(DOSSIER_MODELE))
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        modele = AutoModelForCausalLM.from_pretrained(str(DOSSIER_MODELE))
        modele.eval()
        return tokenizer, modele
    except Exception as e:
        st.error(f"❌ Erreur chargement modèle : {e}")
        return None, None


# ==============================================================================
# STYLES PDF
# ==============================================================================
def get_pdf_styles():
    styles = getSampleStyleSheet()
    s = {}
    def ps(name, **kw):
        return ParagraphStyle(name, parent=styles.get('Normal'), **kw)
    s['titre_page']     = ps('TP',  fontSize=26, textColor=colors.HexColor('#1B2559'), alignment=TA_CENTER, spaceAfter=8)
    s['sous_titre']     = ps('ST',  fontSize=13, textColor=colors.HexColor('#F5A623'), alignment=TA_CENTER, spaceAfter=4)
    s['badge']          = ps('BDG', fontSize=11, textColor=colors.HexColor('#1B2559'),    alignment=TA_CENTER, spaceAfter=20)
    s['chapitre']       = ps('CH',  fontSize=18, textColor=colors.HexColor('#1B2559'),
                              spaceBefore=18, spaceAfter=8, backColor=colors.HexColor('#F4F7FE'),
                              borderPadding=(8,12,8,12))
    s['section']        = ps('SEC', fontSize=13, textColor=colors.HexColor('#F5A623'), spaceBefore=12, spaceAfter=4)
    s['corps']          = ps('CRP', fontSize=10, leading=16, spaceAfter=6)
    s['code']           = ps('COD', fontSize=8,  fontName='Courier', leading=13,
                              backColor=colors.HexColor('#F4F7FE'), textColor=colors.HexColor('#1B2559'),
                              borderPadding=(8,10,8,10), spaceAfter=8)
    s['exercice_titre'] = ps('ET',  fontSize=12, textColor=colors.HexColor('#F5A623'),
                              fontName='Helvetica-Bold', spaceBefore=10, spaceAfter=4)
    s['solution_titre'] = ps('SOL', fontSize=10, textColor=colors.HexColor('#2E7D32'),
                              fontName='Helvetica-Bold', spaceAfter=4)
    s['erreur']         = ps('ERR', fontSize=9,  textColor=colors.HexColor('#C00000'), leftIndent=10, spaceAfter=3)
    s['quiz_q']         = ps('QQ',  fontSize=11, textColor=colors.HexColor('#1B2559'),
                              fontName='Helvetica-Bold', spaceBefore=10, spaceAfter=3)
    s['quiz_r']         = ps('QR',  fontSize=10, textColor=colors.HexColor('#1B2559'), leftIndent=20, spaceAfter=6)
    s['plan_jour']      = ps('PJ',  fontSize=10, leading=16, spaceAfter=4)
    s['objectif']       = ps('OBJ', fontSize=10, textColor=colors.HexColor('#F5A623'), leftIndent=10, spaceAfter=3)
    s['footer']         = ps('FTR', fontSize=8,  textColor=colors.gray, alignment=TA_CENTER)
    return s

def code_to_pdf(code_text, s):
    safe = (code_text.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
            .replace('\n','<br/>').replace('    ','&nbsp;&nbsp;&nbsp;&nbsp;'))
    return Paragraph(safe, s['code'])

def _page_garde(story, sujet, niveau, duree, label, s):
    story += [Spacer(1,3*cm), Paragraph("SKILLFLOW FORMATION IA", s['sous_titre']),
              Spacer(1,.5*cm), Paragraph(sujet.upper(), s['titre_page']),
              Spacer(1,.3*cm), Paragraph(label, s['sous_titre']), Spacer(1,.5*cm),
              Paragraph(f"Niveau {niveau.capitalize()}  •  {duree} jours  •  {datetime.now().strftime('%d/%m/%Y')}", s['badge']),
              HRFlowable(width="100%", thickness=2, color=colors.HexColor('#F5A623')), PageBreak()]

def _footer(story, sujet, s):
    story += [Spacer(1,.5*cm), HRFlowable(width="100%", thickness=.5, color=colors.gray),
              Paragraph(f"Formation {sujet} — SkillFlow Formation IA — {datetime.now().strftime('%d/%m/%Y')}", s['footer'])]

def _build(story, s, sujet):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    _footer(story, sujet, s)
    doc.build(story)
    buf.seek(0)
    return buf


# ==============================================================================
# 5 MODES PDF
# ==============================================================================
def generer_pdf_cours(sujet, niveau, duree, data):
    s = get_pdf_styles(); story = []
    _page_garde(story, sujet, niveau, duree, "📖 COURS COMPLET", s)
    story.append(Paragraph("TABLE DES MATIÈRES", s['chapitre']))
    for i, ch in enumerate(data['chapitres'],1):
        story.append(Paragraph(f"Chapitre {i} — {ch['titre']}", s['plan_jour']))
        for j, section in enumerate(ch.get('sections', []), 1):
            t = section.get('titre', f'Section {j}')
            story.append(Paragraph(f"  {i}.{j}. {t}", s['corps']))
    story.append(PageBreak())
    for i, ch in enumerate(data['chapitres'],1):
        story.append(Paragraph(f"CHAPITRE {i} — {ch['titre']}", s['chapitre']))
        if ch.get('objectifs'):
            story.append(Paragraph("🎯 Objectifs", s['section']))
            for obj in ch['objectifs']: story.append(Paragraph(f"✓ {obj}", s['objectif']))
        if ch.get('concepts_cles'):
            story.append(Paragraph("🔑 Concepts : " + " • ".join(ch['concepts_cles']), s['corps']))
        for j, section in enumerate(ch.get('sections', []), 1):
            titre = section.get('titre', f'Section {j}')
            expl = section.get('contenu', '')
            story.append(Paragraph(f"{i}.{j} — {titre}", s['section']))
            story.append(Paragraph(expl, s['corps']))
        story.append(Paragraph("⚠️ Erreurs fréquentes", s['section']))
        for err in ch.get('erreurs_frequentes',[]): story.append(Paragraph(f"⚠ {err}", s['erreur']))
        story.append(PageBreak())
    return _build(story, s, sujet)

def generer_pdf_exercices(sujet, niveau, data):
    s = get_pdf_styles(); story = []
    _page_garde(story, sujet, niveau, 0, "🏋️ CAHIER D'EXERCICES", s)
    num = 0
    for i, ch in enumerate(data['chapitres'],1):
        story.append(Paragraph(f"CHAPITRE {i} — {ch['titre']}", s['chapitre']))
        for ex in ch.get('exercices',[]):
            num += 1
            diff_color = {'Débutant':'#2E7D32','Intermédiaire':'#F5A623','Avancé':'#C00000','Expert':'#1B2559'}.get(ex.get('difficulte',''),'#1B2559')
            tbl = Table([[f"Exercice {num} — {ex['titre']}", ex.get('difficulte',''), f"⏱ {ex.get('duree','?')}"]],
                        colWidths=[11*cm,3*cm,3*cm])
            tbl.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#F4F7FE')),
                ('FONTNAME',(0,0),(0,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),10),
                ('ALIGN',(1,0),(-1,-1),'CENTER'),('BOX',(0,0),(-1,-1),1.5,colors.HexColor('#F5A623')),
                ('TEXTCOLOR',(1,0),(1,0),colors.HexColor(diff_color)),
            ]))
            story += [tbl, Spacer(1,.3*cm), Paragraph("📋 Énoncé :", s['exercice_titre'])]
            for ligne in ex['enonce'].split('\n'):
                if ligne.strip(): story.append(Paragraph(ligne.strip(), s['corps']))
            story.append(Paragraph("📝 Votre solution :", s['solution_titre']))
            for _ in range(8):
                story += [HRFlowable(width="100%",thickness=.3,color=colors.HexColor('#D8D8D8')), Spacer(1,.4*cm)]
        story.append(PageBreak())
    story.append(Paragraph("CORRIGÉS", s['chapitre']))
    story.append(HRFlowable(width="100%",thickness=2,color=colors.HexColor('#F5A623')))
    num = 0
    for i, ch in enumerate(data['chapitres'],1):
        story.append(Paragraph(f"Chapitre {i} — {ch['titre']}", s['section']))
        for ex in ch.get('exercices',[]):
            num += 1
            story += [Paragraph(f"✅ Corrigé {num} — {ex['titre']}", s['solution_titre']),
                      code_to_pdf(ex['solution'], s), Spacer(1,.4*cm)]
    return _build(story, s, sujet)

def generer_pdf_quiz(sujet, niveau, data):
    s = get_pdf_styles(); story = []
    _page_garde(story, sujet, niveau, 0, f"❓ QUIZ — {len(data.get('quiz', []))} QUESTIONS", s)
    story.append(Paragraph("QUESTIONS", s['chapitre']))
    for k, quiz_item in enumerate(data.get('quiz', []), 1):
        q = quiz_item.get('question', '')
        story.append(Paragraph(f"Q{k}. {q}", s['quiz_q']))
        for _ in range(3):
            story += [HRFlowable(width="100%",thickness=.3,color=colors.HexColor('#D8D8D8')), Spacer(1,.35*cm)]
    story.append(PageBreak())
    story.append(Paragraph("CORRIGÉ DÉTAILLÉ", s['chapitre']))
    for k, quiz_item in enumerate(data.get('quiz', []), 1):
        q = quiz_item.get('question', '')
        r = quiz_item.get('reponse', '')
        story += [Paragraph(f"Q{k}. {q}", s['quiz_q']), Paragraph(f"✅ {r}", s['quiz_r']),
                  HRFlowable(width="60%",thickness=.3,color=colors.HexColor('#e0e0e0'))]
    return _build(story, s, sujet)

def generer_pdf_plan(sujet, niveau, duree, data, ressources):
    s = get_pdf_styles(); story = []
    _page_garde(story, sujet, niveau, duree, "🗓️ PLAN DE FORMATION DÉTAILLÉ", s)
    story.append(Paragraph("VUE D'ENSEMBLE", s['chapitre']))
    story.append(Paragraph(data.get('description',''), s['corps']))
    nb_ex = sum(len(ch.get('exercices',[])) for ch in data['chapitres'])
    tbl = Table([["📚 Chapitres","🏋️ Exercices","❓ Quiz","📅 Durée"],
                 [str(len(data['chapitres'])),str(nb_ex),str(len(data.get('quiz',[]))),f"{duree}j"]], colWidths=[4*cm]*4)
    tbl.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1a1a2e')),('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('ALIGN',(0,0),(-1,-1),'CENTER'),
        ('BACKGROUND',(0,1),(-1,-1),colors.HexColor('#e8eaf6')),
        ('GRID',(0,0),(-1,-1),.5,colors.HexColor('#9fa8da')),
        ('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),
    ]))
    story += [tbl, Spacer(1,.5*cm), Paragraph("PLANNING", s['chapitre'])]
    plan_data = [["Jour","Thème","Compétences"]]
    for j in data.get('plan_jours',[]):
        if isinstance(j, tuple):
            plan_data.append([j[0], j[1] if len(j)>1 else "", " | ".join(j[2]) if len(j)>2 and j[2] else ""])
    tbl_p = Table(plan_data, colWidths=[2.5*cm,8*cm,5.5*cm])
    tbl_p.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#3949ab')),('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),9),
        ('ALIGN',(0,0),(0,-1),'CENTER'),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f4ff')]),
        ('GRID',(0,0),(-1,-1),.5,colors.HexColor('#9fa8da')),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
    ]))
    story += [tbl_p, Spacer(1,.5*cm), PageBreak(), Paragraph("RESSOURCES", s['chapitre'])]
    for k,v in ressources.items(): story.append(Paragraph(f"• {k.capitalize()} : {v}", s['corps']))
    return _build(story, s, sujet)

def generer_pdf_chapitre(sujet, niveau, num, ch):
    s = get_pdf_styles()
    story = [Spacer(1,2*cm), Paragraph(sujet.upper(), s['sous_titre']),
             Paragraph(f"CHAPITRE {num} — {ch['titre']}", s['titre_page']),
             Paragraph(f"Niveau {niveau}  •  {datetime.now().strftime('%d/%m/%Y')}", s['badge']),
             HRFlowable(width="100%",thickness=2,color=colors.HexColor('#F5A623')),
             PageBreak(), Paragraph("COURS", s['chapitre'])]
    for j, section in enumerate(ch.get('sections', []), 1):
        titre = section.get('titre', f'Section {j}')
        expl = section.get('contenu', '')
        story += [Paragraph(f"{num}.{j} — {titre}", s['section']),
                  Paragraph(expl, s['corps'])]
    story += [PageBreak(), Paragraph("EXERCICES", s['chapitre'])]
    for idx,ex in enumerate(ch.get('exercices',[]),1):
        story.append(Paragraph(f"Exercice {idx} — {ex['titre']} [{ex.get('difficulte','')}]", s['exercice_titre']))
        for ligne in ex['enonce'].split('\n'):
            if ligne.strip(): story.append(Paragraph(ligne, s['corps']))
        for _ in range(6):
            story += [HRFlowable(width="100%",thickness=.3,color=colors.HexColor('#D8D8D8')), Spacer(1,.35*cm)]
    story += [PageBreak(), Paragraph("CORRIGÉS", s['chapitre'])]
    for idx,ex in enumerate(ch.get('exercices',[]),1):
        story += [Paragraph(f"✅ {idx} — {ex['titre']}", s['solution_titre'])]
    return _build(story, s, sujet)

def generer_audio_narration(texte):
    """Génère un composant HTML d'audio en base64 (autoplay)"""
    if not _GTTS_OK: return ""
    try:
        from gtts import gTTS
        tts = gTTS(text=texte, lang='fr')
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        b64 = base64.b64encode(fp.read()).decode()
        return f'<audio autoplay src="data:audio/mp3;base64,{b64}">'
    except Exception as e:
        print(f"Erreur Narration: {e}")
        return ""


# ==============================================================================
# AFFICHAGE DES 5 MODES
# ==============================================================================
def afficher_cours_complet(sujet, niveau, duree, data):
    st.markdown(f"## Cours Complet — {sujet.upper()}", unsafe_allow_html=True)
    st.markdown(f"**Niveau :** {niveau} | **Durée :** {duree} jours | **{len(data['chapitres'])} chapitres**")
    st.markdown("---")
    for i, ch in enumerate(data['chapitres'],1):
        with st.expander(f"Chapitre {i} — {ch['titre']}", expanded=(i==1)):
            if ch.get('objectifs'):
                st.markdown("**Objectifs :**", unsafe_allow_html=True)
                for obj in ch['objectifs']: st.markdown(f"  {obj}", unsafe_allow_html=True)
            if ch.get('concepts_cles'):
                st.markdown("**Concepts :** " + " · ".join(ch['concepts_cles']), unsafe_allow_html=True)
            st.markdown("---")
            for j, section in enumerate(ch.get('sections', []), 1):
                titre = section.get('titre', f'Section {j}')
                contenu = section.get('contenu', '')
                points = section.get('points_cles', [])
                st.markdown(f"### {i}.{j} — {titre}")
                st.markdown(contenu)
                if points:
                    st.markdown("**🔑 Points clés:**")
                    for pt in points:
                        st.markdown(f"• {pt}")
            for err in ch.get('erreurs_frequentes',[]): st.warning(f"⚠ {err}")
    pdf = generer_pdf_cours(sujet, niveau, duree, data)
    st.download_button("📥 Cours complet (PDF)", data=pdf,
                       file_name=f"cours_{sujet.lower().replace(' ','_')}.pdf",
                       mime="application/pdf", type="primary")

def afficher_exercices(sujet, niveau, data):
    st.markdown(f"## Exercices Corrigés — {sujet.upper()}", unsafe_allow_html=True)
    total_ex = sum(len(ch.get('exercices',[])) for ch in data['chapitres'])
    st.markdown(f"**{total_ex} exercices au total avec solutions détaillées**")
    
    couleur = {'Débutant':'green','Intermédiaire':'orange','Avancé':'red','Expert':'violet'}
    show_sol = st.toggle("👁️ Afficher les solutions", value=False)
    show_criteria = st.toggle("📋 Afficher les critères", value=True)
    
    num = 0
    for i, ch in enumerate(data['chapitres'],1):
        st.markdown(f"### Chapitre {i} — {ch['titre']}", unsafe_allow_html=True)
        for ex in ch.get('exercices',[]):
            num += 1
            diff = ex.get('difficulte','Débutant')
            
            # Header exercice
            col1, col2, col3 = st.columns([5,1,1])
            col1.markdown(f"**Exercice {num} — {ex['titre']}**")
            col2.markdown(f":{couleur.get(diff,'blue')}[{diff}]")
            col3.markdown(f"⏱ {ex.get('duree','?')}")
            
            # Énoncé avec indice
            st.markdown("**📌 Énoncé:**")
            for ligne in ex['enonce'].split('\n'):
                if ligne.strip(): st.markdown(f"  {ligne}")
            
            # Critères de succès
            if show_criteria and ex.get('criteres'):
                with st.expander("✅ Critères de succès"):
                    for critere in ex['criteres']:
                        st.markdown(f"  {critere}")
            
            # Solution détaillée
            if show_sol:
                with st.expander("🔓 Solution détaillée"):
                    st.code(ex['solution'], language="python")
                    if ex.get('criteres'):
                        st.markdown("**Pourquoi cette solution:**")
                        st.markdown("  • Elle respecte tous les critères de succès")
                        st.markdown("  • Elle utilise les bonnes pratiques du chapitre")
                        st.markdown("  • Elle est optimisée et lisible")
            
            st.markdown("---")
    
    # Afficher les erreurs fréquentes du chapitre
    st.markdown("### ⚠️ Erreurs Fréquentes à Éviter")
    for i, ch in enumerate(data['chapitres'],1):
        if ch.get('erreurs_frequentes'):
            with st.expander(f"Chapitre {i} — Erreurs courantes"):
                for err in ch['erreurs_frequentes']:
                    st.markdown(f"  {err}")
    
    pdf = generer_pdf_exercices(sujet, niveau, data)
    st.download_button("📥 Cahier d'exercices (PDF)", data=pdf,
                       file_name=f"exercices_{sujet.lower().replace(' ','_')}.pdf",
                       mime="application/pdf", type="primary")

def afficher_quiz(sujet, niveau, data):
    st.markdown(f"## Quiz — {sujet.upper()}", unsafe_allow_html=True)
    quiz_list = data.get('quiz', [])
    st.markdown(f"**{len(quiz_list)} questions** | Score minimum : **{max(1, len(quiz_list)-2)}/{len(quiz_list)}**")
    mode = st.radio("Mode :", ["Révision", "Évaluation"], horizontal=True)
    for k, quiz_item in enumerate(quiz_list, 1):
        q = quiz_item.get('question', '') if isinstance(quiz_item, dict) else quiz_item[0]
        r = quiz_item.get('reponse', '') if isinstance(quiz_item, dict) else quiz_item[1]
        st.markdown(f"**Q{k}. {q}**")
        if mode == "📝 Révision":
            st.success(f"✅ {r}")
        else:
            if st.button(f"Révéler Q{k}", key=f"quiz_{k}"): st.success(f"✅ {r}")
        st.markdown("---")
    pdf = generer_pdf_quiz(sujet, niveau, data)
    st.download_button("📥 Quiz (PDF)", data=pdf,
                       file_name=f"quiz_{sujet.lower().replace(' ','_')}.pdf",
                       mime="application/pdf", type="primary")

def afficher_plan(sujet, niveau, duree, data, ressources):
    st.markdown(f"## Plan Détaillé — {sujet.upper()}", unsafe_allow_html=True)
    nb_ex = sum(len(ch.get('exercices',[])) for ch in data['chapitres'])
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Chapitres", len(data['chapitres']))
    col2.metric("Exercices", nb_ex)
    col3.metric("Quiz", len(data.get('quiz',[])))
    col4.metric("📅 Durée", f"{duree} j")
    
    st.markdown("### 📅 Planning Détaillé")
    for jour_data in data.get('plan_jours', []):
        if isinstance(jour_data, dict):
            jour = jour_data.get('jour', '?')
            theme = jour_data.get('theme', '')
            activites = jour_data.get('activites', [])
            duree_h = jour_data.get('duree_heures', 3)
        else:  # Format tuple legacy
            jour = jour_data[0] if len(jour_data) > 0 else '?'
            theme = jour_data[1] if len(jour_data) > 1 else ''
            activites = jour_data[2] if len(jour_data) > 2 else []
            duree_h = 3
        
        with st.expander(f"📅 {theme} — ⏱ {duree_h}h"):
            for act in activites:
                st.markdown(f"  {act}")
        st.markdown("")
    
    st.markdown("### 🔗 Ressources Recommandées")
    if ressources:
        cols = st.columns(min(3, len(ressources)))
        for idx, (k, v) in enumerate(ressources.items()):
            with cols[idx % 3]:
                st.markdown(f"**{k.capitalize()}**")
                st.markdown(f"[🔗 Accéder →]({v})")
    
    pdf = generer_pdf_plan(sujet, niveau, duree, data, ressources)
    st.download_button("📥 Plan (PDF)", data=pdf,
                       file_name=f"plan_{sujet.lower().replace(' ','_')}.pdf",
                       mime="application/pdf", type="primary")

def afficher_chapitres_pdf(sujet, niveau, duree, data):
    st.markdown(f"## PDFs par Chapitre — {sujet.upper()}", unsafe_allow_html=True)
    st.info(f"💡 **{len(data['chapitres'])} modules** — cours + exercices + corrigés par chapitre.")
    for i, ch in enumerate(data['chapitres'],1):
        with st.expander(f"Chapitre {i} — {ch['titre']}"):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**🎯 Objectifs :**")
                for obj in ch.get('objectifs',[]): st.markdown(f"  ✅ {obj}")
            with col2:
                st.markdown("**🔑 Concepts :**")
                for c in ch.get('concepts_cles',[]): st.markdown(f"  • `{c}`")
    st.markdown("### 📥 Téléchargements")
    cols = st.columns(2)
    for i, ch in enumerate(data['chapitres'],1):
        with cols[(i-1)%2]:
            if st.button(f"🔄 Générer Ch.{i}", key=f"gen_ch_{i}"):
                pdf_ch = generer_pdf_chapitre(sujet, niveau, i, ch)
                st.download_button(f"📥 Chapitre {i} (PDF)", data=pdf_ch,
                                   file_name=f"{sujet.lower().replace(' ','_')}_ch{i}.pdf",
                                   mime="application/pdf", key=f"dl_ch_{i}")
    if st.button("🚀 Générer tous (ZIP)", type="primary"):
        prog = st.progress(0)
        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, 'w', zipfile.ZIP_DEFLATED) as zf:
            for i, ch in enumerate(data['chapitres'],1):
                prog.progress(i/len(data['chapitres']))
                pdf_ch = generer_pdf_chapitre(sujet, niveau, i, ch)
                zf.writestr(f"ch{i}_{ch['titre'][:20].replace(' ','_')}.pdf", pdf_ch.getvalue())
        prog.empty(); zip_buf.seek(0)
        st.success(f"✅ {len(data['chapitres'])} PDFs générés !")
        st.download_button("📦 Tous les chapitres (ZIP)", data=zip_buf,
                           file_name=f"formation_{sujet.lower().replace(' ','_')}.zip",
                           mime="application/zip", type="primary")

def ui_interaction_vocale_cours(data, tokenizer, modele):
    """Zone d'interaction vocale dédiée au bas du cours"""
    st.markdown("---")
    st.markdown("### 🎙️ Posez votre question sur ce cours")
    st.caption("L'IA répondra en utilisant le contenu spécifique du cours généré ci-dessus.")

    col1, col2 = st.columns([5, 1])
    with col1:
        question = st.text_input("Votre question :", key="q_cours_input", placeholder="Ex: Peux-tu approfondir le chapitre 2 ?")
    with col2:
        if st.button("🎤 PARLER", key="btn_mic_cours"):
            av = st.session_state.get("assistant_vocal")
            with st.spinner("Écoute..."):
                texte = av.ecouter(6) if av else None
                if texte: question = texte
                else: st.warning("Rien entendu")

    if question:
        # Extraire contexte du cours
        contexte = f"CONTEXTE DU COURS : {data.get('titre', '')}\n"
        for i, ch in enumerate(data.get('chapitres', []), 1):
            contexte += f"Ch.{i}: {ch['titre']}. "
            for s in ch.get('sections', []):
                contexte += f"{s.get('contenu', '')[:150]} " # Limiter pour le prompt limit
        
        with st.spinner("🧠 SkillFlow réfléchit..."):
            reponse = repondre_ia(tokenizer, modele, question, contexte[:1500]) # Cap à 1500 chars
            st.markdown(f"**🤖 SkillFlow :** {reponse}")
            parler(reponse)
            st.session_state.setdefault("chat_historique", []).append({"role": "user", "content": question})
            st.session_state["chat_historique"].append({"role": "assistant", "content": reponse})


# ==============================================================================
# INTERFACES NOTEBOOKLM
# ==============================================================================
def ui_flashcards(sujet, data):
    st.markdown(f"## Flashcards — {sujet.upper()}", unsafe_allow_html=True)
    key = "fc_" + sujet
    if key not in st.session_state:
        st.session_state[key] = SystemeFlashcards()
    sys_fc = st.session_state[key]

    # Auto-génère depuis le quiz + chapitres si vide
    if sys_fc.stats()["total"] == 0:
        for quiz_item in data.get("quiz", []):
            # Gérer tuples (question, réponse) et dictionnaires
            if isinstance(quiz_item, tuple) and len(quiz_item) >= 2:
                q, r = quiz_item[0], quiz_item[1]
            elif isinstance(quiz_item, dict):
                q = quiz_item.get("question", "")
                r = quiz_item.get("reponse", "")
            else:
                continue
            if q and r:
                sys_fc.ajouter_carte(q, r, "quiz")
        for ch in data.get("chapitres", []):
            for cle in ch.get("concepts_cles", [])[:3]:
                first_section_content = ""
                if ch.get("sections"):
                    first_section = ch["sections"][0]
                    first_section_content = first_section.get("contenu", "")[:200]
                sys_fc.ajouter_carte(
                    "Définissez : " + cle + " (dans " + ch["titre"] + ")",
                    "Concept clé du chapitre : " + ch["titre"] + ". " + first_section_content,
                    ch["titre"])
            for obj in ch.get("objectifs", [])[:2]:
                sys_fc.ajouter_carte(
                    "Comment " + obj.lower() + " ?",
                    "Objectif chapitre : " + ch["titre"] + ". " + obj,
                    ch["titre"])

    tab1, tab2, tab3 = st.tabs(["Révision", "Créer", "Stats"])

    with tab1:
        cartes = sys_fc.cartes_a_reviser()
        total  = sys_fc.stats()["total"]
        mait   = sys_fc.stats()["maitrisees"]
        COUL   = {1:"#ef4444", 2:"#f97316", 3:"#eab308", 4:"#22c55e", 5:"#3b82f6"}

        # Barre progression
        if total > 0:
            st.progress(mait/total,
                text="🏆 " + str(mait) + "/" + str(total) + " maîtrisées ("
                     + str(int(mait/total*100)) + "%)")

        if not cartes:
            st.success("🎉 Toutes les cartes sont maîtrisées !")
            if st.button("🔄 Réinitialiser"):
                del st.session_state[key]
                st.rerun()
        else:
            # Index courant
            idx_k = "fcidx_" + sujet
            if idx_k not in st.session_state:
                st.session_state[idx_k] = 0
            if st.session_state[idx_k] >= len(cartes):
                st.session_state[idx_k] = 0
            idx = st.session_state[idx_k]
            carte = cartes[idx]
            boite = carte.get("boite", 1)
            bc    = COUL.get(boite, "#6366f1")

            # Navigation haut
            n1, n2, n3, n4 = st.columns([1,1,4,1])
            with n1:
                if st.button("⬅️", key="fc_p_" + str(idx)):
                    st.session_state[idx_k] = (idx - 1) % len(cartes)
                    st.session_state["fc_show_" + sujet] = False
                    st.rerun()
            with n2:
                if st.button("➡️", key="fc_n_" + str(idx)):
                    st.session_state[idx_k] = (idx + 1) % len(cartes)
                    st.session_state["fc_show_" + sujet] = False
                    st.rerun()
            with n3:
                st.markdown(
                    "<div style='padding:6px;color:#64748b;font-size:13px;'>"
                    "Carte <b style='color:white;'>" + str(idx+1) + "</b>/"
                    + str(len(cartes)) + " à réviser &nbsp;•&nbsp; "
                    "📦 Boîte <b style='color:" + bc + ";'>" + str(boite) + "</b>/5</div>",
                    unsafe_allow_html=True)
            with n4:
                if st.button("🔀", key="fc_rnd_" + str(idx)):
                    st.session_state[idx_k] = random.randint(0, len(cartes)-1)
                    st.session_state["fc_show_" + sujet] = False
                    st.rerun()

            # Carte question
            st.markdown(
                "<div style='background:" + bc + "12;border:2px solid " + bc + ";"
                "border-radius:16px;padding:28px;margin:10px 0;min-height:120px;'>"
                "<div style='color:" + bc + ";font-size:11px;font-weight:700;"
                "text-transform:uppercase;letter-spacing:2px;margin-bottom:12px;'>"
                "❓ " + carte.get("chapitre","Général") + "</div>"
                "<div style='color:white;font-size:19px;font-weight:600;line-height:1.5;'>"
                + carte["question"] + "</div></div>",
                unsafe_allow_html=True)

            show_k = "fc_show_" + sujet
            if show_k not in st.session_state:
                st.session_state[show_k] = False

            if not st.session_state[show_k]:
                if st.button("🔍 Voir la réponse", use_container_width=True, type="primary",
                             key="fcshow_" + str(idx)):
                    st.session_state[show_k] = True
                    st.rerun()
            else:
                # Réponse
                st.markdown(
                    "<div style='background:#1e293b;border:1px solid #334155;"
                    "border-radius:12px;padding:20px;margin:8px 0;'>"
                    "<div style='color:#94a3b8;font-size:11px;margin-bottom:8px;font-weight:700;'>"
                    "✅ RÉPONSE</div>"
                    "<div style='color:#e2e8f0;font-size:15px;line-height:1.7;'>"
                    + carte["reponse"] + "</div></div>",
                    unsafe_allow_html=True)

                c1, c2 = st.columns(2)
                with c1:
                    if st.button("✅ Je savais !", use_container_width=True,
                                 type="primary", key="fcok_" + str(idx)):
                        sys_fc.repondre(carte["id"], True)
                        st.session_state[show_k] = False
                        nxt = (idx + 1) % len(cartes) if len(cartes) > 1 else 0
                        st.session_state[idx_k] = nxt
                        st.balloons()
                        st.rerun()
                with c2:
                    if st.button("❌ Je ne savais pas", use_container_width=True,
                                 key="fcno_" + str(idx)):
                        sys_fc.repondre(carte["id"], False)
                        st.session_state[show_k] = False
                        nxt = (idx + 1) % len(cartes) if len(cartes) > 1 else 0
                        st.session_state[idx_k] = nxt
                        st.rerun()

            # Toutes les cartes
            with st.expander("📋 Toutes les " + str(len(cartes)) + " cartes à réviser"):
                for i, c in enumerate(cartes):
                    b = c.get("boite", 1)
                    cc = COUL.get(b, "#6366f1")
                    active = " background:#1e3a5f;" if i == idx else ""
                    st.markdown(
                        "<div style='padding:8px 12px;border-left:3px solid " + cc + ";"
                        "margin:3px 0;background:#0f172a;" + active + "border-radius:4px;"
                        "cursor:pointer;'>"
                        "<span style='color:" + cc + ";font-size:10px;font-weight:700;'>"
                        "B" + str(b) + "</span>"
                        "<span style='color:#e2e8f0;font-size:13px;margin-left:8px;'>"
                        + str(i+1) + ". " + c["question"][:70] + "...</span></div>",
                        unsafe_allow_html=True)

    with tab2:
        st.markdown("### ➕ Créer une carte")
        c1, c2 = st.columns([1,1])
        with c1:
            nq = st.text_area("❓ Question :", height=100, key="fc_q_"+sujet,
                               placeholder="Ex: Quelle est la différence entre X et Y ?")
        with c2:
            nr = st.text_area("✅ Réponse :", height=100, key="fc_r_"+sujet,
                               placeholder="Réponse complète et claire...")
        nc = st.text_input("📚 Chapitre (optionnel) :", key="fc_ch_"+sujet)
        if st.button("➕ Ajouter la carte", type="primary"):
            if nq.strip() and nr.strip():
                sys_fc.ajouter_carte(nq.strip(), nr.strip(), nc.strip() or "Personnel")
                st.success("✅ Carte ajoutée ! (" + str(sys_fc.stats()["total"]) + " cartes au total)")
                st.rerun()
            else:
                st.warning("Remplissez la question ET la réponse")

        # Import depuis le quiz
        st.markdown("---")
        st.markdown("### 📥 Importer depuis le cours")
        if st.button("🔄 Réimporter toutes les cartes du cours"):
            del st.session_state[key]
            st.success("✅ Cartes réinitialisées !")
            st.rerun()

    with tab3:
        stats = sys_fc.stats()
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📚 Total", stats["total"])
        c2.metric("📅 À réviser", stats["a_reviser"])
        c3.metric("🏆 Maîtrisées", stats["maitrisees"])
        c4.metric("📈 Taux", str(int(stats["maitrisees"]/max(1,stats["total"])*100)) + "%")

        st.markdown("### 📦 Répartition par boîte (Leitner)")
        COUL = {1:"#ef4444", 2:"#f97316", 3:"#eab308", 4:"#22c55e", 5:"#3b82f6"}
        NOMS = {1:"Quotidien", 2:"3 jours", 3:"1 semaine", 4:"2 semaines", 5:"1 mois"}
        for n, b in sys_fc.boites.items():
            nb = len(b["cartes"])
            if nb > 0:
                pct = int(nb / max(1, stats["total"]) * 100)
                c = COUL[n]
                st.markdown(
                    "<div style='display:flex;align-items:center;gap:12px;margin:6px 0;'>"
                    "<span style='color:" + c + ";font-weight:700;width:100px;font-size:13px;'>"
                    "📦 " + NOMS[n] + "</span>"
                    "<div style='flex:1;background:#1e293b;border-radius:6px;height:20px;'>"
                    "<div style='background:" + c + ";width:" + str(pct) + "%;height:20px;"
                    "border-radius:6px;'></div></div>"
                    "<span style='color:white;font-size:13px;width:50px;'>"
                    + str(nb) + " (" + str(pct) + "%)</span></div>",
                    unsafe_allow_html=True)

        st.markdown("---")
        st.info("💡 **Algorithme de Leitner** : carte correcte → monte d'une boîte. "
                "Incorrecte → retourne en boîte 1. Boîte 5 = maîtrisée à vie.")


def ui_notebook(sujet, data):
    st.markdown(f"## \U0001f4d3 Notebook \u2014 {sujet.upper()}")
    st.caption("Votre espace personnel pour organiser votre apprentissage")
    COLS = ["#4CAF50","#2196F3","#FF9800","#E91E63","#9C27B0","#00BCD4"]
    tab1, tab2, tab3, tab4 = st.tabs([
        "\U0001f4cb R\xe9sum\xe9", "✏️ Mes notes",
        "\U0001f511 Points cl\xe9s", "\U0001f4dd Fiches m\xe9mo"])

    with tab1:
        st.markdown("### \U0001f4cb R\xe9sum\xe9 automatique du cours")
        st.info(data.get("description",""))
        for i, ch in enumerate(data["chapitres"], 1):
            with st.expander("Chapitre " + str(i) + " \u2014 " + ch["titre"], expanded=(i==1)):
                c1, c2 = st.columns([2,1])
                with c1:
                    st.markdown("**\U0001f3af Objectifs :**")
                    for obj in ch.get("objectifs",[]): st.markdown("  ✅ " + obj)
                    st.markdown("**\U0001f4d6 Sections :**")
                    for section in ch.get("sections", []):
                        ts = section.get("titre", "Section")
                        expl = section.get("contenu", "")[:180]
                        st.markdown("**" + ts + "** \u2014 " + expl + "...")
                with c2:
                    st.markdown("**\U0001f511 Concepts cl\xe9s :**")
                    for c in ch.get("concepts_cles",[]): st.code(c, language=None)
                    st.markdown("**\u26a0\ufe0f Erreurs :**")
                    for err in ch.get("erreurs",[])[:2]: st.caption("⚠ " + err[:60])

    with tab2:
        st.markdown("### ✏️ Mes notes personnelles")
        key = "nb_" + sujet
        if key not in st.session_state: st.session_state[key] = FormationNotebook(sujet)
        nb = st.session_state[key]
        c1, c2 = st.columns([2,1])
        with c1:
            titre_n = st.text_input("\U0001f4cc Titre :", key="nb_tn_"+sujet)
            cont_n  = st.text_area("\U0001f4ac Note :", height=150, key="nb_cn_"+sujet,
                                   placeholder="R\xe9sum\xe9s, questions, remarques...")
        with c2:
            ch_opts = ["G\xe9n\xe9ral"] + [ch["titre"][:30] for ch in data["chapitres"]]
            ch_ref  = st.selectbox("\U0001f4da Chapitre :", ch_opts, key="nb_ch_"+sujet)
            if st.button("\U0001f4be Sauvegarder", type="primary"):
                if titre_n and cont_n:
                    nb.ajouter_note("[" + ch_ref + "] " + titre_n, cont_n)
                    st.success("✅ Note sauvegard\xe9e !"); st.rerun()
        if nb.notes:
            st.markdown("**" + str(len(nb.notes)) + " note(s) :**")
            for note in reversed(nb.notes):
                with st.expander("\U0001f4dd " + note["titre"]):
                    st.markdown(note["contenu"])
                    st.caption(note["date"].strftime("%d/%m/%Y %H:%M"))
        else:
            st.info("\U0001f4a1 Vos notes appara\xeetront ici.")

    with tab3:
        st.markdown("### \U0001f511 Points cl\xe9s par chapitre")
        for i, ch in enumerate(data["chapitres"], 1):
            st.markdown("**Chapitre " + str(i) + " \u2014 " + ch["titre"] + "**")
            cles = ch.get("concepts_cles",[])
            if cles:
                n  = min(4, len(cles))
                cc = st.columns(n)
                for j, cle in enumerate(cles):
                    c = COLS[j % len(COLS)]
                    with cc[j % n]:
                        st.markdown(
                            "<div style='background:" + c + "22;border:1px solid " + c + ";"
                            "border-radius:8px;padding:10px;text-align:center;"
                            "color:" + c + ";font-weight:bold;font-family:monospace;"
                            "font-size:13px;'>" + cle + "</div>",
                            unsafe_allow_html=True)
            st.markdown("---")

    with tab4:
        st.markdown("### \U0001f4dd Fiches m\xe9mo rapides")
        for i, ch in enumerate(data["chapitres"], 1):
            c = COLS[(i-1) % len(COLS)]
            objets = "".join(
                "<div style='color:#4ade80;font-size:12px;margin:3px 0;'>✓ "
                + obj[:70] + "</div>" for obj in ch.get("objectifs",[])[:3])
            cles_txt = "  \u2022  ".join(ch.get("concepts_cles",[])[:6])
            st.markdown(
                "<div style='border:2px solid " + c + ";border-radius:12px;"
                "padding:18px;margin:10px 0;background:#0f172a;'>"
                "<div style='color:" + c + ";font-size:11px;font-weight:700;"
                "text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;'>"
                "FICHE \u2014 CHAPITRE " + str(i) + "</div>"
                "<h3 style='color:white;margin:0 0 10px 0;font-size:17px;'>"
                + ch["titre"] + "</h3>"
                "<div style='color:#94a3b8;font-size:12px;margin-bottom:8px;'>"
                + cles_txt + "</div>"
                "<div style='border-top:1px solid #334155;padding-top:8px;'>"
                + objets + "</div></div>",
                unsafe_allow_html=True)
            fiche = ("Chapitre " + str(i) + ": " + ch["titre"] + "\n"
                     + "Concepts: " + ", ".join(ch.get("concepts_cles",[])) + "\n"
                     + "\n".join("✓ " + o for o in ch.get("objectifs",[])))
            st.download_button(
                "\U0001f4e5 Fiche Ch." + str(i), data=fiche,
                file_name="fiche_ch" + str(i) + "_" + sujet + ".txt", mime="text/plain",
                key="dl_fiche_" + str(i) + "_" + sujet)


def ui_sources(sujet, data, tokenizer, modele):
    st.markdown(f"## \U0001f4da Ressources \u2014 {sujet.upper()}")
    st.caption("Les meilleures ressources s\xe9lectionn\xe9es pour progresser rapidement")
    ressources = get_ressources_reelles(sujet)
    ICONS = {
        "youtube":  ("▶️ YouTube",         "#FF0000"),
        "docs":     ("\U0001f4d6 Documentation", "#2196F3"),
        "github":   ("\U0001f419 GitHub",       "#6366f1"),
        "cours":    ("\U0001f393 Cours",         "#4CAF50"),
        "livres":   ("\U0001f4da Livres",        "#FF9800"),
        "pratique": ("\U0001f3cb\ufe0f Pratique", "#9C27B0"),
    }
    tab_labels, tab_data = [], []
    for cat, (label, _) in ICONS.items():
        if ressources.get(cat):
            tab_labels.append(label)
            tab_data.append((cat, ressources[cat]))
    if not tab_data:
        st.warning("Aucune ressource trouv\xe9e pour ce sujet.")
        return
    tabs = st.tabs(tab_labels)
    for tab, (cat, items) in zip(tabs, tab_data):
        _, couleur = ICONS.get(cat, ("\U0001f4cc","#666"))
        with tab:
            for nom, url in items:
                c1, c2 = st.columns([5,1])
                with c1:
                    st.markdown(
                        "<div style='padding:12px;background:#1e293b;border-radius:10px;"
                        "border-left:4px solid " + couleur + ";margin:6px 0;'>"
                        "<a href='" + url + "' target='_blank' style='color:white;"
                        "text-decoration:none;font-weight:600;font-size:14px;'>"
                        + nom + "</a>"
                        "<div style='color:#64748b;font-size:11px;margin-top:4px;'>"
                        + url[:70] + "...</div></div>",
                        unsafe_allow_html=True)
                with c2:
                    st.link_button("\U0001f517 Ouvrir", url)
    st.markdown("---")
    st.markdown("### \U0001f5fa\ufe0f Roadmap d\u2019apprentissage")
    roadmap = [
        ("Sem. 1-2", "\U0001f7e2 Bases",
         "Commencez par les cours gratuits YouTube + documentation officielle"),
        ("Sem. 3-4", "\U0001f7e1 Pratique",
         "Faites les exercices pratiques (HackerRank, Kaggle, Exercism)"),
        ("Sem. 5-6", "\U0001f7e0 Projets",
         "Construisez un vrai projet sur GitHub \u2014 le meilleur apprentissage"),
        ("Sem. 7-8", "\U0001f534 Avanc\xe9",
         "Lisez les livres de r\xe9f\xe9rence, explorez les cours avanc\xe9s"),
        ("En continu", "\U0001f535 Communaut\xe9",
         "Participez aux forums Reddit, Discord, Stack Overflow. Contribuez open source"),
    ]
    for periode, niveau, conseil in roadmap:
        c1, c2 = st.columns([1,5])
        c1.markdown("**" + periode + "**\n\n" + niveau)
        c2.info(conseil)
    st.markdown("### ⚡ Acc\xe8s rapide")
    su = sujet.replace(" ", "+")
    quick = [
        ("\U0001f50d Google",       "https://www.google.com/search?q=" + su + "+formation+gratuite"),
        ("▶️ YouTube",              "https://www.youtube.com/results?search_query=" + su + "+tutorial"),
        ("\U0001f419 GitHub",       "https://github.com/search?q=" + su + "&type=repositories&sort=stars"),
        ("\U0001f393 Coursera",     "https://www.coursera.org/search?query=" + su),
        ("\U0001f4d6 Stack Overflow","https://stackoverflow.com/search?q=" + su),
        ("\U0001f4ac Reddit",       "https://www.reddit.com/search/?q=" + su),
    ]
    qc = st.columns(3)
    for i, (label, url) in enumerate(quick):
        with qc[i % 3]:
            st.link_button(label, url, use_container_width=True)


def ui_chat(tokenizer, modele):
    st.markdown("## 🤖 Chat avec l'IA Locale")

    vocal_ok = st.session_state.get("vocal_ok", False)
    if vocal_ok: st.success("🎤 MICRO ACTIF — Cliquez PARLER pour dicter votre question")
    else: st.info("🔇 Mode texte uniquement (micro non disponible)")

    role = st.selectbox("🎭 Rôle :", list(ROLES.keys()),
                        format_func=lambda r: f"{r.capitalize()} — {ROLES[r][:50]}…")
    st.caption(f"💡 {ROLES[role]}")

    for msg in st.session_state.get("chat_historique",[]):
        icon = "👤" if msg["role"]=="user" else "🤖"
        st.markdown(f"**{icon} {'Vous' if msg['role']=='user' else 'Assistant'} :** {msg['content']}")

    st.markdown("---")
    col1, col2, col3 = st.columns([3,1,1])
    with col1:
        question = st.text_input("Votre question :", placeholder="Posez votre question…",
                                  key="chat_input", label_visibility="collapsed")
    with col2:
        if st.button("🎤 PARLER", disabled=not vocal_ok, use_container_width=True,
                     type="primary" if vocal_ok else "secondary"):
            av = st.session_state.get("assistant_vocal")
            with st.spinner("🎤 Écoute…"):
                texte = av.ecouter(5) if av else ecouter(5)
            if texte: st.success(f"📝 {texte}"); question = texte
            else: st.warning("😕 Rien entendu")
    with col3:
        if st.button("🗑️ EFFACER", use_container_width=True):
            st.session_state.chat_historique = []; st.rerun()

    if question and question.strip():
        ctx_role = f"Rôle : {ROLES[role]}\n\n"
        ctx_hist = "".join(f"{'U' if m['role']=='user' else 'A'}: {m['content']}\n"
                           for m in st.session_state.get("chat_historique",[])[-4:])
        st.session_state.setdefault("chat_historique",[]).append({"role":"user","content":question})
        with st.spinner("🧠 Réflexion…"):
            rep = repondre_ia(tokenizer, modele, question, ctx_role + ctx_hist)
        st.session_state["chat_historique"].append({"role":"assistant","content":rep})
        if st.session_state.get("vocal_reponse", True):
            parler(rep)  # thread non-bloquant
        st.rerun()

    if not st.session_state.get("chat_historique"):
        st.markdown("### 💡 Suggestions")
        suggestions = ["Explique les décorateurs Python","Différence liste et tuple",
                       "Qu'est-ce que le Machine Learning ?","Comment créer une API REST ?",
                       "Explique la POO avec un exemple","C'est quoi Docker ?"]
        cols = st.columns(2)
        for i, sugg in enumerate(suggestions):
            with cols[i%2]:
                if st.button(f"💭 {sugg}", use_container_width=True, key=f"sugg_{i}"):
                    st.session_state.setdefault("chat_historique",[]).append({"role":"user","content":sugg})
                    with st.spinner("🧠 Traitement…"):
                        rep = repondre_ia(tokenizer, modele, sugg)
                    st.session_state["chat_historique"].append({"role":"assistant","content":rep})
                    if st.session_state.get("vocal_reponse", True):
                        parler(rep)  # thread non-bloquant
                    st.rerun()

    with st.expander("⚙️ Options"):
        st.checkbox("🔊 Réponses vocales", key="vocal_reponse", value=True)
        if st.button("🔊 Tester la voix"):
            parler("SkillFlow est opérationnel. Bonjour !")
            st.success("✅ Test OK")


# ==============================================================================
# MODE TEMPS RÉEL
# ==============================================================================
def ui_temps_reel(tokenizer, modele):
    st.markdown("## Mode Temps Réel", unsafe_allow_html=True)
    vocal_ok = st.session_state.get("vocal_ok", False)

    if vocal_ok:
        # === MODE VOCAL ===
        st.success("🎤 Micro détecté — Mode vocal actif")
        if st.session_state.get("assistant_reel") is None:
            av = st.session_state.get("assistant_vocal")
            if av:
                try:
                    st.session_state.assistant_reel = AgentVocal(tokenizer, modele, av)
                except Exception as e:
                    st.error("❌ " + str(e)); return

        agent = st.session_state.assistant_reel
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🎤 DÉMARRER", type="primary", use_container_width=True,
                         disabled=st.session_state.get("mode_reel_actif", False)):
                agent.start()
                st.session_state.mode_reel_actif = True
                st.rerun()
        with c2:
            if st.button("⏹ ARRÊTER", use_container_width=True,
                         disabled=not st.session_state.get("mode_reel_actif", False)):
                agent.stop()
                st.session_state.mode_reel_actif = False
                st.rerun()

        if st.session_state.get("mode_reel_actif"):
            col1, col2, col3 = st.columns(3)
            col1.info("🎤 Écoute en cours...")
            col2.warning("🧠 Traitement actif")
            col3.success("🔊 Prêt à répondre")
    else:
        # === MODE TEXTE (fallback) ===
        st.info("🎙️ Micro non configuré — **Mode Chat Interactif** (équivalent temps réel)")
        st.caption("Pour activer le vocal : installer vosk + sounddevice + modèle Vosk")

    # === CONVERSATION (commune aux 2 modes) ===
    st.markdown("---")
    st.markdown("### Conversation", unsafe_allow_html=True)

    hist_k = "reel_hist"
    if hist_k not in st.session_state:
        st.session_state[hist_k] = []

    # Afficher l'historique
    chat_container = st.container()
    with chat_container:
        if not st.session_state[hist_k]:
            st.markdown(
                "<div style='text-align:center;padding:40px;color:#475569;'>"
                "<div style='font-size:40px;margin-bottom:12px;'>💬</div>"
                "<div style='font-size:16px;'>Posez votre première question ci-dessous</div>"
                "<div style='font-size:13px;margin-top:8px;color:#334155;'>"
                "Ex: Explique-moi le machine learning, Qu'est-ce que Django, "
                "Comment fonctionne le SEO...</div></div>",
                unsafe_allow_html=True)
        else:
            for msg in st.session_state[hist_k][-10:]:
                is_user = msg["role"] == "user"
                bg    = "#1e3a5f" if is_user else "#1a2e1a"
                align = "flex-end" if is_user else "flex-start"
                name  = "👤 Vous" if is_user else "🤖 SkillFlow IA"
                st.markdown(
                    "<div style='display:flex;justify-content:" + align + ";margin:6px 0;'>"
                    "<div style='background:" + bg + ";border-radius:14px;padding:14px 18px;"
                    "max-width:85%;'>"
                    "<div style='color:#94a3b8;font-size:11px;margin-bottom:6px;font-weight:700;'>"
                    + name + "</div>"
                    "<div style='color:#e2e8f0;font-size:15px;line-height:1.6;'>"
                    + msg["content"] + "</div></div></div>",
                    unsafe_allow_html=True)

    # Zone de saisie
    st.markdown("---")
    col_input, col_send, col_mic = st.columns([6, 1, 1])
    with col_input:
        q = st.text_input("", placeholder="Tapez votre message...",
                          key="reel_input", label_visibility="collapsed")
    with col_send:
        send = st.button("📤", use_container_width=True, type="primary",
                         help="Envoyer")
    with col_mic:
        mic_btn = st.button("🎤", use_container_width=True,
                            help="Dicter (si micro disponible)",
                            disabled=not vocal_ok)

    # Suggestions rapides
    if not st.session_state[hist_k]:
        st.markdown("**💡 Suggestions :**")
        suggs = [
            "Explique-moi le machine learning",
            "Comment créer une API REST en Python ?",
            "Qu'est-ce que le SEO et comment l'optimiser ?",
            "Explique la différence entre SQL et NoSQL",
            "Comment fonctionne Docker ?",
            "Quels sont les meilleurs frameworks JavaScript ?",
        ]
        cols = st.columns(2)
        for i, s in enumerate(suggs):
            with cols[i % 2]:
                if st.button("💭 " + s, key="reel_s" + str(i), use_container_width=True):
                    st.session_state[hist_k].append({"role": "user", "content": s})
                    with st.spinner("🧠 Réflexion..."):
                        rep = repondre_ia(tokenizer, modele, s)
                    st.session_state[hist_k].append({"role": "assistant", "content": rep})
                    parler(rep)
                    st.rerun()

    # Traitement envoi texte
    if (send or q) and q.strip():
        st.session_state[hist_k].append({"role": "user", "content": q.strip()})
        ctx = "".join(
            ("U: " if m["role"]=="user" else "A: ") + m["content"] + "\n"
            for m in st.session_state[hist_k][-4:-1])
        with st.status("Réflexion..."):
            rep = repondre_ia(tokenizer, modele, q.strip(), ctx)
        st.session_state[hist_k].append({"role": "assistant", "content": rep})
        parler(rep)
        st.rerun()

    # Traitement micro
    if mic_btn and vocal_ok:
        av = st.session_state.get("assistant_vocal")
        with st.status("Parlez maintenant..."):
            texte = av.ecouter(6) if av else None
        if texte:
            st.session_state[hist_k].append({"role": "user", "content": texte})
            with st.status("Réflexion..."):
                rep = repondre_ia(tokenizer, modele, texte)
            st.session_state[hist_k].append({"role": "assistant", "content": rep})
            parler(rep)
            st.rerun()
        else:
            st.warning("😕 Rien entendu. Réessayez.")

    # Contrôles
    col_cl, col_exp = st.columns([1, 4])
    with col_cl:
        if st.button("🗑️ Effacer", use_container_width=True):
            st.session_state[hist_k] = []
            st.rerun()
    with col_exp:
        if st.session_state[hist_k]:
            export_txt = "\n\n".join(
                ("VOUS: " if m["role"]=="user" else "IA: ") + m["content"]
                for m in st.session_state[hist_k])
            st.download_button("💾 Exporter la conversation", data=export_txt,
                               file_name="conversation_skillflow.txt",
                               mime="text/plain", use_container_width=True)



def ui_tuteur(sujet, data, tokenizer, modele):
    st.markdown(f"## Mode Tuteur — {sujet.upper()}", unsafe_allow_html=True)
    st.info("🧠 Le tuteur vous guide par questions plutôt que de donner les réponses directement.")
    key = f"tuteur_{sujet}"
    if key not in st.session_state:
        st.session_state[key] = TuteurSocratique(tokenizer, modele, sujet)
    tuteur = st.session_state[key]

    concepts = [ch['titre'] for ch in data['chapitres']]
    concepts += [c for ch in data['chapitres'] for c in ch.get('concepts_cles',[])]
    concept = st.selectbox("Concept à étudier :", list(dict.fromkeys(concepts)))

    hist_key = f"ts_hist_{sujet}"
    if hist_key not in st.session_state: st.session_state[hist_key] = []

    if st.button("🎓 Nouvelle question", type="primary"):
        q = tuteur.question_sur(concept)
        st.session_state[hist_key].append({"role": "tuteur", "content": q})

    for msg in st.session_state[hist_key]:
        if msg["role"] == "tuteur": st.info(f"🎓 **Tuteur :** {msg['content']}")
        else: st.markdown(f"👤 **Vous :** {msg['content']}")

    st.markdown("---")
    reponse = st.text_area("Votre réponse :", key=f"ts_rep_{sujet}", height=100)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Soumettre", key=f"tuteur_submit_{sujet}") and reponse.strip():
            st.session_state[hist_key].append({"role": "vous", "content": reponse})
            ev = tuteur.evaluer(reponse, concept)
            st.session_state[hist_key].append({"role": "tuteur", "content": f"{ev['feedback']}\n\n{ev['suite']}"})
            parler(ev['feedback'][:150]); st.rerun()
    with col2:
        if st.button("🔄 Réinitialiser", key=f"tuteur_reset_{sujet}"):
            st.session_state[hist_key] = []; st.rerun()

    if tuteur.niveaux:
        st.markdown("### 📊 Progression")
        for c, score in tuteur.niveaux.items():
            col = "🟢" if score>=7 else "🟡" if score>=4 else "🔴"
            st.progress(score/10, text=f"{col} {c}: {score}/10")
    if tuteur.maitrises:
        st.success(f"✅ Maîtrisés : {', '.join(tuteur.maitrises)}")


def ui_cartes_mentales(sujet, data, tokenizer, modele):
    st.markdown(f"## 🧠 Cartes Mentales — {sujet.upper()}")
    st.caption("Visualisations interactives du contenu de votre formation")
    COLS = ["#4CAF50","#2196F3","#FF9800","#E91E63","#9C27B0","#00BCD4","#FF5722","#795548"]
    ch_titres = [ch["titre"] for ch in data["chapitres"]]
    ch_choisi = st.selectbox("📚 Chapitre :", ch_titres)
    ch = next((c for c in data["chapitres"] if c["titre"] == ch_choisi), data["chapitres"][0])
    tab1, tab2, tab3 = st.tabs(["🗺️ Carte visuelle", "📊 Slides", "🎙️ Podcast"])

    with tab1:
        st.markdown(f"### 🧠 {ch['titre']}")
        st.markdown(
            "<div style='background:linear-gradient(135deg,#6366f1,#8b5cf6);color:white;"
            "padding:14px 28px;border-radius:50px;text-align:center;font-size:18px;"
            "font-weight:700;margin-bottom:20px;'>🧠 " + ch["titre"][:50] + "</div>",
            unsafe_allow_html=True)
        cols = st.columns(2)
        for i, section in enumerate(ch.get("sections", [])):
            titre = section.get("titre", f"Section {i+1}")
            contenu = section.get("contenu", "")
            c = COLS[i % len(COLS)]
            with cols[i % 2]:
                st.markdown(
                    "<div style='background:rgba(255,255,255,0.05);border:2px solid "
                    + c + ";border-radius:12px;padding:16px;margin:8px 0;'>"
                    "<div style='color:" + c + ";font-weight:700;font-size:14px;"
                    "margin-bottom:8px;'>" + str(i+1) + ". " + titre[:50] + "</div>"
                    "<div style='color:#94a3b8;font-size:12px;line-height:1.5;'>"
                    + contenu[:120] + "...</div></div>",
                    unsafe_allow_html=True)
        if ch.get("objectifs"):
            st.markdown("#### 🎯 Objectifs")
            n = min(3, len(ch["objectifs"]))
            oc = st.columns(n)
            for i, obj in enumerate(ch["objectifs"]):
                with oc[i % n]: st.success("✓ " + obj[:60])
        if ch.get("concepts_cles"):
            st.markdown("#### 🔑 Concepts clés")
            cles = ch["concepts_cles"]
            n = min(4, len(cles))
            cc = st.columns(n)
            for i, cle in enumerate(cles):
                c = COLS[i % len(COLS)]
                with cc[i % n]:
                    st.markdown(
                        "<div style='background:" + c + "22;border:1px solid " + c + ";"
                        "border-radius:8px;padding:10px;text-align:center;color:" + c + ";"
                        "font-weight:bold;font-family:monospace;font-size:13px;'>"
                        + cle + "</div>", unsafe_allow_html=True)
        if ch.get("erreurs"):
            st.markdown("#### ⚠️ Erreurs fréquentes")
            for err in ch["erreurs"][:4]: st.error("⚠ " + err)
        st.markdown("#### 📅 Séquence")
        for i, section in enumerate(ch.get("sections", [])):
            ts = section.get("titre", f"Section {i+1}")
            c1, c2 = st.columns([1, 8])
            c1.markdown(
                "<div style='background:#6366f1;color:white;border-radius:50%;"
                "width:32px;height:32px;display:flex;align-items:center;"
                "justify-content:center;font-weight:bold;'>"
                + str(i+1) + "</div>", unsafe_allow_html=True)
            c2.markdown("**" + ts + "**")

    with tab2:
        st.markdown(f"### 📊 Présentation — {ch['titre']}")
        slides_data = [("t", ch["titre"], [], "#6366f1")]
        for i, section in enumerate(ch.get("sections", [])):
            ts = section.get("titre", f"Section {i+1}")
            expl = section.get("contenu", "")
            pts = [p.strip() for p in expl.split(".") if len(p.strip()) > 25][:3]
            slides_data.append(("c", ts, pts, COLS[i % len(COLS)]))
        if ch.get("erreurs"):
            slides_data.append(("e", "⚠️ Erreurs à éviter", ch["erreurs"][:4], "#ef4444"))
        if ch.get("objectifs"):
            slides_data.append(("o", "🎯 Objectifs", ch["objectifs"], "#22c55e"))
        sk = "si_" + sujet[:5] + "_" + ch["titre"][:8].replace(" ", "_")
        if sk not in st.session_state: st.session_state[sk] = 0
        idx  = max(0, min(st.session_state[sk], len(slides_data)-1))
        sl   = slides_data[idx]
        coul = sl[3]
        body = "".join(
            "<div style='color:#e2e8f0;font-size:14px;margin:8px 0;"
            "padding-left:16px;border-left:3px solid " + coul + ";'>• " + pt + "</div>"
            for pt in sl[2])
        st.markdown(
            "<div style='background:" + coul + "18;border:2px solid " + coul + ";"
            "border-radius:20px;padding:36px;min-height:260px;'>"
            "<div style='color:" + coul + ";font-size:11px;font-weight:700;"
            "text-transform:uppercase;letter-spacing:2px;margin-bottom:12px;'>"
            "Slide " + str(idx+1) + " / " + str(len(slides_data)) + "</div>"
            "<h2 style='color:white;font-size:24px;margin-bottom:18px;'>"
            + sl[1] + "</h2>" + body + "</div>", unsafe_allow_html=True)
        pc1, pc2, pc3 = st.columns([1,2,1])
        with pc1:
            if st.button("⬅️ Précédent", disabled=(idx==0), key="prev_"+sk):
                st.session_state[sk] = idx-1; st.rerun()
        with pc2:
            st.markdown("<div style='text-align:center;color:gray;'>"
                        + str(idx+1) + " / " + str(len(slides_data)) + "</div>",
                        unsafe_allow_html=True)
        with pc3:
            if st.button("Suivant ➡️", disabled=(idx==len(slides_data)-1), key="next_"+sk):
                st.session_state[sk] = idx+1; st.rerun()

    with tab3:
        st.markdown("### 🎙️ Podcast")
        txts = ["Voici le résumé du chapitre sur " + ch["titre"] + ". "]
        for section in ch.get("sections", [])[:2]:
            expl = section.get("contenu", "")
            txts.append(expl[:200] + " ")
        if ch.get("erreurs"):
            txts.append("Erreurs à éviter : " + ", ".join(ch["erreurs"][:2]) + ". ")
        txts.append("Concepts clés : " + ", ".join(ch.get("concepts_cles",[])[:4]) + ".")
        texte = "".join(txts)
        st.info(texte[:500] + "...")
        pc1, pc2 = st.columns(2)
        with pc1:
            if st.button("🔊 Écouter maintenant", type="primary"):
                parler(texte[:800]); st.success("✅ Lecture en cours...")
        with pc2:
            st.download_button("📥 Script", data=texte,
                               file_name="podcast_" + sujet + ".txt", mime="text/plain")


# ==============================================================================
# SIDEBAR
# ==============================================================================
def afficher_sidebar(tokenizer=None, modele=None):
    with st.sidebar:
        st.markdown("### 🎯 SkillFlow Formation IA")
        st.markdown("---")
        st.header("🎤 Assistant Vocal")

        vocal_ok = st.session_state.get("vocal_ok", False)
        col_v, col_t = st.columns(2)
        col_v.success("🎤 OK") if vocal_ok else col_v.error("🎤 ✗")
        col_t.success("🔊 OK") if _GTTS_OK else col_t.warning("🔊 ✗")

        if not vocal_ok:
            st.caption("📦 pip install speechrecognition pyaudio vosk sounddevice")
            st.caption("📦 Modèle : alphacephei.com/vosk/models")

        if vocal_ok and st.button("🎙️ Écouter (micro)", use_container_width=True):
            with st.spinner("🎤 Parlez maintenant…"):
                texte = ecouter(7)
                if texte:
                    st.success(f"📝 **{texte}**")
                    if tokenizer and modele:
                        result = traiter_commande_vocale(texte, tokenizer, modele)
                        if result.get("reponse"):
                            parler(result["reponse"])
                            st.session_state.setdefault("chat_historique",[]).append({"role":"user","content":texte})
                            st.session_state["chat_historique"].append({"role":"assistant","content":result["reponse"]})
                            if result.get("action")=="formation" and result.get("sujet"):
                                st.session_state["sujet_prefill"] = result["sujet"]
                            st.rerun()
                else:
                    st.warning("😕 Rien compris. Réessayez.")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔊 TEST VOIX", use_container_width=True):
                parler("SkillFlow est opérationnel. Bonjour !")
                st.success("✅ OK")
        with col2:
            if st.button("🔧 DIAG", use_container_width=True):
                for log in st.session_state.get("logs_vocaux",[])[-5:]: st.caption(log)
                if not st.session_state.get("logs_vocaux"): st.info("Aucun log")

        st.markdown("---")
        st.caption("🗣 « Formation Python » | 🌤 « Météo Paris » | 📰 « Actualités » | 💡 « Fait aléatoire »")

        st.markdown("---")
        st.header("⚙️ Paramètres")
        niveau      = st.selectbox("Niveau", ["débutant","intermédiaire","avancé"])
        duree       = st.slider("Durée (jours)", 3, 14, 7)
        temperature = st.slider("Température IA", 0.1, 1.5, 0.7, 0.1)

        st.markdown("---")
        st.header("📁 Modèle local")
        st.code(str(DOSSIER_MODELE), language=None)
        fichiers = lister_fichiers()
        if fichiers:
            for nom, taille in fichiers[:5]: st.text(f"• {nom[:22]} ({taille:.1f} Mo)")
            if len(fichiers) > 5: st.caption(f"… et {len(fichiers)-5} autres")
        else:
            st.warning("Dossier modèle vide.")

        st.markdown("---")
        st.header("📂 PDF générés")
        pdfs = list(DOSSIER_SORTIE.glob("*.pdf"))
        if pdfs:
            st.success(f"✅ {len(pdfs)} PDF")
            for p in sorted(pdfs)[-3:]: st.text(f"• {p.name[:30]}")
        else:
            st.info("Aucun PDF encore.")

        if "count" in st.session_state:
            st.metric("Formations générées", st.session_state.count)

        with st.expander("📋 Statut vocal détaillé"):
            st.write(f"**vocal_ok :** {st.session_state.get('vocal_ok',False)}")
            st.write(f"**gTTS :** {_GTTS_OK}")
            for p in ["models/vosk-model-small-fr-0.22","models/vosk-model-fr-0.22",
                      "models/vosk-model-small-en-us-0.15","models/vosk-model-en-us-0.22"]:
                icon = "✅" if Path(p).exists() else "❌"
                st.write(f"  {icon} {Path(p).name}")
            for log in st.session_state.get("logs_vocaux",[])[-3:]: st.caption(log)

    return niveau, duree, temperature


# ==============================================================================
# AIDE
# ==============================================================================
def section_aide():
    with st.expander("📖 Aide & Modes disponibles"):
        st.markdown("""
| Mode | Description |
|------|-------------|
| 📖 Cours Complet | Contenu théorique + code, par chapitres |
| 🏋️ Exercices | Cahier avec énoncés, espace réponse et corrigés |
| ❓ Quiz | Questions d'évaluation avec mode révision ou évaluation |
| 🗓️ Plan Détaillé | Planning jour par jour, objectifs, ressources |
| 📚 PDFs par Chapitre | Un PDF par module (ZIP disponible) |
| 💬 Chat IA | Conversation avec votre modèle local + rôles |
| ⚡ Temps Réel | Chat interactif + agent vocal (si micro disponible) |
| 🃏 Flashcards | Révision espacée algorithme Leitner — toutes les cartes |
| 🎓 Tuteur | Apprentissage socratique par questions |
| 🧠 Cartes Mentales | Cartes visuelles, slides et podcasts |
| 📓 Notebook | Notes personnelles, points clés, fiches mémo |
| 📚 Sources | YouTube, GitHub, docs, cours, livres, pratique |

**Domaines disponibles :** Python, Django, Machine Learning, Deep Learning, DevOps,
Cloud, Marketing, Excel, Comptabilité, Ressources Humaines, Anglais, Espagnol,
UX/UI Design, Mathématiques, Finance, Project Management, et tout sujet libre.

**Installation vocale :**
```bash
pip install speechrecognition pyttsx3 gtts pyaudio vosk sounddevice randfacts requests
# Windows : pipwin install pyaudio
# Linux   : sudo apt-get install portaudio19-dev
```
**Clés API optionnelles :**
```bash
set WEATHER_API_KEY=votre_cle_openweathermap
set NEWS_API_KEY=votre_cle_newsapi
```
        """)


# ==============================================================================
# MAIN
# ==============================================================================
def main():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
    
    :root {
        --navy: #1B2559;
        --gold: #F5A623;
        --light-bg: #F4F7FE;
        --white: #FFFFFF;
    }
    
    * { font-family: 'Poppins', sans-serif; }
    
    .main-header {
        background: linear-gradient(135deg, var(--navy) 0%, #2D3F78 50%, #1B2559 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        color: var(--white);
        text-align: center;
        border: 2px solid var(--gold);
        box-shadow: 0 8px 24px rgba(27, 37, 89, 0.2);
        position: relative;
        overflow: hidden;
    }
    
    .main-header::before {
        content: '⬡';
        position: absolute;
        top: 10px;
        right: 20px;
        font-size: 4rem;
        color: var(--gold);
        opacity: 0.15;
    }
    
    .main-header h1 {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
        letter-spacing: -0.5px;
    }
    
    .main-header p {
        font-size: 1.1rem;
        margin: 1rem 0 0 0;
        color: #E8E8E8;
        font-weight: 500;
        letter-spacing: 0.5px;
    }
    
    .stButton > button { 
        background-color: var(--gold) !important;
        color: var(--white) !important;
        border-radius: 12px !important; 
        font-weight: 600 !important;
        border: none !important;
        padding: 0.75rem 1.5rem !important;
        box-shadow: 0 4px 12px rgba(245, 166, 35, 0.3) !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover { 
        background-color: #E68E0A !important;
        box-shadow: 0 6px 16px rgba(245, 166, 35, 0.4) !important;
        transform: translateY(-2px) !important;
    }
    
    .stTabs [data-baseweb="tab-list"] button { 
        color: var(--white) !important; 
        font-weight: 600 !important;
    }
    .stTabs [aria-selected="true"] { 
        border-bottom: 3px solid var(--gold) !important; 
        color: var(--gold) !important;
        font-weight: 700 !important;
    }
    
    .stExpander { 
        background-color: var(--white) !important;
        border: 1px solid var(--gold) !important; 
        border-radius: 8px !important;
    }
    .stExpander > div > button { 
        color: var(--white) !important; 
        font-weight: 600 !important;
    }
    .stExpander p { color: #1B2559 !important; font-weight: 500 !important; }
    .stExpander table { color: #1B2559 !important; }
    .stExpander td, .stExpander th { color: #1B2559 !important; font-weight: 500 !important; }
    .stExpander strong, .stExpander b { color: #1B2559 !important; font-weight: 700 !important; }
    .stExpander code { color: #1B2559 !important; background-color: #F4F7FE !important; }
    
    .stDataFrame { background-color: var(--white) !important; border-radius: 8px !important; }
    
    .stSuccess { 
        background-color: #E8F5E9 !important;
        color: #2E7D32 !important;
        border: 1px solid #4CAF50 !important;
        border-radius: 8px !important;
    }
    
    .stError {
        background-color: #FFEBEE !important;
        color: #C62828 !important;
        border: 1px solid #EF5350 !important;
        border-radius: 8px !important;
    }
    
    .stWarning {
        background-color: #FFF3E0 !important;
        color: #E65100 !important;
        border: 1px solid #FF9800 !important;
        border-radius: 8px !important;
    }
    
    .stInfo {
        background-color: #E3F2FD !important;
        color: #1565C0 !important;
        border: 1px solid #2196F3 !important;
        border-radius: 8px !important;
    }
    
    .stRadio > label { color: var(--white); font-weight: 500; }
    .stCheckbox > label { color: var(--white); font-weight: 500; }
    .stSelectbox > label { color: var(--white); font-weight: 600; }
    .stSlider > label { color: var(--white); font-weight: 600; }
    .stNumberInput > label { color: var(--white); font-weight: 600; }
    .stTextInput > label { color: var(--white); font-weight: 600; }
    .stTextArea > label { color: var(--white); font-weight: 600; }
    
    [role="option"] { color: var(--white); }
    
    code { 
        background-color: var(--light-bg) !important;
        color: var(--white) !important;
        border: 1px solid var(--gold) !important;
        border-radius: 6px !important;
        padding: 0.2rem 0.5rem !important;
    }
    
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 { color: var(--white); }
    .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 { color: var(--white); }
    .stSubheader { color: var(--white); font-weight: 700; }
    .stHeader { color: var(--white); font-weight: 700; }
    
    [data-testid="stMetricValue"] { color: var(--white); font-weight: 700; }
    [data-testid="stMetricLabel"] { color: #666; font-weight: 600; }
    
    hr { border-color: var(--gold); }
    
    /* Lucide Icons Styling */
    [data-lucide] { color: var(--gold); width: 1.2em; height: 1.2em; display: inline-block; margin-right: 0.5rem; stroke-width: 2; }
    .lucide { color: var(--gold); width: 1.2em; height: 1.2em; display: inline-block; margin-right: 0.5rem; stroke-width: 2; }
    </style>
    <script src="https://unpkg.com/lucide@latest"></script>
    <script>
    // Initialiser Lucide au chargement
    if (window.lucide) {
        lucide.createIcons();
    }
    
    // Observer pour les éléments dynamiques (Streamlit)
    const observer = new MutationObserver(() => {
        if (window.lucide) {
            setTimeout(() => lucide.createIcons(), 100);
        }
    });
    observer.observe(document.body, { childList: true, subtree: true });
    </script>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="main-header">
        <h1>⬡ SkillFlow Formation IA</h1>
        <p>Vocal · IA Locale · 5 Modes PDF · Flashcards · Tuteur · Cartes · Notebook · Sources · Temps Réel</p>
    </div>
    """, unsafe_allow_html=True)

    if not DOSSIER_MODELE.exists() or not (DOSSIER_MODELE / "config.json").exists():
        st.error(f"❌ Modèle introuvable dans `{DOSSIER_MODELE}`.")
        section_aide()
        return

    # ── Initialisation session_state ──────────────────────────────────────
    defaults = {
        "modele_charge": False, "vocal_ok": False, "vocal_reponse": True,
        "chat_historique": [], "logs_vocaux": [], "mode_reel_actif": False,
        "assistant_reel": None, "assistant_vocal": None,
        "sujet_prefill": "", "count": 0,
        "last_sujet": "", "last_data": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state: st.session_state[k] = v

    # ── Chargement modèle ─────────────────────────────────────────────────
    if not st.session_state.modele_charge:
        with st.spinner("⏳ Chargement du modèle local (2–5 min)…"):
            tokenizer, modele = charger_modele()
            if tokenizer and modele:
                st.session_state.tokenizer    = tokenizer
                st.session_state.modele       = modele
                st.session_state.modele_charge = True
                parler("SkillFlow est prêt. Bonjour !")
            else:
                st.warning("⚠️ Impossible de charger le modèle local. Le mode 'Générer via n8n' reste disponible.")

    tokenizer = st.session_state.get("tokenizer")
    modele    = st.session_state.get("modele")

    # ── Initialisation assistant vocal ───────────────────────────────────
    if st.session_state.assistant_vocal is None:
        vosk_candidates = [
            "models/vosk-model-small-fr-0.22", "models/vosk-model-fr-0.22",
            "models/vosk-model-small-en-us-0.15", "models/vosk-model-en-us-0.22",
        ]
        model_path = next((c for c in vosk_candidates if Path(c).exists()), None)
        av = AssistantVocal(model_path)
        st.session_state.assistant_vocal = av
        st.session_state.vocal_ok = av.est_disponible()

    niveau, duree, temperature = afficher_sidebar(tokenizer, modele)

    # ── Onglets ───────────────────────────────────────────────────────────
    tabs = st.tabs([
        "📚 Formation", "💬 Chat IA", "⚡ Temps Réel",
        "🃏 Flashcards", "🎓 Tuteur", "🧠 Cartes",
        "📓 Notebook", "📚 Sources",
    ])

    # ── Onglet 1 : Formation ─────────────────────────────────────────────
    with tabs[0]:
        col_s, col_m = st.columns([2,2])
        with col_s:
            st.markdown("###  Sujet")
            sujet = st.text_input("Sujet",
                                   value=st.session_state.pop("sujet_prefill",""),
                                   placeholder="Python, Django, ML, Marketing, Anglais…",
                                   label_visibility="collapsed")
        with col_m:
            st.markdown("###  Mode")
            mode_label = st.selectbox("Mode", list(MODES.keys()),
                                       label_visibility="collapsed")
        mode = MODES[mode_label]

        _, col_btn, _ = st.columns([2,1,2])
        with col_btn:
            generer = st.button(" GÉNÉRER", type="primary",
                                use_container_width=True)

        if generer:
            if not sujet.strip():
                st.warning("⚠️ Veuillez saisir un sujet.")
            else:
                parler(f"Génération de la formation sur {sujet} via n8n.")
                with st.spinner(f"🚀 n8n Orchestration — {sujet}…"):
                    # 1. Appel Webhook n8n
                    urls_to_try = [
                        "http://localhost:5678/webhook/VHYR02HMTsNjZuGQ/webhook/skillflow-generate",
                        "http://localhost:5678/webhook-test/VHYR02HMTsNjZuGQ/webhook/skillflow-generate"
                    ]
                    payload = {"sujet": sujet, "niveau": niveau, "duree": duree, "langue": "fr"}
                    
                    data = None
                    last_error = None
                    for url in urls_to_try:
                        try:
                            response = requests.post(url, json=payload, timeout=45)
                            if response.status_code == 200:
                                result = response.json()
                                data = result.get("data") or result.get("formation") or result if isinstance(result, dict) else None
                                st.success(f"✅ n8n : Workflow exécuté avec succès (via {url})")
                                break
                            else:
                                last_error = response.status_code
                        except Exception as e:
                            last_error = str(e)
                    
                    if data is None:
                        st.error(f"❌ Erreur n8n (Dernière erreur: {last_error})")
                    
                    # 2. Fallback local si n8n échoue ou renvoie rien
                    if data is None:
                        st.info("🔄 Utilisation du générateur local (fallback)...")
                        source, cle = _resoudre_sujet(sujet.lower().strip())
                        if source == "sujets": data = SUJETS_DATA[cle]
                        elif source == "domaines": data = construire_data_domaine(sujet.strip(), niveau, duree, DOMAINES_ETENDUS[cle])
                        else:
                            data = generer_data_generique(sujet.strip(), niveau, duree)
                            contenu_ia = gen_formation_ia(tokenizer, modele, sujet, niveau, temperature)
                            if contenu_ia: data["description"] += "\n\n" + contenu_ia[:400]
                    
                    ressources = get_ressources(sujet)
                
                data = _sanitize_data(data)
                st.session_state.count += 1
                st.session_state.last_sujet = sujet.strip()
                st.session_state.last_data  = data
                
                # NARRATION VOCALE AUTOMATIQUE
                summary_text = f"Bienvenue dans votre formation sur {sujet}. "
                summary_text += f"Ce cours de niveau {niveau} comporte {len(data.get('chapitres', []))} chapitres. "
                if data.get('chapitres'):
                    summary_text += "Nous aborderons notamment : " + ", ".join([ch['titre'] for ch in data['chapitres'][:2]]) + "."
                
                html_audio = generer_audio_narration(summary_text)
                if html_audio:
                    components.html(html_audio, height=0)
                
                parler("Formation générée avec succès !")
                st.markdown("---")
                
                # Affichage selon le mode
                if mode == "cours":
                    afficher_cours_complet(sujet.strip(), niveau, duree, data)
                elif mode == "exercices":
                    afficher_exercices(sujet.strip(), niveau, data)
                elif mode == "quiz":
                    afficher_quiz(sujet.strip(), niveau, data)
                elif mode == "plan":
                    afficher_plan(sujet.strip(), niveau, duree, data, ressources)
                elif mode == "chapitres_pdf":
                    afficher_chapitres_pdf(sujet.strip(), niveau, duree, data)
                
                # ZONE D'INTERACTION VOCALE (BAS DE PAGE)
                if st.session_state.get("tokenizer") and st.session_state.get("modele"):
                    ui_interaction_vocale_cours(data, st.session_state.tokenizer, st.session_state.modele)
                else:
                    st.info("🎙️ L'interaction vocale sur le cours nécessite le modèle local.")

    # ── Helper ────────────────────────────────────────────────────────────
    def _need_data():
        if not st.session_state.get("last_data"):
            st.info("💡 Générez d'abord une formation dans l'onglet **📚 Formation**.")
            return False
        return True

    # ── Onglet 2 : Chat ───────────────────────────────────────────────────
    with tabs[1]:
        if st.session_state.get("tokenizer") and st.session_state.get("modele"):
            ui_chat(st.session_state.tokenizer, st.session_state.modele)
        else:
            st.warning("💬 Chat IA nécessite le chargement du modèle local.")
            st.info("💡 Vous pouvez toujours utiliser l'onglet **Formation** avec n8n.")

    # ── Onglet 3 : Temps Réel ─────────────────────────────────────────────
    with tabs[2]:
        if st.session_state.get("tokenizer") and st.session_state.get("modele"):
            ui_temps_reel(st.session_state.tokenizer, st.session_state.modele)
        else:
            st.warning("⚡ Temps Réel nécessite le chargement du modèle local.")

    # ── Onglet 4 : Flashcards ─────────────────────────────────────────────
    with tabs[3]:
        if _need_data():
            ui_flashcards(st.session_state.last_sujet,
                          st.session_state.last_data)

    # ── Onglet 5 : Tuteur ─────────────────────────────────────────────────
    with tabs[4]:
        if _need_data():
            if tokenizer and modele:
                ui_tuteur(st.session_state.last_sujet,
                          st.session_state.last_data, tokenizer, modele)
            else:
                st.info("🎓 Tuteur Socratique nécessite PyTorch/Transformers")

    # ── Onglet 6 : Cartes Mentales ────────────────────────────────────────
    with tabs[5]:
        if _need_data():
            if tokenizer and modele:
                ui_cartes_mentales(st.session_state.last_sujet,
                                   st.session_state.last_data, tokenizer, modele)
            else:
                st.info("🧠 Cartes Mentales nécessite PyTorch/Transformers")

    # ── Onglet 7 : Notebook ───────────────────────────────────────────────
    with tabs[6]:
        if _need_data():
            ui_notebook(st.session_state.last_sujet,
                        st.session_state.last_data)

    # ── Onglet 8 : Sources ────────────────────────────────────────────────
    with tabs[7]:
        if _need_data():
            ui_sources(st.session_state.last_sujet,
                       st.session_state.last_data, tokenizer, modele)

    section_aide()
    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:gray;'>"
        "🎯 <b>SkillFlow Formation IA</b> — Vocal + IA Locale + 12 Modes | "
        "100% Gratuit &amp; Offline"
        "</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
