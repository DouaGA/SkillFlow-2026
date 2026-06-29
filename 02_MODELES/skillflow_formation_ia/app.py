#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW FORMATION IA — VERSION MODULAIRE + ASSISTANT VOCAL + IA LOCALE
5 modes : Exercices | Cours complet | Quiz | Plan détaillé | PDFs par chapitre
+ Assistant vocal gratuit (speech recognition) + IA locale (checkpoint-5)
+ Chat IA local : pose des questions, l'IA te répond avec TON modèle

Installation des dépendances vocales :
    pip install speechrecognition pyttsx3 gtts pyaudio requests randfacts
    # Windows : pip install pipwin && pipwin install pyaudio
    # Linux   : sudo apt-get install portaudio19-dev python3-pyaudio
"""

import queue
import time
import io
import json
import re
import os
import tempfile
import threading
from pathlib import Path
from datetime import datetime
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamlit as st
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
# À mettre temporairement après les imports
import os
from pathlib import Path
class awesome_parser:  # type: ignore
    @staticmethod
    def demande_reponse_courte(q): return False
    @staticmethod
    def construire_reponse(q, rep, sujet=""): return rep
    @staticmethod
    def awesome_disponible(): return False
    @staticmethod
    def get_resources_for(s): return {}
st.sidebar.write("🔍 **Diagnostic Vosk**")
model_path = Path("models/vosk-model-small-fr-0.22")
st.sidebar.write(f"Chemin: {model_path}")
st.sidebar.write(f"Existe: {model_path.exists()}")

if model_path.exists():
    st.sidebar.write("✅ Dossier trouvé !")
    st.sidebar.write(f"Contenu: {[f.name for f in model_path.iterdir()]}")
else:
    st.sidebar.write("❌ Dossier non trouvé")
    st.sidebar.write("Chemins alternatifs:")
    for p in [Path("models/"), Path("../models/")]:
        if p.exists():
            st.sidebar.write(f"Dans {p}: {[f.name for f in p.iterdir() if 'vosk' in f.name.lower()]}")
# ==============================================================================
# IMPORTS VOCAUX — chargement optionnel (l'app fonctionne même sans micro)
# ==============================================================================

VOCAL_DISPONIBLE = False
TTS_DISPONIBLE   = False
_engine          = None   # moteur pyttsx3 (partagé, thread-safe via lock)
_engine_lock     = threading.Lock()
# ==============================================================================
# IMPORT DE L'ASSISTANT VOCAL
# ==============================================================================

# ==============================================================================
# IMPORT DE L'ASSISTANT VOCAL
# ==============================================================================
try:
    from modules.vocal import (        # type: ignore
        AssistantVocal,
        analyser_commande_formation,
        detecter_sujet,
        UNIVERSAL_TOPIC_MAP,
    )
    __all__ = ["AssistantVocal", "analyser_commande_formation", "detecter_sujet"]
except ImportError:
    # Fallback si vocal.py pas encore en place
    from modules.vocal import AssistantVocal
try:
    import pyttsx3
    _engine = pyttsx3.init()
    _engine.setProperty('rate', 155)
    _engine.setProperty('volume', 0.92)
    # Chercher une voix française si disponible
    for v in _engine.getProperty('voices'):
        if 'fr' in v.id.lower() or 'french' in v.name.lower():
            _engine.setProperty('voice', v.id)
            break
    TTS_DISPONIBLE = True
except Exception:
    pass

try:
    from gtts import gTTS
    import pygame
    pygame.mixer.init()
    _GTTS_OK = True
except Exception:
    _GTTS_OK = False

try:
    import requests as _requests
    _REQUESTS_OK = True
except ImportError:
    _REQUESTS_OK = False

try:
    import randfacts
    _RANDFACTS_OK = True
except ImportError:
    _RANDFACTS_OK = False

# Clés API (facultatives — l'app fonctionne sans)
NEWS_API_KEY    = os.environ.get("NEWS_API_KEY", "")
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")
# ==============================================================================
# CLASSE ASSISTANT_TEMPS_REEL (À AJOUTER)
# ==============================================================================

class AssistantTempsReel:
    """
    Version temps réel de votre assistant vocal
    Inspiré du code cloud mais adapté pour 100% local
    """
    
    def __init__(self, tokenizer, modele, assistant_vocal):
        self.tokenizer = tokenizer
        self.modele = modele
        self.assistant_vocal = assistant_vocal
        
        # File d'attente pour le streaming
        self.audio_queue = queue.Queue()
        self.is_listening = False
        self.is_speaking = False
        
        # Historique de conversation
        self.conversation = []
        
        # Threads
        self.listen_thread = None
        self.process_thread = None
        
    def start(self):
        """Démarre l'assistant en mode temps réel"""
        self.is_listening = True
        self.listen_thread = threading.Thread(target=self._boucle_ecoute)
        self.process_thread = threading.Thread(target=self._boucle_traitement)
        self.listen_thread.start()
        self.process_thread.start()
        
    def stop(self):
        """Arrête l'assistant"""
        self.is_listing = False
        if self.listen_thread:
            self.listen_thread.join()
        if self.process_thread:
            self.process_thread.join()
    
    def _boucle_ecoute(self):
        """Écoute en continu et détecte les fins de phrase"""
        buffer = []
        silence_duration = 0
        last_speech_time = time.time()
        
        while self.is_listening:
            # Écouter par petits segments
            texte = self.assistant_vocal.ecouter(timeout=1)
            
            if texte:
                buffer.append(texte)
                last_speech_time = time.time()
                silence_duration = 0
                print(f"🎤 Partiel: {texte}")
            else:
                # Détection de silence
                silence_duration = time.time() - last_speech_time
                
                # Si silence > 1.5 secondes ET qu'on a du texte
                if silence_duration > 1.5 and buffer:
                    phrase_complete = " ".join(buffer)
                    self.audio_queue.put({
                        "type": "user",
                        "text": phrase_complete
                    })
                    buffer = []
    
    def _boucle_traitement(self):
        """Traite les phrases et génère des réponses"""
        while self.is_listening:
            try:
                # Attendre un message
                message = self.audio_queue.get(timeout=1)
                
                if message["type"] == "user":
                    # Ajouter à la conversation
                    self.conversation.append({
                        "role": "user",
                        "content": message["text"]
                    })
                    
                    # Générer réponse (dans un thread pour ne pas bloquer)
                    threading.Thread(
                        target=self._generer_et_repondre,
                        args=(message["text"],)
                    ).start()
                    
            except queue.Empty:
                continue
    
    def _generer_et_repondre(self, question):
        """Génère une réponse et la lit"""
        # Construire contexte
        contexte = ""
        for msg in self.conversation[-6:-1]:
            role = "Patient" if msg["role"] == "user" else "Assistant"
            contexte += f"{role}: {msg['content']}\n"
        
        # Générer réponse
        reponse = repondre_ia_locale(
            self.tokenizer, 
            self.modele, 
            question, 
            contexte
        )
        
        # Ajouter à la conversation
        self.conversation.append({
            "role": "assistant",
            "content": reponse
        })
        
        # Lire la réponse
        self.is_speaking = True
        self.assistant_vocal.parler(reponse, async_mode=False)
        self.is_speaking = False
# ==============================================================================
# DÉTECTEUR DE FIN DE PHRASE INTELLIGENT
# ==============================================================================

class DetecteurPhrase:
    """Détecte quand une phrase est terminée"""
    
    def __init__(self):
        self.patterns_fin = [
            r'[.!?]$',                    # Ponctuation
            r'(merci|au revoir|stop)$',    # Mots clés
            r'(oui|non)$',                 # Réponses courtes
            r'(et|donc|mais)$'              # Conjonctions (pas fin)
        ]
        
        self.silence_threshold = 1.5  # secondes
        self.min_words = 3  # mots minimum pour considérer
        
    def est_phrase_terminee(self, texte, silence_duree):
        """Détermine si la phrase est terminée"""
        if not texte:
            return False
            
        mots = texte.strip().split()
        
        # Trop court ?
        if len(mots) < self.min_words:
            return silence_duree > 2.0  # Attendre plus longtemps
        
        # Vérifier ponctuation
        for pattern in self.patterns_fin[:1]:  # Ponctuation d'abord
            if re.search(pattern, texte):
                return True
        
        # Silence prolongé
        if silence_duree > self.silence_threshold:
            return True
            
        return False
# ==============================================================================
# GESTION DES INTERRUPTIONS
# ==============================================================================

class GestionnaireInterruption:
    """Permet à l'utilisateur d'interrompre l'assistant"""
    
    def __init__(self, assistant):
        self.assistant = assistant
        self.interrupt_requested = False
        
    def ecouter_interruption(self):
        """Écoute en continu pendant que l'assistant parle"""
        while self.assistant.is_speaking:
            # Écouter brièvement
            texte = self.assistant.assistant_vocal.ecouter(timeout=0.5)
            
            if texte:
                # Mots d'interruption
                if any(mot in texte.lower() for mot in ["stop", "arrête", "tais-toi"]):
                    self.interrupt_requested = True
                    self.assistant.is_speaking = False
                    print("🛑 Interruption détectée!")
                    break   

# ==============================================================================
# CLASSE AGENT VOCAL (À AJOUTER SI MANQUANTE)
# ==============================================================================

# ==============================================================================
# CLASSE AGENT VOCAL POUR MODE TEMPS RÉEL (À AJOUTER VERS LIGNE 4300)
# ==============================================================================

# ==============================================================================
# CLASSE AGENT VOCAL POUR MODE TEMPS RÉEL (VERSION CORRIGÉE)
# ==============================================================================

class AgentVocal:
    """
    Agent vocal temps réel - Version avec paramètres optimisés
    """
    
    def __init__(self, tokenizer, modele, assistant_vocal):
        self.tokenizer = tokenizer
        self.modele = modele
        self.assistant_vocal = assistant_vocal
    
    # État de l'agent
        self.is_listening = False
        self.is_speaking = False
        self.is_processing = False
    
    # File d'attente
        import queue
        self.transcript_queue = queue.Queue()
        self.response_queue = queue.Queue()
    
    # Historique de conversation
        self.conversation = []
    
    # Threads
        self.listen_thread = None
        self.process_thread = None
        self.speak_thread = None
    
    # ======================================================================
    # PARAMÈTRES AJUSTÉS (CORRECTION)
    # ======================================================================
        self.silence_threshold = 1.5  # Secondes de silence (un peu plus court)
        self.min_phrase_length = 1     # ← CHANGÉ à 1 mot minimum !
        self.timeout_ecoute = 2        # Durée d'écoute par segment
    
        print(f"✅ AgentVocal initialisé (seuil silence: {self.silence_threshold}s, mots min: {self.min_phrase_length})")
    def start(self):
        """Démarre l'agent"""
        if self.is_listening:
            print("⚠️ Agent déjà en cours d'exécution")
            return
        
        self.is_listening = True
        self.is_processing = True
        
        import threading
        
        self.listen_thread = threading.Thread(target=self._listening_loop)
        self.listen_thread.daemon = True
        self.listen_thread.start()
        
        self.process_thread = threading.Thread(target=self._processing_loop)
        self.process_thread.daemon = True
        self.process_thread.start()
        
        self.speak_thread = threading.Thread(target=self._speak_loop)
        self.speak_thread.daemon = True
        self.speak_thread.start()
        
        print("✅ Agent vocal temps réel démarré")
        return True
    
    def stop(self):
        """Arrête l'agent"""
        self.is_listening = False
        self.is_processing = False
        self.is_speaking = False
        print("⏹ Agent vocal arrêté")
    
    def _listening_loop(self):
        """Boucle d'écoute avec meilleure détection"""
        import time
        buffer = []
        last_speech_time = time.time()
        consecutive_silence = 0
        
        while self.is_listening:
            if self.is_speaking:
                time.sleep(0.2)
                continue
            
            try:
                # Écouter avec timeout plus long
                texte = self.assistant_vocal.ecouter(timeout=self.timeout_ecoute)
                
                if texte and len(texte.strip()) > 0:
                    # Du son détecté !
                    buffer.append(texte)
                    last_speech_time = time.time()
                    consecutive_silence = 0
                    print(f"🎤 Partiel: {texte[:50]}...")
                else:
                    # Silence
                    consecutive_silence += 1
                    silence_duration = time.time() - last_speech_time
                    
                    # Si assez de silence ET qu'on a du texte dans le buffer
                    if buffer and silence_duration > self.silence_threshold:
                        # Vérifier que la phrase a une longueur minimale
                        full_text = " ".join(buffer)
                        word_count = len(full_text.split())
                        
                        if word_count >= self.min_phrase_length:
                            print(f"✅ Phrase complète ({word_count} mots): {full_text[:50]}...")
                            self.transcript_queue.put(full_text)
                        else:
                            print(f"⚠️ Phrase trop courte ({word_count} mots), ignorée")
                        
                        buffer = []
                        consecutive_silence = 0
                        
            except Exception as e:
                print(f"❌ Erreur écoute: {e}")
                time.sleep(0.5)
    
    def _processing_loop(self):
        import time
    
    while self.is_processing:
        try:
            text = self.transcript_queue.get(timeout=1)
            
            if not text:
                continue
                
            # Ajouter à l'historique
            self.conversation.append({"role": "user", "content": text})
            
            # =============================================================
            # UTILISER LA VRAIE IA
            # =============================================================
            try:
                # IMPORTANT: Importer ici pour éviter les problèmes de contexte
                from app import repondre_ia_locale
                
                # Contexte pour l'IA (derniers messages)
                contexte = ""
                for msg in self.conversation[-3:-1]:
                    role = "Utilisateur" if msg["role"] == "user" else "Assistant"
                    contexte += f"{role}: {msg['content']}\n"
                
                response = repondre_ia_locale(
                    self.tokenizer, 
                    self.modele, 
                    text, 
                    contexte
                )
                
                print(f"✅ Réponse IA générée ({len(response)} caractères)")
                
            except Exception as e:
                print(f"⚠️ Erreur IA: {e}")
                response = f"J'ai bien reçu: '{text}'. Comment puis-je vous aider?"
            
            # Ajouter à l'historique
            self.conversation.append({
                "role": "assistant", 
                "content": response
            })
            
            # Mettre en file d'attente pour la réponse
            self.response_queue.put(response)
            
        except queue.Empty:
            # Timeout normal, continuer
            continue
        except Exception as e:
            print(f"❌ Erreur processing: {e}")
            time.sleep(0.5)

    def _speak_loop(self):
        """Boucle de réponse vocale"""
        import time
        
        while self.is_listening:
            try:
                response = self.response_queue.get(timeout=1)
                
                if response:
                    self.is_speaking = True
                    
                    # Utiliser l'assistant vocal pour parler
                    if self.assistant_vocal:
                        self.assistant_vocal.parler(response, async_mode=False)
                    else:
                        print(f"🔊 [TTS indisponible] {response[:100]}...")
                    
                    self.is_speaking = False
                    
            except:
                continue
    
    def get_current_time_sync(self):
        """Outil: heure actuelle"""
        from datetime import datetime
        return datetime.now().strftime("%H:%M")
    
# ==============================================================================
# FONCTIONS VOCALES
# ==============================================================================

def parler(texte: str) -> None:
    """Synthèse vocale : pyttsx3 (offline) → gTTS (online) → fallback affichage."""
    if not texte:
        return
    # Affichage dans l'UI quoi qu'il arrive
    st.session_state.setdefault("vocal_log", []).append(f"🗣️ {texte}")

    # pyttsx3 offline (recommandé)
    if TTS_DISPONIBLE and _engine:
        try:
            with _engine_lock:
                _engine.say(texte)
                _engine.runAndWait()
            return
        except Exception:
            pass

    # gTTS + pygame (nécessite internet)
    if _GTTS_OK:
        try:
            tts = gTTS(text=texte, lang='fr', slow=False)
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp:
                chemin = tmp.name
            tts.save(chemin)
            pygame.mixer.music.load(chemin)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            os.unlink(chemin)
            return
        except Exception:
            pass


def ecouter(timeout: int = 6) -> str | None:
    """Reconnaissance vocale Google (fallback si Vosk non dispo)."""
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        r.energy_threshold = 10000
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=1.0)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=8)
        return r.recognize_google(audio, language='fr-FR').lower().strip()
    except Exception:
        return None
 
def init_assistant_vocal():
    """Initialise l'assistant vocal avec mise à jour correcte de session_state"""
    
    # Vérifier que les variables existent (au cas où)
    if "vocal_ok" not in st.session_state:
        st.session_state.vocal_ok = False
    
    if "assistant_vocal" not in st.session_state:
        st.session_state.assistant_vocal = None
    
    # Ne pas réinitialiser si déjà fait
    if st.session_state.assistant_vocal is not None:
        return
    
    # Chercher le modèle Vosk
    possible_paths = [
        Path("models/vosk-model-small-fr-0.22"),
        Path("models/vosk-model-fr-0.22"),
        Path("models/vosk-model-small-en-us-0.15"),
        Path("models/vosk-model-en-us-0.22"),
    ]
    
    model_path = None
    st.session_state.logs_vocaux.append("🔍 Recherche du modèle Vosk...")
    
    for path in possible_paths:
        if path.exists():
            model_path = str(path)
            st.session_state.logs_vocaux.append(f"✅ Modèle trouvé: {path}")
            break
    
    if model_path:
        try:
            from modules.assistant_vocal import AssistantVocal
            st.session_state.assistant_vocal = AssistantVocal(model_path)
            if st.session_state.assistant_vocal.est_disponible():
                st.session_state.vocal_ok = True
                st.session_state.logs_vocaux.append("✅ Assistant vocal prêt !")
            else:
                st.session_state.logs_vocaux.append("⚠️ Assistant vocal partiellement initialisé")
        except Exception as e:
            st.session_state.logs_vocaux.append(f"❌ Erreur initialisation: {e}")
    else:
        st.session_state.logs_vocaux.append("❌ Modèle Vosk non trouvé")

def get_news_fr() -> list[str]:
    if not _REQUESTS_OK or not NEWS_API_KEY:
        return ["⚠️ Clé NewsAPI non configurée"]
    try:
        url = f"https://newsapi.org/v2/top-headlines?country=fr&pageSize=3&apiKey={NEWS_API_KEY}"
        data = _requests.get(url, timeout=5).json()
        if data.get('status') == 'ok':
            return [f"📰 {a['title']}" for a in data['articles'][:3]]
    except Exception:
        pass
    return ["❌ Impossible de récupérer les actualités"]
 
 
def get_meteo(ville: str = "Paris") -> str:
    if not _REQUESTS_OK or not WEATHER_API_KEY:
        return "⚠️ Clé OpenWeatherMap non configurée"
    try:
        url = (f"http://api.openweathermap.org/data/2.5/weather"
               f"?q={ville}&appid={WEATHER_API_KEY}&lang=fr&units=metric")
        d = _requests.get(url, timeout=5).json()
        if d.get('cod') == 200:
            return f"{round(d['main']['temp'])}°C, {d['weather'][0]['description']} à {ville}"
    except Exception:
        pass
    return f"❌ Météo indisponible pour {ville}"
 
 
def get_fait_aleatoire() -> str:
    if _RANDFACTS_OK:
        try:
            return randfacts.getFact()
        except Exception:
            pass
    import random
    faits = [
        "Python a été créé par Guido van Rossum en 1991.",
        "Le premier ordinateur pesait 27 tonnes.",
        "90% des données mondiales ont été créées au cours des 2 dernières années.",
    ]
    return random.choice(faits)
    """Reconnaissance vocale Google (gratuite, nécessite internet)."""
    if not VOCAL_DISPONIBLE:
        return None
    r = sr.Recognizer()
    r.energy_threshold = 10000
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=1.0)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=8)
        texte = r.recognize_google(audio, language='fr-FR')
        return texte.lower().strip()
    except sr.WaitTimeoutError:
        return None
    except sr.UnknownValueError:
        return None
    except Exception:
        return None


def get_news_fr() -> list[str]:
    """Top 3 actualités françaises via NewsAPI (gratuit avec clé)."""
    if not _REQUESTS_OK or not NEWS_API_KEY:
        return ["⚠️ Clé NewsAPI non configurée (variable NEWS_API_KEY)"]
    try:
        url = f"https://newsapi.org/v2/top-headlines?country=fr&pageSize=3&apiKey={NEWS_API_KEY}"
        data = _requests.get(url, timeout=5).json()
        if data.get('status') == 'ok':
            return [f"📰 {a['title']}" for a in data['articles'][:3]]
    except Exception:
        pass
    return ["❌ Impossible de récupérer les actualités"]


def get_meteo(ville: str = "Paris") -> str:
    """Météo via OpenWeatherMap (gratuit avec clé)."""
    if not _REQUESTS_OK or not WEATHER_API_KEY:
        return "⚠️ Clé OpenWeatherMap non configurée (variable WEATHER_API_KEY)"
    try:
        url = (f"http://api.openweathermap.org/data/2.5/weather"
               f"?q={ville}&appid={WEATHER_API_KEY}&lang=fr&units=metric")
        d = _requests.get(url, timeout=5).json()
        if d.get('cod') == 200:
            t   = round(d['main']['temp'])
            desc = d['weather'][0]['description']
            return f"{t}°C, {desc} à {ville}"
    except Exception:
        pass
    return f"❌ Météo indisponible pour {ville}"


def get_fait_aleatoire() -> str:
    if _RANDFACTS_OK:
        try:
            return randfacts.getFact()
        except Exception:
            pass
    faits = [
        "Python a été créé par Guido van Rossum en 1991.",
        "Le premier ordinateur pesait 27 tonnes.",
        "Il y a plus de lignes de code dans Windows 10 que d'étoiles dans la Voie Lactée.",
        "Le bug informatique vient d'un vrai insecte (papillon de nuit) trouvé en 1947.",
        "90% des données mondiales ont été créées au cours des 2 dernières années.",
    ]
    import random
    return random.choice(faits)


# ==============================================================================
# ASSISTANT IA LOCAL — utilise directement le checkpoint-5
# ==============================================================================
# ==============================================================================
# FONCTION repondre_ia_locale() CORRIGÉE (vers ligne 250)
# ==============================================================================

def repondre_ia_locale(tokenizer, modele, question: str, contexte: str = "") -> str:
    """Génère une réponse COMPLÈTE avec l'IA locale"""
    if tokenizer is None or modele is None:
        return "⚠️ Modèle non chargé."
    
    prompt = f"Tu es SkillFlow, expert pédagogique. Réponds en français de façon détaillée.\n\n{contexte}Question: {question}\n\nRéponse:"
    
    try:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        
        with torch.no_grad():
            outputs = modele.generate(
                **inputs,
                max_new_tokens=700,  # ← AUGMENTER pour des réponses plus longues
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                repetition_penalty=1.15,
                pad_token_id=tokenizer.pad_token_id,
            )
        
        full = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        if "Réponse:" in full:
            reponse = full.split("Réponse:")[-1].strip()
        else:
            reponse = full[len(prompt):].strip()
        
        return reponse if reponse else "Je n'ai pas pu générer de réponse."
    
    except Exception as e:
        return f"❌ Erreur: {str(e)}"
    
def générer_reponse_par_defaut(question: str) -> str:
    """
    Génère une réponse par défaut quand le modèle échoue
    """
    question_lower = question.lower()
    
    # Réponses pré-définies pour les sujets courants
    if "machine learning" in question_lower:
        return """Le **Machine Learning** (apprentissage automatique) est un sous-domaine de l'intelligence artificielle qui permet aux ordinateurs d'apprendre à partir de données sans être explicitement programmés.

**Types principaux :**
- 🔹 **Supervisé** : apprentissage avec des données étiquetées (classification, régression)
- 🔹 **Non supervisé** : découverte de patterns sans étiquettes (clustering)
- 🔹 **Par renforcement** : apprentissage par essais/erreurs avec récompenses

**Applications courantes :**
- Reconnaissance d'images
- Traitement du langage naturel
- Systèmes de recommandation
- Détection de fraudes

**Bibliothèques Python populaires :** scikit-learn, TensorFlow, PyTorch"""
    
    elif "python" in question_lower:
        return "Python est un langage de programmation interprété, multi-paradigme. Il est plébiscité pour sa syntaxe claire et sa riche bibliothèque standard."
    
    elif "django" in question_lower:
        return "Django est un framework web Python de haut niveau qui encourage un développement rapide et une conception propre et pragmatique."
    
    else:
        return f"Je n'ai pas pu générer une réponse détaillée pour votre question sur '{question}'. Pouvez-vous reformuler ou préciser votre demande ?"
        
# ==============================================================================
# FONCTION DE LECTURE VOCALE DES RÉPONSES
# ==============================================================================

# ==============================================================================
# FONCTION DE LECTURE VOCALE (À AJOUTER DANS VOTRE CODE)
# ==============================================================================

# ==============================================================================
# FONCTION lire_reponse_vocalement() CORRIGÉE (vers ligne 950)
# ==============================================================================

# Ajoutez ce code TEMPORAIREMENT dans lire_reponse_vocalement() pour debug
def lire_reponse_vocalement(reponse: str, async_mode: bool = True) -> None:
    """Version CORRIGÉE avec gestion complète des périphériques audio et nettoyage des ressources"""
    import sys
    import os
    
    if not reponse or not reponse.strip():
        return
    
    # Nettoyage du texte
    texte = reponse
    texte = re.sub(r'https?://\S+', '', texte)
    texte = re.sub(r'```[\s\S]*?```', ' exemple de code. ', texte)
    texte = re.sub(r'`[^`]+`', '', texte)
    texte = re.sub(r'[─═•·▶◀→←✅❌⚠️🔗📂🎯🔊🎤📚💡🧠👤🤖#*_]', '', texte)
    texte = re.sub(r'\s+', ' ', texte).strip()
    
    # Limite raisonnable
    if len(texte) > 3000:
        texte = texte[:3000].rsplit('.', 1)[0] + '.'
    
    print(f"\n{'='*60}")
    print(f"🔊 TENTATIVE DE LECTURE VOCALE")
    print(f"📝 Texte: {len(texte)} caractères")
    print(f"{'='*60}")
    
    # =========================================================================
    # MÉTHODE 1: pyttsx3 avec gestion complète Windows
    # =========================================================================
    engine = None  # Initialiser pour le finally
    pythoncom_initialized = False
    
    try:
        import pyttsx3
        import pythoncom
        
        # Initialiser COM (obligatoire sous Windows)
        pythoncom.CoInitialize()
        pythoncom_initialized = True
        
        # Créer le moteur
        engine = pyttsx3.init()
        
        # Configuration de base
        engine.setProperty('rate', 150)      # Vitesse
        engine.setProperty('volume', 1.0)    # Volume max
        
        # Lister et choisir la meilleure voix
        voices = engine.getProperty('voices')
        french_voice_found = False
        
        print("\n🔍 Voix disponibles:")
        for i, voice in enumerate(voices):
            print(f"  {i}: {voice.name}")
            print(f"     ID: {voice.id}")
            print(f"     Langues: {voice.languages}")
            
            # Chercher une voix française
            if ('fr' in voice.id.lower() or 
                'french' in voice.name.lower() or 
                'français' in voice.name.lower()):
                engine.setProperty('voice', voice.id)
                french_voice_found = True
                print(f"  ✅ VOIX FRANÇAISE SÉLECTIONNÉE: {voice.name}")
        
        # Si pas de voix française, prendre la première
        if not french_voice_found and voices:
            engine.setProperty('voice', voices[0].id)
            print(f"  ⚠️ Utilisation de la voix par défaut: {voices[0].name}")
        
        print("\n🔊 Début de la lecture...")
        
        # Lecture SYNCHRONE (bloquante)
        engine.say(texte)
        engine.runAndWait()
        
        print("✅ Lecture terminée avec succès!")
        
    except Exception as e:
        print(f"❌ Erreur pyttsx3: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # =====================================================================
        # NETTOYAGE DES RESSOURCES (AJOUT CRITIQUE)
        # =====================================================================
        print("🧹 Nettoyage des ressources...")
        
        # Nettoyer le moteur pyttsx3
        if engine is not None:
            try:
                engine.stop()
                print("  ✅ Moteur pyttsx3 arrêté")
            except Exception as e:
                print(f"  ⚠️ Erreur arrêt moteur: {e}")
        
        # Nettoyer COM
        if pythoncom_initialized:
            try:
                pythoncom.CoUninitialize()
                print("  ✅ COM désinitialisé")
            except Exception as e:
                print(f"  ⚠️ Erreur désinitialisation COM: {e}")
    
    # =========================================================================
    # MÉTHODE 2: gTTS (fallback) - AVEC SON PROPRE NETTOYAGE
    # =========================================================================
    try:
        print("\n🔄 Tentative avec gTTS...")
        from gtts import gTTS
        import pygame
        import tempfile
        import os
        
        # Initialiser pygame mixer
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Créer le fichier audio
        tts = gTTS(text=texte, lang='fr', slow=False)
        
        chemin = None
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp:
            chemin = tmp.name
        
        print(f"📁 Fichier temporaire: {chemin}")
        tts.save(chemin)
        
        # Jouer l'audio
        pygame.mixer.music.load(chemin)
        pygame.mixer.music.play()
        
        # Attendre la fin
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
        
        print("✅ Lecture gTTS terminée")
        
        # =====================================================================
        # NETTOYAGE DES RESSOURCES gTTS
        # =====================================================================
        try:
            pygame.mixer.music.unload()
            if chemin and os.path.exists(chemin):
                os.unlink(chemin)
                print(f"  ✅ Fichier temporaire supprimé: {chemin}")
        except Exception as e:
            print(f"  ⚠️ Erreur nettoyage gTTS: {e}")
        
        return
        
    except Exception as e:
        print(f"❌ Erreur gTTS: {e}")
    
    # =========================================================================
    # MÉTHODE 3: Message dans la console (dernier recours)
    # =========================================================================
    print(f"\n🗣️ [AUDIO INDISPONIBLE] Texte à lire:")
    print(f"{texte[:200]}...")

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, PageBreak, HRFlowable)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from pptx import Presentation
from pptx.util import Inches, Pt

# ==============================================================================
# CONFIGURATION GLOBALE
# ==============================================================================

st.set_page_config(
    page_title="SkillFlow Formation IA",
    page_icon="🎯",
    layout="wide",
)

DOSSIER_MODELE    = Path("models/checkpoint-5")
DOSSIER_PROCESSED = Path("data/01_processed")
DOSSIER_RAW       = Path("data/00_raw")
DOSSIER_SORTIE    = Path("data/00_raw/formations_entreprise")
DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)

# Modes disponibles
MODES = {
    "📖 Cours Complet":         "cours",
    "🏋️ Exercices":             "exercices",
    "❓ Quiz":                   "quiz",
    "🗓️ Plan Détaillé":         "plan",
    "📚 PDFs par Chapitre":     "chapitres_pdf",
}

RESSOURCES_GENERIQUES = {
    "docs":          "https://www.google.com/search?q={sujet}+documentation",
    "tutoriel":      "https://www.google.com/search?q={sujet}+tutorial",
    "exercices":     "https://www.google.com/search?q={sujet}+exercises",
    "video":         "https://www.youtube.com/results?search_query={sujet}+tutorial",
    "livre":         "https://www.google.com/search?q={sujet}+book",
    "certification": "https://www.google.com/search?q={sujet}+certification",
}

# ==============================================================================
# BASE DE DONNÉES DE FORMATIONS
# ==============================================================================

SUJETS_DATA = {
    "django": {
        "titre": "DJANGO — Framework Web Python",
        "description": "Framework web Python haute productivité, basé sur le pattern MVT. Utilisé par Instagram, Pinterest, Mozilla, NASA.",
        "chapitres": [
            {
                "titre": "Installation, Projet et Architecture MVT",
                "sections": [
                    ("Qu'est-ce que Django ?",
                     "Django est un framework web Python open-source créé en 2005, basé sur le pattern "
                     "MVT (Model-View-Template). Il fournit tout le nécessaire : ORM, admin automatique, "
                     "authentification, formulaires, migrations, protection CSRF. Utilisé par Instagram, "
                     "Pinterest, Mozilla, Disqus et la NASA.",
                     "python -m venv venv\nsource venv/bin/activate\npip install django pillow\n"
                     "django-admin startproject monsite .\npython manage.py startapp blog\n"
                     "python manage.py runserver\n# → http://127.0.0.1:8000/"),
                    ("Structure d'un projet Django",
                     "Un projet Django contient un fichier manage.py et un dossier de configuration. "
                     "Chaque fonctionnalité est isolée dans une application (app). "
                     "INSTALLED_APPS dans settings.py liste toutes les apps actives.",
                     "# monsite/settings.py\nINSTALLED_APPS = [\n"
                     "    'django.contrib.admin',\n    'django.contrib.auth',\n"
                     "    'django.contrib.contenttypes',\n    'django.contrib.sessions',\n"
                     "    'django.contrib.messages',\n    'django.contrib.staticfiles',\n"
                     "    'blog',  # votre application\n]\n\n"
                     "DATABASES = {\n    'default': {\n        'ENGINE': 'django.db.backends.sqlite3',\n"
                     "        'NAME': BASE_DIR / 'db.sqlite3',\n    }\n}\n\n"
                     "LANGUAGE_CODE = 'fr-fr'\nTIME_ZONE = 'Europe/Paris'\n"
                     "STATIC_URL = '/static/'\nMEDIA_URL = '/media/'\nMEDIA_ROOT = BASE_DIR / 'media'"),
                ],
                "exercices": [
                    {
                        "titre": "Créer un projet Django avec une app 'catalogue'",
                        "difficulte": "Débutant",
                        "duree": "30 min",
                        "enonce": (
                            "1. Créer un environnement virtuel et installer Django\n"
                            "2. Créer le projet : django-admin startproject boutique .\n"
                            "3. Créer l'app : python manage.py startapp catalogue\n"
                            "4. Enregistrer l'app dans INSTALLED_APPS\n"
                            "5. Lancer le serveur et vérifier http://127.0.0.1:8000/"
                        ),
                        "solution": (
                            "python -m venv venv && source venv/bin/activate\n"
                            "pip install django\n"
                            "django-admin startproject boutique .\n"
                            "python manage.py startapp catalogue\n"
                            "# Dans boutique/settings.py → INSTALLED_APPS ajouter 'catalogue'\n"
                            "python manage.py migrate\n"
                            "python manage.py createsuperuser\n"
                            "python manage.py runserver"
                        ),
                    },
                    {
                        "titre": "Configuration settings.py pour la production",
                        "difficulte": "Intermédiaire",
                        "duree": "45 min",
                        "enonce": (
                            "1. Séparer settings en base.py, dev.py, prod.py\n"
                            "2. Utiliser les variables d'environnement pour SECRET_KEY\n"
                            "3. Configurer ALLOWED_HOSTS, DEBUG=False en prod\n"
                            "4. Configurer la gestion des fichiers statiques"
                        ),
                        "solution": (
                            "# settings/base.py\nimport os\nfrom pathlib import Path\n\n"
                            "BASE_DIR = Path(__file__).resolve().parent.parent.parent\n"
                            "SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'changeme')\n\n"
                            "# settings/dev.py\nfrom .base import *\nDEBUG = True\n"
                            "ALLOWED_HOSTS = ['localhost', '127.0.0.1']\n\n"
                            "# settings/prod.py\nfrom .base import *\nDEBUG = False\n"
                            "ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')\n"
                            "STATIC_ROOT = BASE_DIR / 'staticfiles'"
                        ),
                    },
                ],
                "erreurs": [
                    "Oublier d'enregistrer l'app dans INSTALLED_APPS → les modèles ne sont pas détectés",
                    "Lancer migrate sans makemigrations → la BDD ne correspond pas aux modèles",
                    "Ne pas activer l'environnement virtuel → mauvaise version de Django installée",
                    "Mettre DEBUG=True en production → fuite d'informations sensibles",
                ],
                "objectifs": [
                    "Installer et configurer un projet Django complet",
                    "Comprendre l'architecture MVT",
                    "Créer et enregistrer des applications Django",
                ],
                "concepts_cles": ["manage.py", "settings.py", "INSTALLED_APPS", "MVT", "migrations", "admin"],
            },
            {
                "titre": "Modèles et ORM",
                "sections": [
                    ("Définir des modèles complets",
                     "Chaque classe héritant de models.Model devient une table SQL. "
                     "Les attributs sont des instances de champs (CharField, IntegerField, ForeignKey...). "
                     "La classe Meta configure le tri, le nom de la table, les contraintes.",
                     "from django.db import models\nfrom django.contrib.auth.models import User\n"
                     "from django.utils import timezone\n\nclass Categorie(models.Model):\n"
                     "    nom  = models.CharField(max_length=100, unique=True)\n"
                     "    slug = models.SlugField(max_length=100, unique=True)\n"
                     "    class Meta:\n        ordering = ['nom']\n    def __str__(self):\n        return self.nom\n\n"
                     "class Article(models.Model):\n"
                     "    STATUTS = [('brouillon','Brouillon'),('publie','Publié'),('archive','Archivé')]\n"
                     "    titre    = models.CharField(max_length=200)\n"
                     "    slug     = models.SlugField(unique_for_date='date_publication')\n"
                     "    auteur   = models.ForeignKey(User, on_delete=models.CASCADE, related_name='articles')\n"
                     "    categorie= models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)\n"
                     "    contenu  = models.TextField()\n"
                     "    image    = models.ImageField(upload_to='articles/%Y/%m/', blank=True, null=True)\n"
                     "    date_pub = models.DateTimeField(default=timezone.now)\n"
                     "    statut   = models.CharField(max_length=20, choices=STATUTS, default='brouillon')\n"
                     "    vues     = models.PositiveIntegerField(default=0)\n"
                     "    class Meta:\n        ordering = ['-date_pub']\n"
                     "    def __str__(self):\n        return self.titre"),
                    ("QuerySet et ORM avancé",
                     "Le QuerySet est paresseux (lazy). "
                     "select_related et prefetch_related évitent le problème N+1.",
                     "# CRUD complet\nArticle.objects.create(titre='Test', auteur=user, statut='publie')\n"
                     "Article.objects.all()\nArticle.objects.filter(statut='publie')\n"
                     "Article.objects.get(slug='mon-article')\n"
                     "Article.objects.filter(titre__icontains='django')\n"
                     "Article.objects.filter(vues__gt=100)\n"
                     "Article.objects.select_related('auteur', 'categorie')\n"
                     "Article.objects.prefetch_related('tags')\n"
                     "Article.objects.filter(statut='brouillon').update(statut='archive')"),
                ],
                "exercices": [
                    {
                        "titre": "Créer les modèles Produit, Commande, LigneCommande",
                        "difficulte": "Intermédiaire",
                        "duree": "60 min",
                        "enonce": (
                            "Créer trois modèles liés :\n"
                            "- Produit : nom, prix (DecimalField), stock, categorie\n"
                            "- Commande : client (FK vers User), date (auto), statut\n"
                            "- LigneCommande : commande (FK), produit (FK), quantite\n"
                            "Ajouter une méthode total() sur Commande et sous_total() sur LigneCommande"
                        ),
                        "solution": (
                            "class Produit(models.Model):\n"
                            "    nom   = models.CharField(max_length=200)\n"
                            "    prix  = models.DecimalField(max_digits=10, decimal_places=2)\n"
                            "    stock = models.PositiveIntegerField(default=0)\n"
                            "    def __str__(self): return f'{self.nom} ({self.prix}€)'\n\n"
                            "class Commande(models.Model):\n"
                            "    client = models.ForeignKey(User, on_delete=models.CASCADE)\n"
                            "    date   = models.DateTimeField(auto_now_add=True)\n"
                            "    def total(self): return sum(l.sous_total() for l in self.lignes.all())\n\n"
                            "class LigneCommande(models.Model):\n"
                            "    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='lignes')\n"
                            "    produit  = models.ForeignKey(Produit, on_delete=models.PROTECT)\n"
                            "    quantite = models.PositiveIntegerField()\n"
                            "    def sous_total(self): return self.produit.prix * self.quantite"
                        ),
                    },
                    {
                        "titre": "Requêtes ORM avancées avec select_related",
                        "difficulte": "Avancé",
                        "duree": "45 min",
                        "enonce": (
                            "1. Récupérer toutes les commandes avec infos client et lignes en 1 requête\n"
                            "2. Trouver les 5 produits les plus commandés\n"
                            "3. Calculer le CA total par mois avec annotation\n"
                            "4. Trouver les clients sans commande (EXISTS / annotation)"
                        ),
                        "solution": (
                            "from django.db.models import Sum, Count, F\n\n"
                            "# 1. Commandes optimisées\nCommande.objects.select_related('client').prefetch_related(\n"
                            "    'lignes__produit').all()\n\n"
                            "# 2. Top 5 produits\nProduit.objects.annotate(\n"
                            "    total_vendu=Sum('lignecommande__quantite')\n"
                            ").order_by('-total_vendu')[:5]\n\n"
                            "# 3. CA par mois\nfrom django.db.models.functions import TruncMonth\n"
                            "Commande.objects.annotate(mois=TruncMonth('date')).values('mois').annotate(\n"
                            "    ca=Sum(F('lignes__quantite') * F('lignes__produit__prix'))\n"
                            ").order_by('mois')\n\n"
                            "# 4. Clients sans commande\nfrom django.contrib.auth.models import User\n"
                            "User.objects.filter(commande__isnull=True)"
                        ),
                    },
                ],
                "erreurs": [
                    "Utiliser .get() quand plusieurs objets peuvent correspondre → MultipleObjectsReturned",
                    "Oublier select_related sur des boucles → des centaines de requêtes SQL (N+1)",
                    "Modifier un objet sans appeler .save() → les changements ne sont pas persistés",
                    "Ne pas utiliser update_fields=['champ'] sur .save() → recalcule tout inutilement",
                ],
                "objectifs": [
                    "Définir des modèles Django avec tous types de champs",
                    "Maîtriser le QuerySet API pour des requêtes complexes",
                    "Optimiser les requêtes avec select_related et prefetch_related",
                ],
                "concepts_cles": ["Model", "CharField", "ForeignKey", "QuerySet", "select_related", "migrations"],
            },
            {
                "titre": "Vues, URLs et Templates",
                "sections": [
                    ("Vues FBV et CBV",
                     "Les FBV (Function-Based Views) sont des fonctions simples. "
                     "Les CBV (Class-Based Views) réduisent la répétition pour le CRUD standard.",
                     "# FBV\nfrom django.shortcuts import render, get_object_or_404\n"
                     "from django.contrib.auth.decorators import login_required\n\n"
                     "def liste_articles(request):\n"
                     "    articles = Article.objects.filter(statut='publie').select_related('auteur')\n"
                     "    return render(request, 'blog/liste.html', {'articles': articles})\n\n"
                     "@login_required\ndef creer_article(request):\n"
                     "    if request.method == 'POST':\n        form = ArticleForm(request.POST)\n"
                     "        if form.is_valid():\n            art = form.save(commit=False)\n"
                     "            art.auteur = request.user\n            art.save()\n"
                     "            return redirect(art.get_absolute_url())\n"
                     "    else:\n        form = ArticleForm()\n"
                     "    return render(request, 'blog/form.html', {'form': form})\n\n"
                     "# CBV\nfrom django.views.generic import ListView, DetailView\n\n"
                     "class ArticleListView(ListView):\n    model = Article\n"
                     "    template_name = 'blog/liste.html'\n    context_object_name = 'articles'\n"
                     "    paginate_by = 10\n"
                     "    def get_queryset(self):\n        return Article.objects.filter(statut='publie')"),
                    ("URLs et Templates",
                     "Le fichier urls.py mappe les chemins vers les vues. "
                     "Les templates utilisent {{ variable }} et {% balise %}.",
                     "# blog/urls.py\nfrom django.urls import path\nfrom . import views\n"
                     "app_name = 'blog'\nurlpatterns = [\n"
                     "    path('', views.ArticleListView.as_view(), name='liste'),\n"
                     "    path('<slug:slug>/', views.detail_article, name='detail'),\n"
                     "    path('nouveau/', views.creer_article, name='creer'),\n]\n\n"
                     "# Template base.html\n{% load static %}\n<!DOCTYPE html>\n<html lang='fr'>\n"
                     "<head><title>{% block title %}Mon Site{% endblock %}</title></head>\n"
                     "<body>\n  {% block content %}{% endblock %}\n</body></html>\n\n"
                     "# Template liste.html\n{% extends 'base.html' %}\n{% block content %}\n"
                     "{% for article in articles %}\n  <h2><a href='{{ article.get_absolute_url }}'>{{ article.titre }}</a></h2>\n"
                     "  <p>{{ article.resume|truncatewords:30 }}</p>\n{% empty %}\n  <p>Aucun article.</p>\n{% endfor %}\n{% endblock %}"),
                ],
                "exercices": [
                    {
                        "titre": "Vue liste + détail avec pagination",
                        "difficulte": "Intermédiaire",
                        "duree": "60 min",
                        "enonce": (
                            "1. Créer une ListView paginée (10 éléments/page) pour les articles publiés\n"
                            "2. Créer une DetailView avec compteur de vues\n"
                            "3. Configurer les URLs avec namespace 'blog'\n"
                            "4. Créer les templates avec héritage de base.html"
                        ),
                        "solution": (
                            "# views.py\nclass ArticleListView(ListView):\n"
                            "    queryset = Article.objects.filter(statut='publie')\n"
                            "    template_name = 'blog/liste.html'\n    paginate_by = 10\n\n"
                            "def detail_article(request, slug):\n"
                            "    article = get_object_or_404(Article, slug=slug, statut='publie')\n"
                            "    article.incrementer_vues()\n"
                            "    return render(request, 'blog/detail.html', {'article': article})\n\n"
                            "# urls.py\napp_name = 'blog'\nurlpatterns = [\n"
                            "    path('', ArticleListView.as_view(), name='liste'),\n"
                            "    path('<slug:slug>/', views.detail_article, name='detail'),\n]\n\n"
                            "# liste.html — pagination\n{% if is_paginated %}\n"
                            "  {% if page_obj.has_previous %}<a href='?page={{ page_obj.previous_page_number }}'>←</a>{% endif %}\n"
                            "  Page {{ page_obj.number }} / {{ page_obj.paginator.num_pages }}\n"
                            "  {% if page_obj.has_next %}<a href='?page={{ page_obj.next_page_number }}'>→</a>{% endif %}\n{% endif %}"
                        ),
                    },
                    {
                        "titre": "Formulaire de création d'article avec validation",
                        "difficulte": "Avancé",
                        "duree": "90 min",
                        "enonce": (
                            "1. Créer ArticleForm héritant de ModelForm\n"
                            "2. Ajouter validation personnalisée (titre unique, contenu > 100 chars)\n"
                            "3. Vue creer_article avec @login_required\n"
                            "4. Gérer l'upload d'image et la génération de slug automatique"
                        ),
                        "solution": (
                            "# forms.py\nfrom django import forms\nfrom django.utils.text import slugify\n\n"
                            "class ArticleForm(forms.ModelForm):\n    class Meta:\n"
                            "        model = Article\n        fields = ['titre', 'contenu', 'categorie', 'image', 'statut']\n\n"
                            "    def clean_titre(self):\n        titre = self.cleaned_data['titre']\n"
                            "        if Article.objects.filter(titre=titre).exists():\n"
                            "            raise forms.ValidationError('Ce titre existe déjà.')\n"
                            "        return titre\n\n"
                            "    def clean_contenu(self):\n        contenu = self.cleaned_data['contenu']\n"
                            "        if len(contenu) < 100:\n"
                            "            raise forms.ValidationError('Le contenu doit faire au moins 100 caractères.')\n"
                            "        return contenu\n\n"
                            "    def save(self, commit=True):\n        instance = super().save(commit=False)\n"
                            "        if not instance.slug:\n"
                            "            instance.slug = slugify(instance.titre)\n"
                            "        if commit: instance.save()\n        return instance"
                        ),
                    },
                ],
                "erreurs": [
                    "Oublier le namespace dans include() → noms d'URL en conflit",
                    "Utiliser {{ variable }} au lieu de {% balise %} → erreur de syntaxe template",
                    "Ne pas appeler as_view() sur une CBV → TypeError",
                    "Oublier enctype='multipart/form-data' sur un formulaire avec upload → fichiers non reçus",
                ],
                "objectifs": [
                    "Créer des vues FBV et CBV pour le CRUD",
                    "Configurer les URLs avec namespaces",
                    "Construire des templates avec héritage",
                ],
                "concepts_cles": ["FBV", "CBV", "ListView", "DetailView", "urls.py", "templates", "forms"],
            },
            {
                "titre": "Authentification, Admin et Déploiement",
                "sections": [
                    ("Système d'authentification Django",
                     "Django fournit un système d'auth complet : login, logout, register, "
                     "gestion des permissions, groupes. Tout est configurable.",
                     "# urls.py principal\nfrom django.contrib.auth import views as auth_views\n\n"
                     "urlpatterns += [\n    path('login/', auth_views.LoginView.as_view(\n"
                     "        template_name='auth/login.html'), name='login'),\n"
                     "    path('logout/', auth_views.LogoutView.as_view(), name='logout'),\n"
                     "    path('password-change/', auth_views.PasswordChangeView.as_view(), name='pwd_change'),\n]\n\n"
                     "# Vue register personnalisée\nfrom django.contrib.auth.forms import UserCreationForm\n\n"
                     "def register(request):\n    if request.method == 'POST':\n"
                     "        form = UserCreationForm(request.POST)\n"
                     "        if form.is_valid():\n            user = form.save()\n"
                     "            login(request, user)\n            return redirect('home')\n"
                     "    else:\n        form = UserCreationForm()\n"
                     "    return render(request, 'auth/register.html', {'form': form})"),
                    ("Admin Django avancé",
                     "L'admin Django est personnalisable : list_display, search_fields, "
                     "list_filter, actions personnalisées.",
                     "from django.contrib import admin\n\n"
                     "@admin.register(Article)\nclass ArticleAdmin(admin.ModelAdmin):\n"
                     "    list_display  = ['titre', 'auteur', 'statut', 'date_pub', 'vues']\n"
                     "    list_filter   = ['statut', 'categorie', 'date_pub']\n"
                     "    search_fields = ['titre', 'contenu', 'auteur__username']\n"
                     "    prepopulated_fields = {'slug': ('titre',)}\n"
                     "    date_hierarchy = 'date_pub'\n"
                     "    ordering = ['-date_pub']\n\n"
                     "    actions = ['publier_articles']\n\n"
                     "    def publier_articles(self, request, queryset):\n"
                     "        queryset.update(statut='publie')\n"
                     "    publier_articles.short_description = 'Publier les articles sélectionnés'"),
                ],
                "exercices": [
                    {
                        "titre": "Système de permissions par rôle",
                        "difficulte": "Avancé",
                        "duree": "90 min",
                        "enonce": (
                            "1. Créer deux groupes : 'Rédacteurs' et 'Modérateurs'\n"
                            "2. Rédacteurs : peuvent créer/modifier leurs propres articles\n"
                            "3. Modérateurs : peuvent publier/archiver tous les articles\n"
                            "4. Décorateur @permission_required sur les vues sensibles\n"
                            "5. Vérification de permission dans les templates"
                        ),
                        "solution": (
                            "# Création des groupes (dans une migration ou script)\n"
                            "from django.contrib.auth.models import Group, Permission\n\n"
                            "redacteurs = Group.objects.create(name='Rédacteurs')\n"
                            "moderateurs = Group.objects.create(name='Modérateurs')\n\n"
                            "# Permissions\nadd_article = Permission.objects.get(codename='add_article')\n"
                            "change_article = Permission.objects.get(codename='change_article')\n"
                            "redacteurs.permissions.add(add_article, change_article)\n\n"
                            "# Vue protégée\nfrom django.contrib.auth.decorators import permission_required\n\n"
                            "@permission_required('blog.add_article', raise_exception=True)\n"
                            "def creer_article(request): ...\n\n"
                            "# Template\n{% if perms.blog.add_article %}\n"
                            "  <a href='{% url \"blog:creer\" %}'>Nouvel article</a>\n{% endif %}"
                        ),
                    },
                    {
                        "titre": "Déploiement sur un serveur Linux avec Gunicorn + Nginx",
                        "difficulte": "Expert",
                        "duree": "120 min",
                        "enonce": (
                            "1. Configurer settings/prod.py (DEBUG=False, ALLOWED_HOSTS, BDD PostgreSQL)\n"
                            "2. Collecter les fichiers statiques : python manage.py collectstatic\n"
                            "3. Configurer Gunicorn comme serveur WSGI\n"
                            "4. Configurer Nginx comme reverse proxy\n"
                            "5. Sécuriser avec HTTPS (Let's Encrypt)"
                        ),
                        "solution": (
                            "# Installation\npip install gunicorn psycopg2-binary\n\n"
                            "# Lancer Gunicorn\ngunicorn monsite.wsgi:application --bind 0.0.0.0:8000 --workers 3\n\n"
                            "# /etc/nginx/sites-available/monsite\nserver {\n"
                            "    listen 80;\n    server_name example.com;\n\n"
                            "    location /static/ {\n        alias /var/www/monsite/staticfiles/;\n    }\n"
                            "    location /media/ {\n        alias /var/www/monsite/media/;\n    }\n"
                            "    location / {\n        proxy_pass http://127.0.0.1:8000;\n"
                            "        proxy_set_header Host $host;\n"
                            "        proxy_set_header X-Real-IP $remote_addr;\n    }\n}\n\n"
                            "# Systemd service pour Gunicorn\n[Unit]\nDescription=Gunicorn monsite\n\n"
                            "[Service]\nUser=www-data\nWorkingDirectory=/var/www/monsite\n"
                            "ExecStart=/var/www/monsite/venv/bin/gunicorn monsite.wsgi:application\n\n"
                            "[Install]\nWantedBy=multi-user.target"
                        ),
                    },
                ],
                "erreurs": [
                    "Laisser DEBUG=True en production → affiche le traceback complet aux visiteurs",
                    "Ne pas collecter les statiques → fichiers CSS/JS introuvables en prod",
                    "Stocker SECRET_KEY en dur dans le code → faille de sécurité critique",
                    "Ne pas configurer CSRF_TRUSTED_ORIGINS en prod → formulaires bloqués",
                ],
                "objectifs": [
                    "Implémenter l'authentification complète (login, logout, register)",
                    "Personnaliser l'interface d'administration Django",
                    "Déployer un projet Django en production",
                ],
                "concepts_cles": ["auth", "login_required", "admin", "permissions", "Gunicorn", "Nginx", "collectstatic"],
            },
        ],
        "quiz": [
            ("Que signifie MVT ?", "Model (données), View (logique métier), Template (présentation HTML). Equivalent du MVC."),
            ("Différence null=True et blank=True ?", "null=True : NULL autorisé en BDD. blank=True : champ vide autorisé dans les formulaires Django."),
            ("Comment récupérer un objet ou renvoyer 404 ?", "get_object_or_404(Model, pk=pk) — lève Http404 si absent."),
            ("À quoi sert select_related() ?", "Optimise les requêtes ForeignKey/OneToOne avec un JOIN SQL. Évite le problème N+1 dans les boucles."),
            ("Différence FBV vs CBV ?", "FBV = fonctions simples et flexibles. CBV = classes réutilisables, idéales pour le CRUD standard."),
            ("Comment protéger une vue aux connectés ?", "@login_required pour FBV, LoginRequiredMixin pour CBV."),
            ("Que fait form.save(commit=False) ?", "Crée l'objet en mémoire sans sauvegarder en BDD. Permet d'ajouter des champs avant le .save() final."),
            ("Comment afficher une URL dans un template ?", "{% url 'blog:detail' slug=article.slug %} — utilise les noms définis dans urls.py."),
            ("Quelle commande crée et applique les migrations ?", "python manage.py makemigrations puis python manage.py migrate."),
            ("Comment lancer les tests Django ?", "python manage.py test ou python manage.py test blog pour une app spécifique."),
            ("Qu'est-ce que le middleware CSRF ?", "Protection contre les attaques Cross-Site Request Forgery. Exige {% csrf_token %} dans les formulaires POST."),
            ("Différence MEDIA et STATIC ?", "STATIC : fichiers CSS/JS/images du code source. MEDIA : fichiers uploadés par les utilisateurs."),
        ],
        "plan_jours": [
            ("Jour 1", "Installation, projet, apps, settings, Hello World", ["python manage.py startproject", "python manage.py runserver", "INSTALLED_APPS"]),
            ("Jour 2", "Modèles, migrations, QuerySet, shell Django", ["makemigrations", "migrate", "shell", "CRUD QuerySet"]),
            ("Jour 3", "Vues FBV/CBV, URLs avec namespaces, routing", ["views.py", "urls.py", "path()", "include()"]),
            ("Jour 4", "Templates : héritage, filtres, tags, contexte", ["{% extends %}", "{% block %}", "{{ var|filter }}", "{% for %}"]),
            ("Jour 5", "Formulaires, validation, login/logout/register", ["ModelForm", "is_valid()", "clean()", "login_required"]),
            ("Jour 6", "Admin avancé, fichiers statiques/media, settings prod", ["admin.register", "collectstatic", "DEBUG=False"]),
            ("Jour 7", "Projet blog complet : modèles + vues + templates + auth + déploiement", ["Gunicorn", "Nginx", "PostgreSQL"]),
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
                     "Python est dynamiquement typé. Les types de base sont int, float, str, bool, list, dict, tuple, set.",
                     "# Variables et types\nnom    = 'Alice'\nage    = 30\nprix   = 19.99\nactif  = True\n\n"
                     "# f-strings (Python 3.6+)\nprint(f'Bonjour {nom}, tu as {age} ans')\n\n"
                     "# Fonctions\ndef calculer_tva(prix, taux=0.20):\n    \"\"\"Calcule le prix TTC.\"\"\"\n"
                     "    return prix * (1 + taux)\n\n"
                     "# Lambda\ndoubler = lambda x: x * 2\n\n"
                     "# Déstructuration\na, b, *reste = [1, 2, 3, 4, 5]  # a=1, b=2, reste=[3,4,5]\n\n"
                     "# Opérateur walrus (Python 3.8+)\nif (n := len(a)) > 10:\n    print(f'Trop long : {n}')"),
                ],
                "exercices": [
                    {
                        "titre": "Calculateur de notes avec statistiques",
                        "difficulte": "Débutant",
                        "duree": "30 min",
                        "enonce": "Créer une fonction qui prend une liste de notes et retourne : moyenne, min, max, médiane, nombre de notes au-dessus de la moyenne",
                        "solution": (
                            "def analyser_notes(notes):\n    if not notes:\n        return None\n"
                            "    notes_triees = sorted(notes)\n    n = len(notes)\n"
                            "    moyenne = sum(notes) / n\n"
                            "    mediane = notes_triees[n//2] if n % 2 else (notes_triees[n//2-1] + notes_triees[n//2]) / 2\n"
                            "    return {\n        'moyenne': round(moyenne, 2),\n"
                            "        'min': min(notes),\n        'max': max(notes),\n"
                            "        'mediane': mediane,\n"
                            "        'au_dessus_moyenne': sum(1 for n in notes if n > moyenne)\n    }\n\n"
                            "notes = [12, 15, 8, 18, 14, 11, 16, 9, 13]\nprint(analyser_notes(notes))"
                        ),
                    },
                    {
                        "titre": "Manipulation de fichiers CSV",
                        "difficulte": "Intermédiaire",
                        "duree": "45 min",
                        "enonce": "Lire un fichier CSV d'employés, filtrer par département, calculer la masse salariale et sauvegarder le résultat",
                        "solution": (
                            "import csv\nfrom pathlib import Path\n\n"
                            "def analyser_employes(fichier_csv, departement):\n"
                            "    employes = []\n    with open(fichier_csv, 'r', encoding='utf-8') as f:\n"
                            "        reader = csv.DictReader(f)\n"
                            "        for row in reader:\n            employes.append(row)\n\n"
                            "    dept_employes = [e for e in employes if e['departement'] == departement]\n"
                            "    masse_salariale = sum(float(e['salaire']) for e in dept_employes)\n\n"
                            "    sortie = Path(f'rapport_{departement}.csv')\n"
                            "    with open(sortie, 'w', newline='', encoding='utf-8') as f:\n"
                            "        writer = csv.DictWriter(f, fieldnames=dept_employes[0].keys())\n"
                            "        writer.writeheader()\n        writer.writerows(dept_employes)\n\n"
                            "    return {'nb': len(dept_employes), 'masse_salariale': masse_salariale}"
                        ),
                    },
                ],
                "erreurs": [
                    "Utiliser == pour comparer à None → utiliser 'is None' ou 'is not None'",
                    "Modifier une liste pendant qu'on l'itère → résultats imprévisibles",
                    "Utiliser des arguments mutables comme valeurs par défaut → def f(lst=[]) : bug classique",
                ],
                "objectifs": [
                    "Maîtriser les types de données Python",
                    "Écrire des fonctions claires et documentées",
                    "Utiliser les structures de contrôle efficacement",
                ],
                "concepts_cles": ["int", "str", "list", "dict", "def", "f-strings", "lambda", "comprehensions"],
            },
            {
                "titre": "Programmation Orientée Objet",
                "sections": [
                    ("Classes et Objets",
                     "Python supporte la POO complète : classes, héritage, encapsulation, polymorphisme, méthodes spéciales.",
                     "class CompteBancaire:\n    taux_interet = 0.02  # attribut de classe\n\n"
                     "    def __init__(self, titulaire, solde=0):\n"
                     "        self.titulaire = titulaire\n        self._solde    = solde  # _: convention 'privé'\n"
                     "        self._historique = []\n\n"
                     "    @property\n    def solde(self): return self._solde\n\n"
                     "    def deposer(self, montant):\n        if montant <= 0: raise ValueError('Montant invalide')\n"
                     "        self._solde += montant\n        self._historique.append(f'+{montant}€')\n\n"
                     "    def retirer(self, montant):\n        if montant > self._solde: raise ValueError('Solde insuffisant')\n"
                     "        self._solde -= montant\n\n"
                     "    def __str__(self): return f'Compte de {self.titulaire} : {self._solde}€'\n"
                     "    def __repr__(self): return f'CompteBancaire({self.titulaire!r}, {self._solde})'"),
                ],
                "exercices": [
                    {
                        "titre": "Système de gestion de bibliothèque",
                        "difficulte": "Intermédiaire",
                        "duree": "90 min",
                        "enonce": (
                            "Créer une bibliothèque avec :\n"
                            "- Classe Livre : titre, auteur, isbn, disponible\n"
                            "- Classe Membre : nom, email, livres_empruntes (max 3)\n"
                            "- Classe Bibliotheque : catalogue, membres, emprunts\n"
                            "- Méthodes : ajouter_livre(), inscrire_membre(), emprunter(), retourner()\n"
                            "- Gestion des erreurs : livre non disponible, quota dépassé"
                        ),
                        "solution": (
                            "from datetime import datetime, timedelta\n\n"
                            "class Livre:\n    def __init__(self, titre, auteur, isbn):\n"
                            "        self.titre = titre\n        self.auteur = auteur\n"
                            "        self.isbn = isbn\n        self.disponible = True\n"
                            "    def __str__(self): return f'{self.titre} — {self.auteur}'\n\n"
                            "class Membre:\n    QUOTA_MAX = 3\n"
                            "    def __init__(self, nom, email):\n"
                            "        self.nom = nom\n        self.email = email\n        self.emprunts = []\n"
                            "    def peut_emprunter(self): return len(self.emprunts) < self.QUOTA_MAX\n\n"
                            "class Bibliotheque:\n    def __init__(self):\n"
                            "        self.catalogue = {}\n        self.membres = {}\n        self.historique = []\n\n"
                            "    def ajouter_livre(self, livre):\n        self.catalogue[livre.isbn] = livre\n\n"
                            "    def emprunter(self, isbn, email):\n"
                            "        livre = self.catalogue.get(isbn)\n"
                            "        membre = self.membres.get(email)\n"
                            "        if not livre: raise ValueError('Livre introuvable')\n"
                            "        if not livre.disponible: raise ValueError('Livre non disponible')\n"
                            "        if not membre.peut_emprunter(): raise ValueError('Quota atteint')\n"
                            "        livre.disponible = False\n        membre.emprunts.append(isbn)\n"
                            "        self.historique.append({'isbn': isbn, 'email': email, 'date': datetime.now()})"
                        ),
                    },
                ],
                "erreurs": [
                    "Oublier 'self' comme premier paramètre des méthodes → TypeError",
                    "Utiliser des attributs de classe mutables partagés entre instances → bugs subtils",
                    "Ne pas appeler super().__init__() dans une sous-classe → attributs du parent manquants",
                ],
                "objectifs": [
                    "Concevoir des classes Python bien structurées",
                    "Utiliser l'héritage et le polymorphisme",
                    "Maîtriser les méthodes spéciales (dunder methods)",
                ],
                "concepts_cles": ["class", "__init__", "self", "héritage", "@property", "__str__", "super()"],
            },
            {
                "titre": "Modules Avancés et Bonnes Pratiques",
                "sections": [
                    ("Gestion des Exceptions et Context Managers",
                     "Python gère les exceptions avec try/except/else/finally. Les context managers (with) garantissent le nettoyage.",
                     "# Exceptions personnalisées\nclass ValidationError(Exception):\n    def __init__(self, champ, message):\n"
                     "        self.champ = champ\n        super().__init__(f'{champ}: {message}')\n\n"
                     "# try/except/else/finally\ntry:\n    result = 10 / diviseur\nexcept ZeroDivisionError:\n"
                     "    print('Division par zéro')\nexcept (TypeError, ValueError) as e:\n"
                     "    print(f'Type invalide: {e}')\nelse:\n    print(f'Résultat: {result}')  # si pas d'exception\n"
                     "finally:\n    print('Toujours exécuté')  # nettoyage\n\n"
                     "# Context manager personnalisé\nfrom contextlib import contextmanager\n\n"
                     "@contextmanager\ndef timer(label):\n    import time\n    debut = time.time()\n    try:\n        yield\n"
                     "    finally:\n        print(f'{label} : {time.time() - debut:.3f}s')\n\n"
                     "with timer('Calcul'):\n    result = sum(range(1_000_000))"),
                ],
                "exercices": [
                    {
                        "titre": "Décorateurs et métaprogrammation",
                        "difficulte": "Avancé",
                        "duree": "60 min",
                        "enonce": (
                            "1. Créer un décorateur @retry(n=3, delay=1) pour réessayer une fonction en cas d'exception\n"
                            "2. Créer un décorateur @cache_result pour mémoriser les résultats\n"
                            "3. Créer un décorateur @validate_types pour vérifier les types des arguments"
                        ),
                        "solution": (
                            "import functools\nimport time\n\n"
                            "def retry(n=3, delay=1, exceptions=(Exception,)):\n"
                            "    def decorator(func):\n        @functools.wraps(func)\n"
                            "        def wrapper(*args, **kwargs):\n            for attempt in range(n):\n"
                            "                try:\n                    return func(*args, **kwargs)\n"
                            "                except exceptions as e:\n"
                            "                    if attempt == n - 1: raise\n"
                            "                    time.sleep(delay)\n        return wrapper\n    return decorator\n\n"
                            "def cache_result(func):\n    cache = {}\n    @functools.wraps(func)\n"
                            "    def wrapper(*args):\n        if args not in cache:\n"
                            "            cache[args] = func(*args)\n        return cache[args]\n    return wrapper\n\n"
                            "@retry(n=3, delay=0.5)\n@cache_result\ndef appel_api(endpoint): ..."
                        ),
                    },
                ],
                "erreurs": [
                    "Attraper Exception de façon trop large → masque les vraies erreurs",
                    "Oublier @functools.wraps dans un décorateur → perd le __name__ et __doc__ de la fonction",
                    "Ne pas fermer les fichiers → fuites de ressources (toujours utiliser 'with open')",
                ],
                "objectifs": [
                    "Gérer les exceptions de manière robuste",
                    "Créer des décorateurs réutilisables",
                    "Utiliser les générateurs et comprehensions avancées",
                ],
                "concepts_cles": ["try/except", "with", "décorateurs", "générateurs", "comprehensions", "functools"],
            },
        ],
        "quiz": [
            ("Différence list et tuple ?", "List : mutable (modifiable), syntaxe []. Tuple : immuable, syntaxe (). Tuples sont plus rapides et hashables."),
            ("Qu'est-ce que GIL ?", "Global Interpreter Lock — verrou Python qui empêche l'exécution parallèle de threads Python. Contourné avec multiprocessing."),
            ("Différence == et 'is' ?", "== compare les valeurs. 'is' compare les références mémoire (identité d'objet). Utiliser 'is' seulement pour None/True/False."),
            ("Qu'est-ce qu'un générateur ?", "Fonction avec 'yield' qui produit des valeurs à la demande sans tout stocker en mémoire. Économique pour les grandes séquences."),
            ("À quoi sert @property ?", "Permet d'accéder à une méthode comme un attribut, avec un getter/setter/deleter. Encapsulation propre."),
            ("Différence *args et **kwargs ?", "*args : arguments positionnels variables (tuple). **kwargs : arguments nommés variables (dict)."),
            ("Qu'est-ce qu'une comprehension ?", "[x*2 for x in range(10) if x%2==0] — liste créée en une ligne. Aussi dict {k:v for k,v in items} et set {x for x}."),
            ("Qu'est-ce que 'with' ?", "Context manager : garantit l'exécution de __exit__ même en cas d'exception. Idéal pour fichiers, connexions BDD, locks."),
            ("Différence deepcopy et copy ?", "copy.copy() : copie superficielle (objets imbriqués partagés). copy.deepcopy() : copie récursive complète."),
            ("Qu'est-ce que __slots__ ?", "Remplace __dict__ par une liste fixe d'attributs. Réduit l'utilisation mémoire des classes avec beaucoup d'instances."),
        ],
        "plan_jours": [
            ("Jour 1", "Variables, types, opérateurs, input/output, f-strings", ["int", "str", "list", "print", "input"]),
            ("Jour 2", "Structures de contrôle, boucles, fonctions, portée", ["if/elif/else", "for", "while", "def", "return"]),
            ("Jour 3", "Listes, tuples, dictionnaires, sets, comprehensions", ["list", "dict", "set", "zip", "enumerate"]),
            ("Jour 4", "POO : classes, objets, héritage, méthodes spéciales", ["class", "__init__", "super()", "@property"]),
            ("Jour 5", "Fichiers, exceptions, modules, packages", ["open()", "try/except", "import", "pathlib"]),
            ("Jour 6", "Décorateurs, générateurs, fonctions avancées", ["@decorator", "yield", "functools", "itertools"]),
            ("Jour 7", "Projet final : application complète avec modules, tests, doc", ["unittest", "pytest", "argparse"]),
        ],
    },
}

# Alias de sujets
# ==============================================================================
# ALIAS + DOMAINES ÉTENDUS — 100+ sujets, tous domaines
# ==============================================================================

# Alias techniques
ALIAS = {
    # Programmation web
    "js": "javascript", "nodejs": "javascript", "node": "javascript",
    "typescript": "javascript", "ts": "javascript",
    "reactjs": "react", "react.js": "react",
    "vuejs": "vue", "vue.js": "vue", "angular": "angular",
    "flask": "python", "fastapi": "python",
    "spring": "java", "spring boot": "java",
    "mysql": "sql", "postgresql": "sql", "postgres": "sql", "sqlite": "sql",
    "mongodb": "nosql", "redis": "nosql", "elasticsearch": "nosql",
    # IA / Data
    "ml": "machine learning", "deep learning": "machine learning",
    "ia": "machine learning", "ai": "machine learning",
    "sklearn": "machine learning", "pandas": "machine learning",
    "tensorflow": "deep learning", "pytorch": "deep learning",
    "nlp": "deep learning", "computer vision": "deep learning",
    "llm": "deep learning", "gpt": "deep learning",
    # DevOps / Cloud
    "docker": "devops", "kubernetes": "devops", "k8s": "devops",
    "ci/cd": "devops", "jenkins": "devops", "github actions": "devops",
    "aws": "cloud", "azure": "cloud", "gcp": "cloud",
    "google cloud": "cloud", "amazon web services": "cloud",
    "terraform": "devops", "ansible": "devops",
    # Business
    "excel": "microsoft excel", "vba": "microsoft excel",
    "powerbi": "power bi", "power bi": "power bi",
    "tableau": "data visualization",
    "gestion de projet": "project management", "pmp": "project management",
    "agile": "project management", "scrum": "project management",
    "kanban": "project management",
    "rh": "ressources humaines", "hr": "ressources humaines",
    "compta": "comptabilité", "accounting": "comptabilité",
    "mkt": "marketing", "digital marketing": "marketing",
    "seo": "marketing", "sem": "marketing", "ads": "marketing",
    # Langues
    "english": "anglais", "english for work": "anglais",
    "español": "espagnol", "spanish": "espagnol",
    "deutsch": "allemand", "german": "allemand",
    # Design
    "ui": "ux/ui design", "ux": "ux/ui design", "figma": "ux/ui design",
    "adobe": "graphic design", "photoshop": "graphic design",
    "illustrator": "graphic design",
    # Sciences
    "physique": "physique", "chimie": "chimie", "bio": "biologie",
    "maths": "mathématiques", "statistics": "statistiques", "stats": "statistiques",
    "finance": "finance", "économie": "économie", "economy": "économie",
}

# Catalogue étendu de domaines — structure légère pour 100+ sujets
# Chaque domaine a : description, chapitres (4), objectifs, quiz (10), plan (7j)
DOMAINES_ETENDUS = {
    # ════════════════════════════════
    # DÉVELOPPEMENT WEB & MOBILE
    # ════════════════════════════════
    "vue": {
        "domaine": "Développement Web",
        "icone": "⚡",
        "description": "Framework JavaScript progressif pour construire des interfaces utilisateur réactives. Léger, flexible et facile à apprendre.",
        "prerequis": "HTML, CSS, JavaScript de base",
        "debouches": ["Développeur Frontend", "Développeur Full-Stack", "Architecte Vue.js"],
        "chapitres_titres": [
            "Installation, syntaxe et composants Vue 3",
            "Réactivité, Composition API et Pinia (state management)",
            "Vue Router, composants avancés et transitions",
            "Tests, optimisation et déploiement production",
        ],
        "competences": [
            "Créer des composants Vue 3 avec Composition API",
            "Gérer l'état global avec Pinia",
            "Implémenter la navigation avec Vue Router",
            "Optimiser et déployer une application Vue",
        ],
        "outils": ["Vue 3", "Vite", "Pinia", "Vue Router", "Vitest", "Nuxt.js"],
        "exercices_types": [
            "Todo App réactive avec Composition API",
            "Dashboard avec gestion d'état Pinia",
            "SPA avec routing et authentification",
            "Application e-commerce complète",
        ],
        "quiz_qa": [
            ("Différence Options API vs Composition API ?",
             "Options API : structure par options (data, methods, computed). Composition API (Vue 3) : logique organisée par fonctionnalité avec setup(), ref(), reactive(). Plus flexible et réutilisable."),
            ("À quoi sert ref() ?",
             "Crée une valeur réactive pour les types primitifs. Accès via .value en JS, directement dans le template."),
            ("Différence ref() et reactive() ?",
             "ref() : pour primitifs (string, number, boolean). reactive() : pour objets/tableaux. ref() retourne un objet avec .value, reactive() retourne un proxy de l'objet."),
            ("Qu'est-ce que Pinia ?",
             "Store officiel Vue 3, successeur de Vuex. Plus simple, compatible TypeScript, sans mutations. Stores définis avec defineStore()."),
            ("À quoi sert computed() ?",
             "Crée une valeur dérivée mise en cache. Elle se recalcule uniquement quand ses dépendances changent. Équivalent d'un getter optimisé."),
            ("Différence v-if et v-show ?",
             "v-if : détruit/crée le DOM. v-show : toggle display:none. v-show plus rapide pour toggle fréquent, v-if pour affichage conditionnel rare."),
            ("Qu'est-ce que provide/inject ?",
             "Mécanisme pour partager des données entre composants parents/enfants sans passer par les props à chaque niveau (évite le prop drilling)."),
            ("Cycle de vie Vue 3 ?",
             "onBeforeMount, onMounted, onBeforeUpdate, onUpdated, onBeforeUnmount, onUnmounted. Définis dans setup() avec Composition API."),
            ("Qu'est-ce qu'un composable ?",
             "Fonction commençant par 'use' qui encapsule de la logique réutilisable avec Composition API (ex: useFetch, useAuth)."),
            ("Comment optimiser les perfs Vue ?",
             "v-once pour contenu statique, v-memo pour listes, defineAsyncComponent() pour lazy loading, shallowRef/shallowReactive pour grandes structures."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Setup Vite + Vue 3, premier composant, template syntax, v-bind, v-on"),
            ("Jour 2", "ref(), reactive(), computed(), watch(), Composition API complète"),
            ("Jour 3", "Composants : props, emits, slots, provide/inject, composables"),
            ("Jour 4", "Vue Router : routes, params, guards, navigation programmatique"),
            ("Jour 5", "Pinia : stores, actions, getters, persistance"),
            ("Jour 6", "Tests Vitest, optimisation, lazy loading, code splitting"),
            ("Jour 7", "Projet final : app complète avec Router + Pinia + API REST"),
        ],
    },

    "angular": {
        "domaine": "Développement Web",
        "icone": "🔴",
        "description": "Framework TypeScript complet développé par Google. Architecture MVC stricte, idéal pour grandes applications enterprise.",
        "prerequis": "TypeScript, HTML, CSS",
        "debouches": ["Développeur Angular", "Développeur Enterprise", "Tech Lead Frontend"],
        "chapitres_titres": [
            "Angular CLI, modules, composants et TypeScript",
            "Services, injection de dépendances et RxJS",
            "Routing, formulaires et validation",
            "Tests, lazy loading et déploiement",
        ],
        "competences": [
            "Créer des composants Angular avec TypeScript",
            "Utiliser RxJS et les Observables",
            "Gérer le routing et les formulaires réactifs",
            "Tester avec Jasmine/Karma",
        ],
        "outils": ["Angular 17+", "TypeScript", "RxJS", "Angular CLI", "Jasmine", "NgRx"],
        "exercices_types": [
            "CRUD avec services et HttpClient",
            "Formulaires réactifs avec validation",
            "Authentification JWT avec guards",
            "Application enterprise complète",
        ],
        "quiz_qa": [
            ("Qu'est-ce que l'injection de dépendances Angular ?",
             "Mécanisme qui fournit automatiquement les dépendances (services) aux composants via le constructeur. Géré par l'Injector Angular."),
            ("Différence Observable et Promise ?",
             "Observable (RxJS) : flux de données multiples, annulable, lazy. Promise : une seule valeur future, non annulable, eager."),
            ("Qu'est-ce qu'un module Angular ?",
             "Classe avec @NgModule qui regroupe composants, directives, pipes et services liés. AppModule est le module racine."),
            ("Différence ngOnInit et constructor ?",
             "Constructor : initialisation TS basique, injection de deps. ngOnInit : initialisation Angular, accès aux @Input, appels API."),
            ("Qu'est-ce que le Change Detection ?",
             "Mécanisme qui détecte les changements de données et met à jour le DOM. Deux stratégies : Default (vérifie tout) et OnPush (vérifie si Input change)."),
            ("À quoi sert async pipe ?",
             "Souscrit automatiquement à un Observable/Promise dans le template et se désabonne à la destruction du composant."),
            ("Qu'est-ce qu'un resolver ?",
             "Guard de routing qui charge des données AVANT la navigation vers une route, évitant les états de chargement dans le composant."),
            ("Différence FormGroup et FormControl ?",
             "FormControl : contrôle un seul champ. FormGroup : regroupe plusieurs FormControl. FormArray : liste dynamique de contrôles."),
            ("Qu'est-ce que NgRx ?",
             "Gestion d'état Redux pour Angular. Store centralisé, Actions, Reducers purs, Effects pour les side effects async."),
            ("Comment optimiser une app Angular ?",
             "OnPush change detection, lazy loading des modules, trackBy dans ngFor, pure pipes, tree shaking, budgets de build."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Angular CLI, structure projet, composants, templates, data binding"),
            ("Jour 2", "Directives (ngIf, ngFor, ngClass), pipes, communication composants"),
            ("Jour 3", "Services, injection de dépendances, HttpClient, RxJS basique"),
            ("Jour 4", "Routing : routes, paramètres, guards, lazy loading"),
            ("Jour 5", "Formulaires réactifs, validation, formulaires dynamiques"),
            ("Jour 6", "Tests unitaires Jasmine, optimisation, build production"),
            ("Jour 7", "Projet final : application complète avec authentification"),
        ],
    },

    "nosql": {
        "domaine": "Bases de Données",
        "icone": "🍃",
        "description": "Bases de données non-relationnelles : MongoDB, Redis, Elasticsearch. Scalabilité horizontale, flexibilité des schémas.",
        "prerequis": "Notions de base de données, JSON",
        "debouches": ["DBA NoSQL", "Architecte Data", "Backend Developer"],
        "chapitres_titres": [
            "MongoDB : documents, collections, CRUD et agrégations",
            "Redis : cache, pub/sub, structures de données",
            "Elasticsearch : indexation, recherche full-text, agrégations",
            "Architecture NoSQL : choix, patterns, scalabilité",
        ],
        "competences": [
            "Modéliser des données pour MongoDB",
            "Utiliser Redis comme cache et message broker",
            "Indexer et rechercher avec Elasticsearch",
            "Choisir la bonne BDD NoSQL selon le cas d'usage",
        ],
        "outils": ["MongoDB 7+", "Mongoose", "Redis 7", "Elasticsearch 8", "Docker"],
        "exercices_types": [
            "API REST avec MongoDB et Mongoose",
            "Système de cache Redis pour une API",
            "Moteur de recherche Elasticsearch",
            "Architecture hybride SQL + NoSQL",
        ],
        "quiz_qa": [
            ("Différence SQL et NoSQL ?",
             "SQL : schéma fixe, ACID, relations, vertical scaling. NoSQL : schéma flexible, BASE, horizontal scaling. Pas de remplacement, usages différents."),
            ("Quand utiliser MongoDB ?",
             "Documents JSON flexibles, données hiérarchiques, prototypage rapide, catalogues produits, CMS. Éviter pour transactions complexes multi-documents."),
            ("Quand utiliser Redis ?",
             "Cache (sessions, requêtes), compteurs temps réel, pub/sub, leaderboards, rate limiting. Redis est in-memory donc très rapide."),
            ("Qu'est-ce qu'un index MongoDB ?",
             "Structure B-tree qui accélère les requêtes. Sans index = collection scan. Créer sur les champs filtrés/triés fréquemment."),
            ("Différence embedding et referencing MongoDB ?",
             "Embedding : sous-documents imbriqués (1 seule lecture). Referencing : ObjectId vers autre collection (jointure via $lookup). Embedding si données liées toujours lues ensemble."),
            ("Qu'est-ce que le pipeline d'agrégation ?",
             "Suite d'étapes ($match, $group, $sort, $project, $lookup) qui transforment les documents. Équivalent des requêtes SQL complexes."),
            ("TTL en Redis ?",
             "Time To Live : durée de vie d'une clé. EXPIRE key 3600 pour expirer après 1h. Essentiel pour les caches et sessions."),
            ("Qu'est-ce qu'un shard MongoDB ?",
             "Partition horizontale des données sur plusieurs serveurs. Chaque shard contient un sous-ensemble des données. Scale-out pour les très grands volumes."),
            ("Différence replica set et sharding ?",
             "Replica set : haute disponibilité (copies des mêmes données). Sharding : scalabilité (données réparties). Souvent combinés."),
            ("Qu'est-ce qu'Elasticsearch ?",
             "Moteur de recherche distribué basé sur Lucene. Indexe des documents JSON, recherche full-text ultra-rapide, analytics en temps réel."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Introduction NoSQL, MongoDB : installation, CRUD, opérateurs"),
            ("Jour 2", "MongoDB avancé : agrégations, index, schéma design"),
            ("Jour 3", "Mongoose : ODM, modèles, validation, middleware"),
            ("Jour 4", "Redis : structures de données, cache, expiration, pub/sub"),
            ("Jour 5", "Elasticsearch : indexation, mapping, requêtes, agrégations"),
            ("Jour 6", "Architecture : patterns, migration, monitoring, performance"),
            ("Jour 7", "Projet final : backend avec MongoDB + Redis + Elasticsearch"),
        ],
    },

    "devops": {
        "domaine": "DevOps & Infrastructure",
        "icone": "⚙️",
        "description": "Culture, pratiques et outils pour unifier développement et opérations. Docker, Kubernetes, CI/CD, Infrastructure as Code.",
        "prerequis": "Linux de base, notions de réseau",
        "debouches": ["DevOps Engineer", "SRE", "Platform Engineer", "Cloud Architect"],
        "chapitres_titres": [
            "Docker : conteneurs, images, Docker Compose",
            "CI/CD : GitHub Actions, pipelines, tests automatisés",
            "Kubernetes : pods, services, déploiements, Helm",
            "Infrastructure as Code : Terraform, Ansible, monitoring",
        ],
        "competences": [
            "Conteneuriser des applications avec Docker",
            "Créer des pipelines CI/CD automatisés",
            "Orchestrer des conteneurs avec Kubernetes",
            "Gérer l'infrastructure avec Terraform",
        ],
        "outils": ["Docker", "Kubernetes", "GitHub Actions", "Terraform", "Ansible", "Prometheus", "Grafana"],
        "exercices_types": [
            "Dockeriser une app web full-stack",
            "Pipeline CI/CD complet avec tests et déploiement",
            "Déploiement Kubernetes avec auto-scaling",
            "Infrastructure cloud avec Terraform",
        ],
        "quiz_qa": [
            ("Différence VM et conteneur ?",
             "VM : OS complet virtualisé, lourd (Go). Conteneur : partage le kernel host, léger (Mo), démarrage rapide. Docker utilise les namespaces et cgroups Linux."),
            ("Qu'est-ce qu'un Dockerfile ?",
             "Fichier de configuration pour construire une image Docker. Chaque instruction (FROM, RUN, COPY, CMD) crée un layer mis en cache."),
            ("Qu'est-ce que Docker Compose ?",
             "Outil pour définir et lancer des applications multi-conteneurs via un fichier YAML. Idéal pour le développement local (app + BDD + cache)."),
            ("Différence CMD et ENTRYPOINT ?",
             "ENTRYPOINT : commande principale non-overridable facilement. CMD : arguments par défaut, facilement overridables. Souvent combinés."),
            ("Qu'est-ce qu'un Pod Kubernetes ?",
             "Plus petite unité déployable. Contient 1+ conteneurs partageant réseau et stockage. Éphémère, géré par des controllers (Deployment, StatefulSet)."),
            ("Différence Deployment et StatefulSet ?",
             "Deployment : pods sans état, interchangeables, scale facile. StatefulSet : pods avec identité stable, pour BDD et apps stateful."),
            ("Qu'est-ce qu'un Service Kubernetes ?",
             "Abstraction réseau stable pour accéder aux pods. Types : ClusterIP (interne), NodePort (port fixe), LoadBalancer (cloud), Ingress (HTTP)."),
            ("Qu'est-ce que l'Infrastructure as Code ?",
             "Gérer l'infrastructure via du code versionné (Terraform, Ansible). Reproductible, auditable, automatisable. Évite les configurations manuelles."),
            ("Différence Terraform et Ansible ?",
             "Terraform : provisioning d'infrastructure (créer/détruire ressources cloud). Ansible : configuration et déploiement sur serveurs existants."),
            ("Qu'est-ce que le blue-green deployment ?",
             "Deux environnements identiques. Blue = production actuelle. Green = nouvelle version. Bascule instantanée du trafic. Rollback immédiat possible."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Linux essentiel, Docker : images, conteneurs, Dockerfile"),
            ("Jour 2", "Docker Compose, réseaux Docker, volumes, registry"),
            ("Jour 3", "CI/CD : GitHub Actions, tests automatisés, qualité de code"),
            ("Jour 4", "Kubernetes : architecture, pods, deployments, services"),
            ("Jour 5", "Kubernetes avancé : Helm, ConfigMaps, Secrets, HPA"),
            ("Jour 6", "Terraform, Ansible, monitoring Prometheus + Grafana"),
            ("Jour 7", "Projet final : app conteneurisée avec CI/CD + déploiement K8s"),
        ],
    },

    "cloud": {
        "domaine": "Cloud Computing",
        "icone": "☁️",
        "description": "Maîtriser les services cloud AWS, Azure ou GCP. Compute, stockage, bases de données managées, serverless, IAM.",
        "prerequis": "Réseaux de base, Linux",
        "debouches": ["Cloud Architect", "Cloud Engineer", "Solutions Architect"],
        "chapitres_titres": [
            "Fondamentaux Cloud : modèles IaaS/PaaS/SaaS, régions, IAM",
            "Compute & Networking : VM, Load Balancer, VPC, DNS",
            "Stockage & Bases de données managées : S3, RDS, DynamoDB",
            "Serverless, CI/CD cloud et architecture haute disponibilité",
        ],
        "competences": [
            "Déployer des applications sur AWS/Azure/GCP",
            "Configurer le réseau et la sécurité cloud",
            "Utiliser les services managés (BDD, cache, queue)",
            "Architecturer pour la haute disponibilité",
        ],
        "outils": ["AWS / Azure / GCP", "Terraform", "CloudFormation", "Lambda", "S3", "RDS", "CloudWatch"],
        "exercices_types": [
            "Déployer une app web avec load balancer",
            "Architecture serverless avec Lambda + API Gateway",
            "Pipeline MLOps sur cloud",
            "Infrastructure multi-région haute disponibilité",
        ],
        "quiz_qa": [
            ("Différence IaaS, PaaS, SaaS ?",
             "IaaS : infrastructure virtualisée (EC2). PaaS : plateforme gérée (Elastic Beanstalk). SaaS : logiciel complet (Gmail). Plus on monte, moins on gère."),
            ("Qu'est-ce qu'un bucket S3 ?",
             "Stockage objet AWS : fichiers de n'importe quelle taille, durabilité 99.999999999%, accessible via URL. Idéal pour assets statiques, backups, data lake."),
            ("Qu'est-ce que IAM ?",
             "Identity and Access Management : gestion des permissions cloud. Utilisateurs, groupes, rôles, politiques JSON. Principe du moindre privilège."),
            ("Différence horizontal et vertical scaling ?",
             "Vertical : ajouter RAM/CPU à une machine (scale up). Horizontal : ajouter des machines (scale out). Cloud favorise l'horizontal + load balancer."),
            ("Qu'est-ce que le serverless ?",
             "Pas de serveur à gérer. Le cloud exécute du code à la demande (AWS Lambda, Azure Functions). Facturation à l'invocation. Auto-scaling natif."),
            ("Qu'est-ce qu'une VPC ?",
             "Virtual Private Cloud : réseau privé isolé dans le cloud. Subnets publics/privés, security groups, NAT gateway, routage personnalisé."),
            ("Différence RDS et DynamoDB ?",
             "RDS : SQL managé (PostgreSQL, MySQL, Aurora). DynamoDB : NoSQL clé-valeur serverless, scalabilité massive, latence milliseconde."),
            ("Qu'est-ce qu'un CDN ?",
             "Content Delivery Network (CloudFront, Azure CDN) : distribue les contenus statiques depuis des serveurs proches des utilisateurs. Réduit la latence."),
            ("Qu'est-ce que l'auto-scaling ?",
             "Ajuste automatiquement le nombre de serveurs selon la charge (CPU, requêtes). Scale out quand charge ↑, scale in quand charge ↓. Économique et résilient."),
            ("Différence disponibilité zone et région ?",
             "Région : zone géographique (eu-west-1). Availability Zone : datacenter isolé dans la région. Déployer sur plusieurs AZ garantit la haute disponibilité."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Compte cloud, IAM, régions, AZ, services fondamentaux"),
            ("Jour 2", "Compute : VM, auto-scaling, load balancer, images"),
            ("Jour 3", "Réseau : VPC, subnets, security groups, DNS"),
            ("Jour 4", "Stockage : S3, EBS, EFS, Glacier — BDD managées : RDS, DynamoDB"),
            ("Jour 5", "Serverless : Lambda, API Gateway, Step Functions"),
            ("Jour 6", "CI/CD cloud, monitoring CloudWatch, gestion des coûts"),
            ("Jour 7", "Projet final : architecture 3-tiers haute disponibilité sur cloud"),
        ],
    },

    # ════════════════════════════════
    # BUSINESS & MANAGEMENT
    # ════════════════════════════════
    "project management": {
        "domaine": "Management",
        "icone": "📋",
        "description": "Planifier, exécuter et livrer des projets avec succès. Méthodes Agile, Scrum, Kanban, PRINCE2 et outils modernes.",
        "prerequis": "Aucun prérequis technique",
        "debouches": ["Chef de Projet", "Scrum Master", "Product Owner", "PMO"],
        "chapitres_titres": [
            "Fondamentaux : triangle coût/délai/qualité, cycle de vie projet",
            "Agile & Scrum : sprints, ceremonies, backlog, vélocité",
            "Planification : WBS, Gantt, gestion des risques et parties prenantes",
            "Leadership, communication et clôture de projet",
        ],
        "competences": [
            "Planifier un projet avec WBS et Gantt",
            "Animer des sprints Scrum efficaces",
            "Gérer les risques et parties prenantes",
            "Livrer dans les délais et budget",
        ],
        "outils": ["Jira", "Trello", "Asana", "MS Project", "Confluence", "Miro", "Monday.com"],
        "exercices_types": [
            "Créer un backlog produit priorisé",
            "Planifier un sprint de 2 semaines",
            "Analyse et matrice des risques",
            "Plan de communication projet",
        ],
        "quiz_qa": [
            ("Triangle de contraintes projet ?",
             "Scope, Time, Cost — la triple contrainte. Changer l'un impacte les deux autres. La qualité est souvent ajoutée comme 4ème dimension."),
            ("Différence Agile et Waterfall ?",
             "Waterfall : séquentiel, phases fixes, peu flexible. Agile : itératif, adaptatif, livraisons fréquentes. Agile mieux pour l'incertitude et l'innovation."),
            ("Qu'est-ce qu'un sprint Scrum ?",
             "Itération de 1-4 semaines avec objectif fixe. Comprend : Sprint Planning, Daily Stand-up, Sprint Review, Retrospective."),
            ("Rôles Scrum ?",
             "Product Owner (priorise le backlog), Scrum Master (facilite, retire les obstacles), Development Team (auto-organisée, livre l'incrément)."),
            ("Différence User Story et tâche ?",
             "User Story : besoin fonctionnel du point de vue utilisateur (En tant que... Je veux... Afin de...). Tâche : action technique pour réaliser la User Story."),
            ("Qu'est-ce que la vélocité ?",
             "Quantité de story points livrée par sprint. Mesure la capacité de l'équipe. Sert à planifier les sprints futurs (stable après 3-4 sprints)."),
            ("Qu'est-ce qu'une rétrospective ?",
             "Cérémonie Scrum de fin de sprint : What went well, What didn't, What to improve. L'équipe s'améliore continuellement."),
            ("Différence Product Backlog et Sprint Backlog ?",
             "Product Backlog : toutes les User Stories du produit, priorisées par le PO. Sprint Backlog : sous-ensemble sélectionné pour le sprint en cours."),
            ("Qu'est-ce que le chemin critique ?",
             "Séquence de tâches la plus longue qui détermine la durée minimale du projet. Tout retard sur le chemin critique retarde le projet."),
            ("Definition of Done ?",
             "Critères qu'un incrément doit satisfaire pour être considéré terminé. Partagée par toute l'équipe, évite les malentendus sur 'fini'."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Fondamentaux projet, parties prenantes, charte de projet"),
            ("Jour 2", "Planification : WBS, Gantt, estimation, budget"),
            ("Jour 3", "Gestion des risques, qualité, communication"),
            ("Jour 4", "Agile : valeurs, principes, User Stories, backlog"),
            ("Jour 5", "Scrum : rôles, ceremonies, sprint planning, daily"),
            ("Jour 6", "Kanban, Lean, outils (Jira/Trello), métriques"),
            ("Jour 7", "Projet final : planifier un projet complet de A à Z"),
        ],
    },

    "marketing": {
        "domaine": "Business & Communication",
        "icone": "📣",
        "description": "Marketing digital moderne : SEO, réseaux sociaux, email marketing, publicité payante, analytics et stratégie de contenu.",
        "prerequis": "Aucun prérequis",
        "debouches": ["Digital Marketer", "Community Manager", "SEO Manager", "Growth Hacker"],
        "chapitres_titres": [
            "Fondamentaux marketing : 4P, personas, funnel, positionnement",
            "SEO & Content Marketing : référencement, copywriting, blog",
            "Réseaux sociaux & publicité payante (Meta Ads, Google Ads)",
            "Email marketing, analytics Google, growth hacking",
        ],
        "competences": [
            "Créer une stratégie marketing digitale complète",
            "Optimiser un site pour le SEO",
            "Créer et analyser des campagnes publicitaires",
            "Mesurer le ROI marketing",
        ],
        "outils": ["Google Analytics 4", "Google Ads", "Meta Ads", "Semrush", "Mailchimp", "Canva", "HubSpot"],
        "exercices_types": [
            "Audit SEO d'un site existant",
            "Calendrier éditorial 30 jours",
            "Campagne Meta Ads de A à Z",
            "Tableau de bord analytics",
        ],
        "quiz_qa": [
            ("Les 4P du marketing ?",
             "Product (produit), Price (prix), Place (distribution), Promotion (communication). Cadre fondamental de toute stratégie marketing."),
            ("Qu'est-ce qu'un persona ?",
             "Représentation semi-fictive du client idéal basée sur des données réelles : démographie, comportements, objectifs, frustrations. Guide les décisions marketing."),
            ("Différence SEO et SEA ?",
             "SEO : référencement naturel (gratuit, long terme, durable). SEA : publicité payante search (Google Ads, immédiat, s'arrête sans budget)."),
            ("Qu'est-ce que le funnel marketing ?",
             "Entonnoir de conversion : Awareness → Interest → Consideration → Intent → Conversion → Loyalty. Chaque étape a ses tactiques."),
            ("Qu'est-ce que le CTR ?",
             "Click-Through Rate : (clics / impressions) × 100. Mesure l'attractivité d'une annonce ou d'un résultat organique. Benchmark : 2-5% pour Google Ads."),
            ("Différence reach et impressions ?",
             "Reach : nombre de personnes uniques touchées. Impressions : nombre total d'affichages (une personne peut voir plusieurs fois). Reach ≤ Impressions."),
            ("Qu'est-ce que le ROAS ?",
             "Return On Ad Spend : revenus générés / budget publicitaire. ROAS de 4 = 4€ gagnés pour 1€ dépensé. Objectif minimum souvent 3-4x."),
            ("Qu'est-ce que l'email marketing ?",
             "Canal direct avec le client. Taux d'ouverture moyen 20-25%. ROI excellent (36$ pour 1$ investi). Clé : segmentation, personnalisation, A/B test."),
            ("KPIs essentiels à suivre ?",
             "Traffic, taux de conversion, CAC (coût acquisition client), LTV (valeur vie client), taux de rebond, positions SEO, engagement social."),
            ("Qu'est-ce que le growth hacking ?",
             "Approche expérimentale de croissance rapide avec budget limité. Tests A/B rapides, viral loops, referral programs, product-led growth."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Stratégie marketing, personas, positionnement, objectifs SMART"),
            ("Jour 2", "SEO : mots-clés, on-page, technique, netlinking"),
            ("Jour 3", "Content marketing : blog, copywriting, calendrier éditorial"),
            ("Jour 4", "Réseaux sociaux : stratégie organique, community management"),
            ("Jour 5", "Publicité payante : Google Ads, Meta Ads, LinkedIn Ads"),
            ("Jour 6", "Email marketing, marketing automation, CRM"),
            ("Jour 7", "Analytics, A/B testing, reporting ROI, growth hacking"),
        ],
    },

    "microsoft excel": {
        "domaine": "Bureautique & Productivité",
        "icone": "📊",
        "description": "Maîtrise complète d'Excel : formules avancées, tableaux croisés dynamiques, macros VBA, Power Query et visualisation.",
        "prerequis": "Utilisation de base d'un ordinateur",
        "debouches": ["Analyste Business", "Contrôleur de Gestion", "Data Analyst", "Assistant Comptable"],
        "chapitres_titres": [
            "Formules essentielles : RECHERCHEV, INDEX/EQUIV, SI imbriqués",
            "Tableaux croisés dynamiques (TCD) et graphiques avancés",
            "Power Query : import, nettoyage et transformation de données",
            "Macros VBA : automatisation et formulaires",
        ],
        "competences": [
            "Maîtriser les formules avancées Excel",
            "Créer des TCD et tableaux de bord",
            "Automatiser avec Power Query et VBA",
            "Analyser et visualiser des données complexes",
        ],
        "outils": ["Excel 365", "Power Query", "Power Pivot", "VBA", "Power BI (optionnel)"],
        "exercices_types": [
            "Tableau de bord commercial avec TCD",
            "Consolidation de fichiers avec Power Query",
            "Macro VBA pour rapport automatique",
            "Modèle financier avec simulation",
        ],
        "quiz_qa": [
            ("Différence RECHERCHEV et INDEX/EQUIV ?",
             "RECHERCHEV : cherche dans la première colonne, retourne vers la droite. INDEX/EQUIV : plus flexible, cherche n'importe où, ne dépend pas de la position de colonne."),
            ("Qu'est-ce qu'une référence absolue ?",
             "Référence fixe avec $ : $A$1 (ligne et colonne fixes), $A1 (colonne fixe), A$1 (ligne fixe). Essentielle pour les formules copiées."),
            ("À quoi sert SIERREUR ?",
             "Capture les erreurs (#N/A, #DIV/0!, #REF!) et retourne une valeur alternative. =SIERREUR(RECHERCHEV(...), 'Non trouvé')."),
            ("Qu'est-ce qu'un TCD ?",
             "Tableau Croisé Dynamique : résume et analyse rapidement de grandes quantités de données. Drag & drop de champs, filtres, sous-totaux automatiques."),
            ("Différence SOMME.SI et SOMME.SI.ENS ?",
             "SOMME.SI : un seul critère. SOMME.SI.ENS : plusieurs critères simultanés. SOMME.SI.ENS(plage_somme; plage1; critère1; plage2; critère2)."),
            ("Qu'est-ce que Power Query ?",
             "Outil ETL intégré Excel : importe données depuis diverses sources, les transforme (nettoie, pivot, fusionne) sans formules. Rafraîchissement automatique."),
            ("Qu'est-ce qu'une macro VBA ?",
             "Code Visual Basic for Applications qui automatise des tâches répétitives. Enregistrement automatique ou écriture manuelle dans l'éditeur VBE."),
            ("Raccourcis essentiels Excel ?",
             "Ctrl+Shift+L (filtres), Ctrl+T (tableau), F4 (répéter/référence absolue), Ctrl+; (date), Alt+= (somme auto), Ctrl+Shift+Fin (sélection fin)."),
            ("Qu'est-ce que XLOOKUP ?",
             "Successeur de RECHERCHEV (Excel 365) : cherche dans n'importe quel sens, gère les erreurs natitement, retourne des plages, syntaxe simplifiée."),
            ("Comment protéger un classeur ?",
             "Révision → Protéger la feuille (mots de passe, cellules verrouillées). Protéger le classeur (structure). Format → Cellules → Protection pour définir les cellules éditables."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Interface, navigation, formules de base, mise en forme"),
            ("Jour 2", "Formules avancées : RECHERCHEV, INDEX/EQUIV, logiques imbriquées"),
            ("Jour 3", "Tableaux, TCD, graphiques dynamiques, slicers"),
            ("Jour 4", "Power Query : import multi-sources, nettoyage, transformation"),
            ("Jour 5", "Fonctions statistiques, financières, texte, date"),
            ("Jour 6", "VBA : macros, procédures, boucles, formulaires"),
            ("Jour 7", "Projet final : tableau de bord complet automatisé"),
        ],
    },

    "comptabilité": {
        "domaine": "Finance & Gestion",
        "icone": "💰",
        "description": "Comptabilité générale, analytique et de gestion. PCG, états financiers, fiscalité et analyse de la performance.",
        "prerequis": "Notions de mathématiques de base",
        "debouches": ["Comptable", "Assistant Comptable", "Contrôleur de Gestion", "Expert-Comptable"],
        "chapitres_titres": [
            "Fondamentaux : plan comptable, débit/crédit, journaux",
            "États financiers : bilan, compte de résultat, tableau de flux",
            "Comptabilité analytique et contrôle de gestion",
            "Fiscalité d'entreprise : TVA, IS, liasse fiscale",
        ],
        "competences": [
            "Enregistrer les opérations courantes en comptabilité",
            "Lire et analyser un bilan et compte de résultat",
            "Calculer les coûts et marges",
            "Gérer la TVA et les déclarations fiscales",
        ],
        "outils": ["Sage", "Ciel Compta", "QuickBooks", "EBP", "Excel"],
        "exercices_types": [
            "Saisie complète d'un mois d'opérations",
            "Établir un bilan et compte de résultat",
            "Calcul de coûts de revient",
            "Déclaration de TVA",
        ],
        "quiz_qa": [
            ("Principe de la partie double ?",
             "Toute opération est enregistrée simultanément au débit d'un compte et au crédit d'un autre. Total débit = Total crédit toujours."),
            ("Différence bilan et compte de résultat ?",
             "Bilan : photo du patrimoine à un instant T (actif/passif). Compte de résultat : film des opérations sur une période (produits - charges = résultat)."),
            ("Différence charge et immobilisation ?",
             "Charge : consommée dans l'exercice, impacte le résultat immédiatement. Immobilisation : utilisée sur plusieurs exercices, amortie progressivement."),
            ("Qu'est-ce que l'amortissement ?",
             "Constatation comptable de la perte de valeur d'une immobilisation dans le temps. Diminue l'actif et constitue une charge (dotation aux amortissements)."),
            ("Fonctionnement de la TVA ?",
             "TVA collectée (sur ventes) - TVA déductible (sur achats) = TVA à payer à l'État. L'entreprise est collecteur pour l'État."),
            ("Différence résultat net et cash flow ?",
             "Résultat : produits - charges (inclut charges non décaissées comme amortissements). Cash flow : entrées - sorties réelles de trésorerie."),
            ("Qu'est-ce que le FDR ?",
             "Fonds de Roulement = Capitaux permanents - Actif immobilisé. Mesure si les ressources stables financent les emplois stables. Doit être positif."),
            ("Qu'est-ce que le BFR ?",
             "Besoin en Fonds de Roulement = Actif circulant - Dettes circulantes. Financement du cycle d'exploitation. Plus le BFR est élevé, plus le besoin de trésorerie est important."),
            ("Qu'est-ce que l'EBE ?",
             "Excédent Brut d'Exploitation = performance opérationnelle brute avant amortissements, intérêts et impôts. Indicateur clé de la rentabilité opérationnelle."),
            ("Différence IS et IR pour une entreprise ?",
             "IS (Impôt sur les Sociétés) : SA, SAS, SARL. Taux 15% ou 25%. IR (Impôt sur le Revenu) : entreprises individuelles, SNC. Bénéfice imposé chez le dirigeant."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Plan comptable général, débit/crédit, premières écritures"),
            ("Jour 2", "Opérations courantes : achats, ventes, banque, caisse"),
            ("Jour 3", "TVA : collectée, déductible, déclaration, régimes"),
            ("Jour 4", "Bilan et compte de résultat : construction et analyse"),
            ("Jour 5", "Amortissements, provisions, régularisations de fin d'exercice"),
            ("Jour 6", "Comptabilité analytique, coûts, marges, tableaux de bord"),
            ("Jour 7", "Révision complète : liasse fiscale et analyse financière"),
        ],
    },

    "ressources humaines": {
        "domaine": "Management & RH",
        "icone": "👥",
        "description": "Gestion complète des ressources humaines : recrutement, formation, paie, droit du travail, GPEC et marque employeur.",
        "prerequis": "Aucun prérequis technique",
        "debouches": ["RH Généraliste", "Responsable Recrutement", "Chargé de Formation", "DRH"],
        "chapitres_titres": [
            "Recrutement : sourcing, entretien, onboarding",
            "Droit du travail : contrats, licenciement, conventions collectives",
            "Formation et développement des compétences (GPEC)",
            "Paie, avantages sociaux et marque employeur",
        ],
        "competences": [
            "Mener un processus de recrutement complet",
            "Appliquer le droit du travail",
            "Construire un plan de formation",
            "Gérer la paie et les avantages",
        ],
        "outils": ["SIRH (SAP, Workday)", "LinkedIn Recruiter", "ATS", "Silae/Sage Paie"],
        "exercices_types": [
            "Fiche de poste et grille d'entretien",
            "Rédiger un contrat de travail CDI",
            "Plan de développement des compétences",
            "Tableau de bord RH avec KPIs",
        ],
        "quiz_qa": [
            ("Différence CDI, CDD et intérim ?",
             "CDI : sans terme fixe, rupture formalisée. CDD : durée limitée (max 18 mois renouvelable une fois), cas limitatifs. Intérim : via agence, tâche précise et temporaire."),
            ("Qu'est-ce que la période d'essai ?",
             "Durée : CDI 2 mois (ouvriers), 3 mois (AM), 4 mois (cadres), renouvelable une fois. Permet à l'employeur et l'employé de tester la relation."),
            ("Différence licenciement économique et personnel ?",
             "Économique : suppressions de postes, difficultés économiques, mutations technologiques. Personnel : faute ou insuffisance professionnelle. Procédures différentes."),
            ("Qu'est-ce que le CSE ?",
             "Comité Social et Économique : instance représentative obligatoire dès 11 salariés. Remplace les DP, CE et CHSCT. Consulté sur les décisions importantes."),
            ("Qu'est-ce que le CPF ?",
             "Compte Personnel de Formation : droits à la formation de chaque salarié (500€/an, max 5000€). Utilisable pour certifications reconnues. Géré sur moncompteformation.fr."),
            ("Différence entretien annuel et professionnel ?",
             "Entretien annuel : évaluation de la performance (non obligatoire légalement). Entretien professionnel : tous les 2 ans (obligatoire), parle perspectives et formation."),
            ("Qu'est-ce que la GPEC ?",
             "Gestion Prévisionnelle des Emplois et Compétences : anticiper les besoins en compétences, adapter les effectifs, développer les talents. Obligatoire > 300 salariés."),
            ("Qu'est-ce que le taux d'absentéisme ?",
             "(Nb jours absents / Nb jours travaillés théoriques) × 100. Indicateur clé de santé sociale. Benchmark : 3-5% en France. Alert au-delà de 6%."),
            ("Qu'est-ce que la marque employeur ?",
             "Réputation de l'entreprise comme employeur : culture, valeurs, conditions de travail. Attire et fidélise les talents. Construite sur la réalité vécue en interne."),
            ("Composantes du salaire brut ?",
             "Salaire de base + primes + avantages en nature - cotisations sociales salariales = salaire net. Charges patronales s'ajoutent au coût employeur total."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Rôle RH, organisation, SIRH, indicateurs RH essentiels"),
            ("Jour 2", "Recrutement : sourcing, sélection, entretien, décision"),
            ("Jour 3", "Intégration, gestion des contrats, droit du travail"),
            ("Jour 4", "Formation : plan, financement, évaluation (Kirkpatrick)"),
            ("Jour 5", "Paie : éléments, déclarations, avantages sociaux"),
            ("Jour 6", "Relations sociales, gestion des conflits, discipline"),
            ("Jour 7", "Projet final : plan RH annuel complet d'une entreprise"),
        ],
    },

    # ════════════════════════════════
    # LANGUES
    # ════════════════════════════════
    "anglais": {
        "domaine": "Langues",
        "icone": "🇬🇧",
        "description": "Anglais professionnel et des affaires : communication écrite, orale, réunions, présentations, emails et negociations.",
        "prerequis": "Niveau A2-B1 minimum",
        "debouches": ["Tout professionnel international", "Préparation TOEIC/TOEFL/IELTS", "Travail à l'étranger"],
        "chapitres_titres": [
            "Business Communication : emails, rapports et présentations",
            "Meetings & Negotiations : phraseologie, argumentation",
            "Small Talk, networking et entretiens d'embauche en anglais",
            "TOEIC/TOEFL : stratégies d'examen et vocabulaire",
        ],
        "competences": [
            "Écrire des emails professionnels efficaces",
            "Participer et animer des réunions en anglais",
            "Négocier et présenter en anglais",
            "Atteindre le score TOEIC 785+",
        ],
        "outils": ["Anki (flashcards)", "Grammarly", "BBC Learning English", "ELSA Speak"],
        "exercices_types": [
            "Rédiger 5 types d'emails professionnels",
            "Simulation de réunion et négociation",
            "Présentation de 5 minutes chronométrée",
            "Tests TOEIC blancs",
        ],
        "quiz_qa": [
            ("Différence Present Perfect et Simple Past ?",
             "Simple Past : action terminée à un moment précis passé ('I met him yesterday'). Present Perfect : lien avec le présent, résultat actuel ('I have finished the report')."),
            ("How to start a formal email ?",
             "Dear Mr/Ms [Name], (known person) or Dear Sir/Madam (unknown). Avoid 'To Whom It May Concern' — too formal and outdated."),
            ("Expression pour interrompre poliment en réunion ?",
             "'Sorry to interrupt, but...' / 'If I may add...' / 'That's a good point, and I'd like to add...' / 'Can I just jump in here?'"),
            ("Différence 'make' et 'do' ?",
             "Make : créer, produire (make a decision, make money, make a mistake). Do : activités, tâches (do business, do research, do your job). Apprenez-les par paires."),
            ("Comment exprimer le désaccord poliment ?",
             "'I see your point, however...' / 'I'm not entirely sure about that...' / 'With all due respect...' / 'That's an interesting perspective, but...'"),
            ("Différence 'advise' et 'advice' ?",
             "Advise (verbe) : donner des conseils. Advice (nom, indénombrable) : conseil. 'I advise you to follow this advice.' Attention : pas de 'an advice'."),
            ("Abréviations business essentielles ?",
             "ASAP (as soon as possible), FYI (for your information), EOD (end of day), OOO (out of office), TBD (to be determined), CC (carbon copy), BCC (blind carbon copy)."),
            ("Comment structurer une présentation ?",
             "Tell them what you'll tell them → Tell them → Tell them what you told them. Opening hook, agenda, content (3 points max), summary, Q&A."),
            ("Passive voice : quand l'utiliser ?",
             "Quand l'agent est inconnu, évident ou moins important. Business writing : 'The report was submitted' (focus sur le rapport, pas qui l'a soumis)."),
            ("Score TOEIC : niveaux professionnels ?",
             "785+ : C1 (professionnel avancé). 945+ : C2 (maîtrise). 550+ : B2 (courant). La plupart des multinationales exigent 750-800 minimum."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Grammaire clé : tenses, modal verbs, conditionals"),
            ("Jour 2", "Business writing : emails, memos, rapports"),
            ("Jour 3", "Meetings : langage, phrases, prendre la parole"),
            ("Jour 4", "Présentations : structure, slides, delivery"),
            ("Jour 5", "Négociation, small talk, networking"),
            ("Jour 6", "TOEIC/TOEFL : stratégies Listening + Reading"),
            ("Jour 7", "Simulation entretien + test blanc TOEIC complet"),
        ],
    },

    "espagnol": {
        "domaine": "Langues",
        "icone": "🇪🇸",
        "description": "Espagnol professionnel et de communication quotidienne. Grammaire, vocabulaire business, culture hispanique.",
        "prerequis": "Niveau A1-A2 ou débutant complet",
        "debouches": ["Commerce international", "Tourisme", "Relations latinoaméricaines", "DELE"],
        "chapitres_titres": [
            "Bases : alphabet, phonétique, présent, verbes réguliers/irréguliers",
            "Communication quotidienne : se présenter, lieux, temps, famille",
            "Espagnol professionnel : réunions, emails, négociations",
            "Subjonctif, passé composé, culture hispanique et DELE",
        ],
        "competences": [
            "Communiquer en espagnol dans la vie quotidienne",
            "Écrire des emails et documents professionnels",
            "Comprendre les variantes latinoaméricaines",
            "Préparer le DELE B1/B2",
        ],
        "outils": ["Duolingo", "Babbel", "Anki", "Real Academia Española (RAE)"],
        "exercices_types": [
            "Dialogue : réunion d'affaires simulée",
            "Rédiger un email formel en espagnol",
            "Écoute et transcription d'un podcast espagnol",
            "Test DELE blanc",
        ],
        "quiz_qa": [
            ("Ser vs Estar ?",
             "Ser : caractéristiques permanentes (identité, origine, profession). Estar : états temporaires (humeur, localisation, état physique). 'Soy médico' vs 'Estoy cansado'."),
            ("Por vs Para ?",
             "Por : cause, échange, durée, moyen ('Gracias por tu ayuda'). Para : but, destination, destinataire, délai ('Este regalo es para ti')."),
            ("Conjuguer au présent de l'indicatif ?",
             "Verbes en -ar : -o, -as, -a, -amos, -áis, -an. En -er : -o, -es, -e, -emos, -éis, -en. En -ir : -o, -es, -e, -imos, -ís, -en."),
            ("Différence Pretérito Perfecto et Indefinido ?",
             "Perfecto (he comido) : passé récent, lié au présent, Espagne surtout. Indefinido (comí) : passé révolu, Latinoamérique en général."),
            ("Le subjonctif : quand l'utiliser ?",
             "Après des verbes de volonté (quiero que vengas), doute (dudo que sea), émotion (me alegra que estés), expressions impersonnelles (es importante que estudies)."),
            ("Formule de politesse pour un email ?",
             "Estimado/a Sr./Sra. [Apellido] (formel). Me dirijo a usted para... / En espera de su respuesta. / Atentamente, [nombre]."),
            ("Différence tuteo et voseo ?",
             "Tú : utilisé en Espagne et la plupart de l'Amérique Latine. Vos : utilisé en Argentine, Uruguay, Costa Rica. Conjugaisons différentes (vos tenés vs tú tienes)."),
            ("Les faux amis espagnol-français ?",
             "Embarazada (enceinte, pas embarrassée), Sensible (sensible ET raisonnable), Actual (actuel = ahora), Éxito (succès, pas exit), Constipado (rhume, pas constipé)."),
            ("Accents et ponctuation espagnole ?",
             "Accent sur voyelle accentuée (canción, árbol). ¡ et ¿ au début des exclamations/questions. Tilde sur á, é, í, ó, ú. Ñ (eñe) est une lettre à part entière."),
            ("Niveaux MCER et certifications ?",
             "A1-A2 (débutant), B1 (DELE B1, seuil), B2 (autonomie), C1-C2 (maîtrise). DELE certifié par Instituto Cervantes, valable à vie."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Phonétique, alphabet, présentations, verbes être/avoir"),
            ("Jour 2", "Présent indicatif, articles, nombres, salutations"),
            ("Jour 3", "Famille, maison, ville, ser/estar, adjectifs"),
            ("Jour 4", "Passé (pretérito), futur, por/para, vacances"),
            ("Jour 5", "Espagnol professionnel : réunions, emails, vocabulaire business"),
            ("Jour 6", "Subjonctif, impératif, expressions idiomatiques"),
            ("Jour 7", "Simulation DELE B1 + culture hispanique"),
        ],
    },

    # ════════════════════════════════
    # DESIGN & CRÉATIVITÉ
    # ════════════════════════════════
    "ux/ui design": {
        "domaine": "Design & Créativité",
        "icone": "🎨",
        "description": "Concevoir des interfaces intuitives et esthétiques. UX Research, wireframes, prototypage Figma, design system, tests utilisateurs.",
        "prerequis": "Curiosité créative et empathie",
        "debouches": ["UX Designer", "UI Designer", "Product Designer", "UX Researcher"],
        "chapitres_titres": [
            "Fondamentaux UX : recherche utilisateur, personas, user journey",
            "UI Design : principes visuels, typographie, couleurs, grilles",
            "Prototypage Figma : wireframes, maquettes haute fidélité, composants",
            "Tests utilisateurs, design system et handoff développement",
        ],
        "competences": [
            "Mener une recherche utilisateur",
            "Créer des maquettes dans Figma",
            "Construire un design system",
            "Tester et itérer sur des designs",
        ],
        "outils": ["Figma", "FigJam", "Maze", "Hotjar", "UsabilityHub", "Notion"],
        "exercices_types": [
            "Audit UX d'une application existante",
            "Wireframes low-fi d'une app mobile",
            "Maquette haute fidélité Figma",
            "Test utilisateur de 5 personnes",
        ],
        "quiz_qa": [
            ("Différence UX et UI ?",
             "UX (User Experience) : l'expérience globale, fonctionnalité, utilisabilité, recherche. UI (User Interface) : l'apparence visuelle, couleurs, typographie, composants. L'UI sert l'UX."),
            ("Qu'est-ce que le Design Thinking ?",
             "Processus en 5 étapes : Empathize → Define → Ideate → Prototype → Test. Centré sur l'utilisateur, itératif, favorise l'innovation."),
            ("Qu'est-ce qu'un wireframe ?",
             "Maquette basse fidélité qui structure le contenu et la navigation sans design visuel. Rapide à créer, facile à modifier. Valide la structure avant le design."),
            ("Règles des 8px (grille 8pt) ?",
             "Tous les espaces, tailles, marges sont multiples de 8. Assure la cohérence visuelle et simplifie le handoff aux développeurs."),
            ("Loi de Fitts ?",
             "Plus une cible est grande et proche, plus elle est facile à atteindre. Implication : boutons importants = grands et accessibles. Coin haut-gauche naturel."),
            ("Qu'est-ce qu'un design system ?",
             "Bibliothèque de composants réutilisables (boutons, formulaires, couleurs, typographie) avec règles d'utilisation. Garantit la cohérence, accélère le design et le dev."),
            ("Différence prototype lo-fi et hi-fi ?",
             "Lo-fi : rapide, papier ou wireframe, teste la structure et flux. Hi-fi : ressemble au produit final, teste visuels et interactions. Lo-fi d'abord, hi-fi ensuite."),
            ("Qu'est-ce que le WCAG ?",
             "Web Content Accessibility Guidelines : standards d'accessibilité web (contraste, taille texte, alternatives textuelles). Niveau AA = minimum légal dans beaucoup de pays."),
            ("Score de contraste minimum WCAG AA ?",
             "4.5:1 pour le texte normal. 3:1 pour le texte large (18pt+) et les éléments d'interface. Vérifiable avec des outils comme Figma Contrast ou WebAIM."),
            ("Qu'est-ce que le user testing modéré vs non-modéré ?",
             "Modéré : facilitateur présent, questions en direct, qualitatif riche. Non-modéré : utilisateur seul (Maze, UsabilityHub), scalable, quantitatif. Combiner les deux."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "UX Research : interviews, personas, user journey, empathy map"),
            ("Jour 2", "Architecture de l'information, card sorting, sitemap, flux"),
            ("Jour 3", "UI Design : couleurs, typographie, espacement, grilles"),
            ("Jour 4", "Figma : composants, auto-layout, variants, design system"),
            ("Jour 5", "Prototypage interactif Figma, micro-interactions, animations"),
            ("Jour 6", "Tests utilisateurs : planning, sessions, analyse, itération"),
            ("Jour 7", "Projet final : app mobile complète de A à Z"),
        ],
    },

    "graphic design": {
        "domaine": "Design & Créativité",
        "icone": "✏️",
        "description": "Design graphique : identité visuelle, typographie, mise en page, Adobe Creative Suite (Illustrator, Photoshop, InDesign).",
        "prerequis": "Sens esthétique, aucun prérequis logiciel",
        "debouches": ["Graphiste", "Directeur Artistique", "Motion Designer", "Illustrateur"],
        "chapitres_titres": [
            "Fondamentaux : théorie des couleurs, typographie, composition",
            "Adobe Illustrator : logo, vectoriel, identité visuelle",
            "Adobe Photoshop : retouche, montage, effets",
            "InDesign : mise en page, print, portfolio",
        ],
        "competences": [
            "Créer une identité visuelle complète",
            "Maîtriser Illustrator pour le vectoriel",
            "Retoucher des photos avec Photoshop",
            "Préparer des fichiers pour l'impression",
        ],
        "outils": ["Adobe Illustrator", "Adobe Photoshop", "Adobe InDesign", "Canva", "Figma"],
        "exercices_types": [
            "Créer un logo professionnel",
            "Charte graphique complète d'une marque",
            "Affiche événementielle",
            "Portfolio PDF InDesign",
        ],
        "quiz_qa": [
            ("Différence RGB et CMJN ?",
             "RGB : lumière (écrans), additif. CMJN (CMYK) : impression, soustractif. Toujours créer en CMJN pour l'impression. RGB pour le web/digital."),
            ("Qu'est-ce que le vectoriel ?",
             "Image mathématique (points, courbes, formes) infiniment redimensionnable sans perte de qualité. Format .ai, .svg, .eps. Illustrator = logiciel vectoriel."),
            ("Différence raster et vectoriel ?",
             "Raster (Photoshop) : pixels, haute résolution requise (300dpi print), agrandissement = flou. Vectoriel (Illustrator) : mathématique, scalable infini."),
            ("Règle des tiers ?",
             "Diviser l'image en grille 3×3. Placer les éléments clés aux intersections ou sur les lignes. Crée un équilibre visuel naturel et guide le regard."),
            ("Résolution minimum pour l'impression ?",
             "300 DPI (dots per inch) pour qualité professionnelle. 72-96 DPI pour l'écran. Toujours créer à la taille finale en 300 DPI pour l'impression."),
            ("Qu'est-ce que le kerning ?",
             "Ajustement de l'espace entre deux caractères spécifiques. Différent du tracking (espace uniforme sur tout le texte). Essentiel pour les logos et titres."),
            ("Formats d'export selon l'usage ?",
             "Web : .png (transparence), .jpg (photos), .svg (icônes vectorielles), .webp. Print : .pdf (impression), .eps, .ai. Social : spécifications selon plateforme."),
            ("Qu'est-ce que la règle de proximité Gestalt ?",
             "Les éléments proches sont perçus comme liés. Utiliser l'espace pour regrouper visuellement des informations liées et séparer les non-liées."),
            ("Qu'est-ce qu'un pantone ?",
             "Système de couleurs standardisé pour l'impression. Chaque couleur a un numéro unique (Pantone 186 C = rouge Coca-Cola). Garantit la fidélité des couleurs à l'impression."),
            ("Qu'est-ce que la typographie variable ?",
             "Police avec axes réglables (grasse, largeur, inclinaison) en un seul fichier. Plus flexible, réduit le nombre de fichiers, excellent pour le web responsive."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Théorie couleurs, typographie, composition, briefing client"),
            ("Jour 2", "Illustrator : interface, pen tool, formes, pathfinder"),
            ("Jour 3", "Illustrator avancé : logo design, identité visuelle, export"),
            ("Jour 4", "Photoshop : sélections, calques, retouche, masques"),
            ("Jour 5", "Photoshop : montage, effets spéciaux, maquettes"),
            ("Jour 6", "InDesign : mise en page, styles, préparation impression"),
            ("Jour 7", "Projet final : identité visuelle complète d'une marque"),
        ],
    },

    # ════════════════════════════════
    # SCIENCES & MATHÉMATIQUES
    # ════════════════════════════════
    "mathématiques": {
        "domaine": "Sciences",
        "icone": "🔢",
        "description": "Mathématiques appliquées : algèbre linéaire, analyse, statistiques, probabilités et mathématiques pour l'informatique.",
        "prerequis": "Lycée ou équivalent",
        "debouches": ["Data Scientist", "Ingénieur", "Enseignant", "Chercheur", "Analyste Quantitatif"],
        "chapitres_titres": [
            "Algèbre linéaire : vecteurs, matrices, déterminants, espaces vectoriels",
            "Analyse : fonctions, dérivées, intégrales, séries",
            "Statistiques et probabilités : distributions, tests, inférence",
            "Mathématiques pour l'IA : optimisation, calcul matriciel, Python",
        ],
        "competences": [
            "Manipuler les matrices et vecteurs",
            "Calculer des dérivées et intégrales",
            "Interpréter des statistiques et probabilités",
            "Appliquer les maths à l'apprentissage automatique",
        ],
        "outils": ["Python (NumPy, SciPy)", "Wolfram Alpha", "GeoGebra", "Jupyter Notebook"],
        "exercices_types": [
            "Résoudre un système d'équations linéaires",
            "Calculer gradient et optimisation d'une fonction",
            "Test d'hypothèse statistique",
            "Régression linéaire from scratch",
        ],
        "quiz_qa": [
            ("Qu'est-ce qu'une matrice transposée ?",
             "Matrice obtenue en échangeant lignes et colonnes. Si A est (m×n), A^T est (n×m). Propriété : (AB)^T = B^T × A^T."),
            ("Différence dérivée et intégrale ?",
             "Dérivée : taux de variation instantané (pente de la tangente). Intégrale : accumulation (aire sous la courbe). L'une est l'inverse de l'autre (théorème fondamental)."),
            ("Qu'est-ce qu'un vecteur propre ?",
             "Vecteur non nul v tel que Av = λv. λ est la valeur propre associée. Fondamental pour PCA, SVD, analyse spectrale des graphes."),
            ("Différence probabilité et statistique ?",
             "Probabilité : théorie du hasard, déductive (du modèle vers les données). Statistique : inférence, inductive (des données vers le modèle)."),
            ("Qu'est-ce que la loi normale ?",
             "Distribution en cloche, symétrique. Définie par μ (moyenne) et σ (écart-type). 68% dans ±1σ, 95% dans ±2σ. Fondamentale en statistiques."),
            ("Qu'est-ce que le gradient ?",
             "Vecteur des dérivées partielles d'une fonction multivariable. Pointe vers la direction de montée maximale. La descente de gradient minimise en allant dans -∇f."),
            ("Qu'est-ce que la décomposition SVD ?",
             "Singular Value Decomposition : A = UΣV^T. Décompose toute matrice. Utilisée pour PCA, réduction de dimension, systèmes de recommandation, compression d'image."),
            ("Différence corrélation et causalité ?",
             "Corrélation : deux variables varient ensemble (r entre -1 et 1). Causalité : l'une provoque l'autre. La corrélation n'implique pas la causalité."),
            ("Qu'est-ce que la p-value ?",
             "Probabilité d'observer un résultat au moins aussi extrême si H0 est vraie. Si p < 0.05, on rejette H0. Ne prouve pas H1, seulement que H0 est improbable."),
            ("Qu'est-ce que le produit scalaire ?",
             "a·b = |a||b|cos(θ). Mesure la similitude directionnelle. Si = 0 : vecteurs orthogonaux. Fondamental pour les réseaux de neurones et le calcul de similarité cosinus."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Algèbre linéaire : vecteurs, matrices, opérations, systèmes"),
            ("Jour 2", "Valeurs propres, décompositions (SVD, LU, QR)"),
            ("Jour 3", "Analyse : limites, dérivées, règles de différentiation"),
            ("Jour 4", "Intégrales, équations différentielles, séries"),
            ("Jour 5", "Probabilités : variables aléatoires, distributions, espérance"),
            ("Jour 6", "Statistiques : estimation, tests d'hypothèse, régression"),
            ("Jour 7", "Maths pour l'IA : optimisation, calcul matriciel avec NumPy"),
        ],
    },

    "statistiques": {
        "domaine": "Sciences & Data",
        "icone": "📉",
        "description": "Statistiques descriptives et inférentielles, probabilités, tests d'hypothèse, régression et analyse de données avec Python/R.",
        "prerequis": "Mathématiques lycée",
        "debouches": ["Data Analyst", "Biostatisticien", "Actuaire", "Chercheur", "Data Scientist"],
        "chapitres_titres": [
            "Statistiques descriptives : tendance centrale, dispersion, distributions",
            "Probabilités : lois, espérance, variance, théorèmes fondamentaux",
            "Inférence statistique : estimation, intervalles de confiance",
            "Tests d'hypothèse, ANOVA, régression et corrélation",
        ],
        "competences": [
            "Décrire et visualiser des données",
            "Calculer des probabilités et distributions",
            "Tester des hypothèses statistiques",
            "Implémenter des régressions",
        ],
        "outils": ["Python (NumPy, SciPy, Statsmodels)", "R", "SPSS", "Jupyter Notebook", "Matplotlib/Seaborn"],
        "exercices_types": [
            "Analyse exploratoire complète d'un dataset",
            "Tests t, chi-², ANOVA sur données réelles",
            "Régression linéaire multiple avec validation",
            "Dashboard statistique interactif",
        ],
        "quiz_qa": [
            ("Différence moyenne, médiane, mode ?",
             "Moyenne : somme/n (sensible aux outliers). Médiane : valeur centrale (robuste). Mode : valeur la plus fréquente. Choisir selon la distribution des données."),
            ("Qu'est-ce que l'écart-type ?",
             "Mesure de dispersion : racine carrée de la variance. Indique à quel point les valeurs s'écartent de la moyenne. σ² = variance, σ = écart-type."),
            ("Différence population et échantillon ?",
             "Population : ensemble complet. Échantillon : sous-ensemble représentatif. μ et σ pour la population, x̄ et s pour l'échantillon. Inférence : de l'échantillon → population."),
            ("Théorème central limite ?",
             "La distribution des moyennes d'échantillons tend vers une loi normale quand n est grand (≥30), quelle que soit la distribution de la population. Fondamental en statistique."),
            ("Qu'est-ce qu'un intervalle de confiance à 95% ?",
             "Intervalle construit de façon à contenir le paramètre vrai dans 95% des cas si on répétait l'échantillonnage. Pas la probabilité que μ soit dans cet intervalle spécifique."),
            ("Erreur de type I vs type II ?",
             "Type I (α) : rejeter H0 vraie (faux positif). Type II (β) : accepter H0 fausse (faux négatif). Puissance = 1-β. On choisit α (souvent 0.05) avant le test."),
            ("Qu'est-ce que le coefficient de corrélation de Pearson ?",
             "Mesure la relation linéaire entre deux variables. r entre -1 et +1. r=0 : pas de relation linéaire. r=1 : relation linéaire parfaite positive."),
            ("Différence paramétrique et non-paramétrique ?",
             "Paramétrique : suppose une distribution (normale). Test t, ANOVA. Non-paramétrique : sans hypothèse de distribution. Mann-Whitney, Kruskal-Wallis. Utiliser si hypothèses non vérifiées."),
            ("Qu'est-ce que le coefficient R² ?",
             "Proportion de variance de Y expliquée par le modèle. R²=0.8 : le modèle explique 80% de la variabilité. R²=1 : ajustement parfait. Jamais suffisant seul pour valider."),
            ("Qu'est-ce que la loi des grands nombres ?",
             "Quand n → ∞, la moyenne de l'échantillon converge vers la moyenne de la population. Justifie l'utilisation des moyennes comme estimateurs et la simulation Monte Carlo."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Statistiques descriptives, visualisation, distributions empiriques"),
            ("Jour 2", "Probabilités : lois discrètes et continues, espérance, variance"),
            ("Jour 3", "Loi normale, TCL, intervalles de confiance"),
            ("Jour 4", "Tests paramétriques : z-test, t-test, chi-², ANOVA"),
            ("Jour 5", "Tests non-paramétriques, taille d'effet, puissance statistique"),
            ("Jour 6", "Régression linéaire simple et multiple, validation du modèle"),
            ("Jour 7", "Projet final : analyse complète d'un dataset réel avec Python/R"),
        ],
    },

    "finance": {
        "domaine": "Finance & Économie",
        "icone": "💹",
        "description": "Finance d'entreprise et marchés financiers : évaluation, investissement, gestion de portefeuille, instruments financiers.",
        "prerequis": "Notions de comptabilité et mathématiques",
        "debouches": ["Analyste Financier", "Gestionnaire de Portefeuille", "Contrôleur Financier", "Banquier"],
        "chapitres_titres": [
            "Finance d'entreprise : bilan, ratios, diagnostic financier",
            "Valeur du temps et évaluation : VAN, TRI, payback",
            "Marchés financiers : actions, obligations, options, risque",
            "Gestion de portefeuille : CAPM, diversification, allocation",
        ],
        "competences": [
            "Analyser les états financiers d'une entreprise",
            "Évaluer des projets d'investissement",
            "Comprendre les marchés financiers",
            "Construire et gérer un portefeuille",
        ],
        "outils": ["Excel (fonctions financières)", "Bloomberg", "Python (yfinance)", "Reuters"],
        "exercices_types": [
            "Diagnostic financier complet d'une entreprise",
            "Business plan avec prévisions 3 ans",
            "Calcul VAN/TRI d'un projet d'investissement",
            "Construction et optimisation d'un portefeuille",
        ],
        "quiz_qa": [
            ("Qu'est-ce que la VAN ?",
             "Valeur Actuelle Nette : somme des flux de trésorerie actualisés - investissement initial. VAN > 0 : projet créateur de valeur. VAN = 0 : projet neutre."),
            ("Qu'est-ce que le TRI ?",
             "Taux de Rendement Interne : taux d'actualisation qui rend la VAN = 0. Comparer au coût du capital. Si TRI > WACC, projet rentable."),
            ("Différence actions et obligations ?",
             "Action : part de propriété, dividendes variables, risque élevé, potentiel illimité. Obligation : dette, coupon fixe, remboursement à terme, risque moindre."),
            ("Qu'est-ce que le WACC ?",
             "Weighted Average Cost of Capital : coût moyen pondéré du capital. Taux d'actualisation pour évaluer une entreprise. WACC = coût CP × % CP + coût dette × (1-IS) × % dette."),
            ("Qu'est-ce que le P/E ratio ?",
             "Price-to-Earnings : cours de l'action / bénéfice par action. Mesure combien le marché paye pour 1€ de bénéfice. Comparer au secteur. Élevé = croissance attendue."),
            ("Différence risque systématique et spécifique ?",
             "Systématique (marché) : non-diversifiable, mesuré par le bêta. Spécifique (idiosyncratique) : propre à l'entreprise, éliminable par diversification."),
            ("Qu'est-ce que le bêta ?",
             "Mesure la sensibilité d'un actif aux mouvements du marché. Bêta=1 : suit le marché. Bêta>1 : plus volatile. Bêta<1 : moins volatile. Bêta<0 : corrélation inverse."),
            ("Qu'est-ce que le ROE ?",
             "Return on Equity : résultat net / capitaux propres. Mesure la rentabilité pour les actionnaires. Décomposé par Dupont en : marge × rotation actifs × levier financier."),
            ("Différence value at risk et expected shortfall ?",
             "VaR : perte maximale avec probabilité donnée (95% ou 99%). Expected Shortfall : moyenne des pertes au-delà de la VaR. ES capture mieux les queues de distribution."),
            ("Qu'est-ce que la frontière efficiente ?",
             "Ensemble de portefeuilles offrant le rendement maximum pour un risque donné (Markowitz). Aucun portefeuille hors frontière n'est optimal. Base de la théorie moderne du portefeuille."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Analyse des états financiers, ratios, diagnostic"),
            ("Jour 2", "Valeur temps de l'argent, actualisation, capitalisation"),
            ("Jour 3", "Évaluation de projets : VAN, TRI, payback, analyse sensibilité"),
            ("Jour 4", "Marchés financiers : actions, obligations, dérivés"),
            ("Jour 5", "Risque et rentabilité : CAPM, bêta, coût du capital"),
            ("Jour 6", "Gestion de portefeuille : diversification, allocation, MPT"),
            ("Jour 7", "Projet final : valorisation complète d'une entreprise"),
        ],
    },

    "économie": {
        "domaine": "Sciences Sociales",
        "icone": "🌐",
        "description": "Économie micro et macroéconomique : marchés, offre/demande, politique monétaire et budgétaire, commerce international.",
        "prerequis": "Lycée ou culture générale",
        "debouches": ["Économiste", "Analyste Politique", "Consultant", "Journaliste Économique"],
        "chapitres_titres": [
            "Microéconomie : offre, demande, prix d'équilibre, élasticité",
            "Théorie des marchés : concurrence, monopole, oligopole",
            "Macroéconomie : PIB, inflation, chômage, cycles économiques",
            "Politique économique : monétaire, budgétaire, commerce international",
        ],
        "competences": [
            "Analyser les mécanismes de marché",
            "Comprendre les indicateurs macroéconomiques",
            "Interpréter les politiques économiques",
            "Lire et analyser les données économiques",
        ],
        "outils": ["FRED (Federal Reserve)", "Eurostat", "Banque Mondiale", "FMI", "Python pour économétrie"],
        "exercices_types": [
            "Analyse d'un marché (offre/demande/élasticité)",
            "Calcul et interprétation du PIB",
            "Analyse d'une politique monétaire",
            "Étude de cas : crise économique historique",
        ],
        "quiz_qa": [
            ("Loi de l'offre et de la demande ?",
             "Demande : quand prix ↑, quantité demandée ↓ (relation inverse). Offre : quand prix ↑, quantité offerte ↑. L'équilibre est l'intersection offre-demande."),
            ("Qu'est-ce que l'élasticité-prix ?",
             "Sensibilité de la demande aux variations de prix. E = %ΔQ / %ΔP. |E|>1 : élastique (luxe). |E|<1 : inélastique (nécessités, santé). |E|=1 : unitaire."),
            ("Différence PIB nominal et réel ?",
             "Nominal : valeur en prix courants. Réel : corrigé de l'inflation (prix constants). Comparer le PIB réel pour mesurer la vraie croissance économique."),
            ("Qu'est-ce que l'inflation ?",
             "Hausse généralisée et durable des prix. Mesurée par IPC. Causes : demande excess, coûts, monétaire. Cible BCE : ~2%. Hyperinflation : > 50%/mois."),
            ("Types de chômage ?",
             "Frictionnel : entre deux emplois (normal). Structurel : inadéquation compétences/emplois. Cyclique : dépression économique. Chômage naturel = frictionnel + structurel."),
            ("Qu'est-ce que la politique monétaire ?",
             "Action de la banque centrale sur la masse monétaire et les taux d'intérêt. Expansive (taux bas, QE) : stimule la croissance. Restrictive : combat l'inflation."),
            ("Différence politique budgétaire expansive et restrictive ?",
             "Expansive : hausse des dépenses publiques ou baisse impôts (creuse le déficit). Restrictive : austérité, réduction déficit. Multiplicateur de Keynes : impact amplifié sur le PIB."),
            ("Qu'est-ce que la parité de pouvoir d'achat ?",
             "Taux de change théorique qui égalise les prix d'un même panier de biens dans deux pays. Utile pour comparer le niveau de vie réel entre pays."),
            ("Qu'est-ce que l'avantage comparatif ?",
             "Théorie de Ricardo : chaque pays se spécialise dans ce qu'il produit relativement moins cher. Même sans avantage absolu, le libre-échange bénéficie à tous."),
            ("Différence Keynes et Friedman ?",
             "Keynes : intervention de l'État pour réguler les cycles, stimulus budgétaire. Friedman (monétariste) : rôle minimal de l'État, maîtrise de la masse monétaire prime."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Microéconomie : agents, marchés, offre, demande, équilibre"),
            ("Jour 2", "Élasticité, externalités, biens publics, défaillances de marché"),
            ("Jour 3", "Structures de marché : CPP, monopole, oligopole, concurrence monopolistique"),
            ("Jour 4", "Macroéconomie : PIB, inflation, chômage, croissance"),
            ("Jour 5", "Politique monétaire : banques centrales, taux, QE"),
            ("Jour 6", "Politique budgétaire, dette, commerce international"),
            ("Jour 7", "Projet final : analyse macroéconomique d'un pays ou d'une crise"),
        ],
    },

    "deep learning": {
        "domaine": "Intelligence Artificielle",
        "icone": "🧠",
        "description": "Réseaux de neurones profonds : CNN, RNN, Transformers, LLM. PyTorch, TensorFlow, vision artificielle et NLP.",
        "prerequis": "Machine Learning, Python, algèbre linéaire",
        "debouches": ["ML Engineer", "Research Scientist", "NLP Engineer", "Computer Vision Engineer"],
        "chapitres_titres": [
            "Réseaux de neurones : perceptron, rétropropagation, optimiseurs",
            "CNN pour la vision artificielle : convolutions, pooling, architectures",
            "RNN, LSTM et Transformers pour le NLP",
            "LLM, Fine-tuning, déploiement et MLOps",
        ],
        "competences": [
            "Implémenter des réseaux de neurones avec PyTorch",
            "Construire des modèles de vision et NLP",
            "Fine-tuner des LLM pré-entraînés",
            "Déployer des modèles en production",
        ],
        "outils": ["PyTorch", "TensorFlow/Keras", "Hugging Face", "CUDA", "MLflow", "FastAPI"],
        "exercices_types": [
            "Classification d'images avec CNN (CIFAR-10)",
            "Analyse de sentiment avec BERT fine-tuné",
            "Génération de texte avec GPT-2",
            "Pipeline MLOps complet",
        ],
        "quiz_qa": [
            ("Qu'est-ce que la rétropropagation ?",
             "Algorithme de calcul des gradients par la règle de la chaîne, de la sortie vers l'entrée. Permet d'ajuster les poids pour minimiser la loss."),
            ("Différence batch, mini-batch et stochastic gradient descent ?",
             "Batch GD : tous les exemples avant update (stable, lent). SGD : 1 exemple (bruité, rapide). Mini-batch : compromis (16-512 exemples). Mini-batch standard en pratique."),
            ("Qu'est-ce que le dropout ?",
             "Régularisation : désactiver aléatoirement p% de neurones pendant l'entraînement. Force le réseau à être robuste. Désactivé à l'inférence."),
            ("Différence CNN et RNN ?",
             "CNN : traite des grilles spatiales (images), convolutions locales, translation invariant. RNN : séquences temporelles, état caché, mémoire des étapes précédentes."),
            ("Qu'est-ce que l'attention (Transformer) ?",
             "Mécanisme qui pondère l'importance de chaque token par rapport aux autres. Attention(Q,K,V) = softmax(QK^T/√d)V. Permet de capturer les dépendances longue portée."),
            ("Différence LSTM et GRU ?",
             "LSTM : 3 portes (input, forget, output), état de cellule. GRU : 2 portes (reset, update), plus léger. Performance similaire, GRU plus rapide à entraîner."),
            ("Qu'est-ce que le transfer learning ?",
             "Réutiliser un modèle pré-entraîné sur une grande tâche. Fine-tuner sur une tâche spécifique avec peu de données. ImageNet pour la vision, BERT pour le texte."),
            ("Qu'est-ce que le batch normalization ?",
             "Normalise les activations dans chaque mini-batch. Accélère l'entraînement, permet des taux d'apprentissage plus élevés, réduit la sensibilité à l'initialisation."),
            ("Différence GPT et BERT ?",
             "GPT : auto-regressif, génère du texte de gauche à droite, non-bidirectionnel. BERT : bidirectionnel, masked language model, meilleur pour la compréhension/classification."),
            ("Qu'est-ce que la quantization ?",
             "Réduire la précision des poids (float32 → int8 ou 4-bit). Réduit la mémoire et accélère l'inférence avec peu de perte de qualité. Essentiel pour déployer des LLM localement."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Perceptron, réseau fully connected, fonctions d'activation, backprop"),
            ("Jour 2", "PyTorch : tenseurs, autograd, DataLoader, training loop"),
            ("Jour 3", "CNN : convolutions, pooling, ResNet, transfer learning vision"),
            ("Jour 4", "NLP : tokenization, embeddings, RNN, LSTM"),
            ("Jour 5", "Transformers, BERT, GPT, Hugging Face pipeline"),
            ("Jour 6", "Fine-tuning LLM, LoRA/QLoRA, évaluation, MLflow"),
            ("Jour 7", "Projet final : fine-tuner un modèle + API FastAPI + Docker"),
        ],
    },

    "data visualization": {
        "domaine": "Data & Analytics",
        "icone": "📊",
        "description": "Visualiser les données pour raconter des histoires et prendre de meilleures décisions. Power BI, Tableau, Python (Plotly, Seaborn).",
        "prerequis": "Excel ou SQL de base",
        "debouches": ["Data Analyst", "BI Analyst", "Business Analyst", "Data Journalist"],
        "chapitres_titres": [
            "Principes de visualisation : choix du bon graphique, storytelling",
            "Power BI : import, modélisation, DAX, tableaux de bord",
            "Python Plotly & Seaborn : graphiques interactifs et analytiques",
            "Tableau, Google Looker Studio et dashboards avancés",
        ],
        "competences": [
            "Choisir le bon type de visualisation",
            "Créer des tableaux de bord Power BI interactifs",
            "Coder des graphiques avec Plotly/Seaborn",
            "Raconter une histoire avec les données (data storytelling)",
        ],
        "outils": ["Power BI", "Tableau", "Plotly", "Seaborn", "Matplotlib", "Google Looker Studio"],
        "exercices_types": [
            "Dashboard ventes interactif Power BI",
            "Analyse exploratoire visuelle avec Seaborn",
            "Infographie de données avec Plotly",
            "Rapport analytique complet avec récit",
        ],
        "quiz_qa": [
            ("Quand utiliser un graphique en barres vs circulaire ?",
             "Barres : comparer des catégories (toujours préféré). Circulaire (pie/donut) : uniquement pour les proportions d'un tout, max 5-6 catégories. Jamais de 3D."),
            ("Différence graphique en barres groupées et empilées ?",
             "Groupées : comparer les sous-groupes entre catégories. Empilées : voir la composition ET comparer les totaux. Empilées 100% : proportions seulement."),
            ("Qu'est-ce que le data storytelling ?",
             "Combiner données, visualisations et récit pour communiquer des insights. Structure : contexte → tension → résolution. Le graphique illustre le message, pas l'inverse."),
            ("Quand utiliser un heatmap ?",
             "Visualiser une matrice de valeurs (corrélations, activité par heure/jour, performances). Couleurs encodent l'intensité. Excellent pour détecter des patterns."),
            ("Qu'est-ce que DAX dans Power BI ?",
             "Data Analysis Expressions : langage de formules Power BI. CALCULATE, SUM, FILTER, RELATED... Similaire à Excel mais pour les modèles de données tabulaires."),
            ("Différence graphique linéaire et barres pour les séries temporelles ?",
             "Ligne : tendance continue dans le temps (idéal). Barres : comparaison de volumes discrets à des périodes. Barres si quelques périodes, ligne si beaucoup."),
            ("Qu'est-ce qu'un scatter plot ?",
             "Nuage de points : visualise la relation entre deux variables quantitatives. Révèle corrélations, clusters, outliers. Ajouter une droite de régression si pertinent."),
            ("Règles du bon ratio données/encre (Tufte) ?",
             "Maximiser l'information, minimiser l'encre inutile. Supprimer les grilles inutiles, backgrounds colorés, effets 3D, légendes redondantes. Chaque pixel doit servir."),
            ("Qu'est-ce qu'un sparkline ?",
             "Mini-graphique inline dans un tableau ou dashboard. Montre la tendance sans axe. Idéal pour des tableaux avec beaucoup de KPIs. Popularisé par Tufte."),
            ("Différence tableau de bord opérationnel et stratégique ?",
             "Opérationnel : temps réel, granularité fine, pour les équipes terrain. Stratégique : agrégé, tendances, pour les décideurs. Fréquences de mise à jour différentes."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Principes de dataviz, choix du bon graphique, Tufte, biais visuels"),
            ("Jour 2", "Power BI : import, nettoyage, modélisation, relations"),
            ("Jour 3", "Power BI : DAX, mesures, KPIs, tableaux de bord interactifs"),
            ("Jour 4", "Python Matplotlib & Seaborn : graphiques analytiques"),
            ("Jour 5", "Python Plotly & Dash : graphiques interactifs, tableaux de bord web"),
            ("Jour 6", "Tableau / Looker Studio, data storytelling, présentation"),
            ("Jour 7", "Projet final : rapport analytique complet avec histoire de données"),
        ],
    },
}


def _resoudre_sujet(sl: str) -> str:
    """Résout le sujet vers une clé dans SUJETS_DATA ou DOMAINES_ETENDUS."""
    # 1. Chercher dans SUJETS_DATA (données complètes)
    if sl in SUJETS_DATA:
        return ("sujets", sl)
    # 2. Chercher dans DOMAINES_ETENDUS
    if sl in DOMAINES_ETENDUS:
        return ("domaines", sl)
    # 3. Alias
    for alias, cle in ALIAS.items():
        if alias in sl:
            if cle in SUJETS_DATA:
                return ("sujets", cle)
            if cle in DOMAINES_ETENDUS:
                return ("domaines", cle)
    # 4. Sous-chaîne
    for cle in SUJETS_DATA:
        if cle in sl:
            return ("sujets", cle)
    for cle in DOMAINES_ETENDUS:
        if cle in sl:
            return ("domaines", cle)
    return (None, None)


# ==============================================================================
# RESSOURCES
# ==============================================================================

def get_ressources(sujet: str) -> dict:
    try:
        from awesome_parser import get_resources_for
        r = get_resources_for(sujet)
        result = {cat: items[0]['url'] for cat, items in r.items() if items}
        if result:
            return result
    except Exception:
        pass
    return {k: v.format(sujet=sujet.replace(" ", "+")) for k, v in RESSOURCES_GENERIQUES.items()}


# ==============================================================================
# UTILITAIRES
# ==============================================================================

def lister_fichiers() -> list:
    if not DOSSIER_MODELE.exists():
        return []
    return [(f.name, f.stat().st_size / 1024 / 1024)
            for f in sorted(DOSSIER_MODELE.glob("*")) if f.is_file()]


@st.cache_data(show_spinner=False)
def charger_donnees_reelles() -> dict:
    index = {}
    for nom in ["training_data_new.json", "training_data.json"]:
        chemin = DOSSIER_PROCESSED / nom
        if not chemin.exists():
            continue
        try:
            with open(chemin, "r", encoding="utf-8") as f:
                data = json.load(f)
            exemples = data.get("train", data) if isinstance(data, dict) else data
            if not isinstance(exemples, list):
                continue
            for ex in exemples:
                source = ex.get("source", "")
                type_ex = ex.get("type", "")
                sujet = re.sub(r"^(formation_|exercices_|qcm_)", "", source)
                sujet = sujet.replace("_", " ").strip() or "general"
                index.setdefault(sujet, {}).setdefault(type_ex, []).append(ex)
            return index
        except Exception:
            continue
    return index


@st.cache_resource(show_spinner=False)
def charger_modele():
    """
    Charge le modèle checkpoint-5 - Version simplifiée et robuste
    """
    print("\n" + "="*60)
    print("🔄 CHARGEMENT DU MODÈLE")
    print("="*60)
    
    # Vérification basique du dossier
    if not DOSSIER_MODELE.exists():
        print(f"❌ Dossier introuvable: {DOSSIER_MODELE}")
        st.error(f"❌ Dossier modèle introuvable: {DOSSIER_MODELE}")
        return None, None
    
    print(f"📁 Dossier trouvé: {DOSSIER_MODELE}")
    
    try:
        # =====================================================================
        # 1. CHARGEMENT DU TOKENIZER (SIMPLIFIÉ)
        # =====================================================================
        print("\n🔄 Chargement du tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(str(DOSSIER_MODELE))
        
        # Configuration du pad_token
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            print("✅ pad_token configuré (utilise eos_token)")
        
        print(f"✅ Tokenizer chargé: {type(tokenizer).__name__}")
        
        # =====================================================================
        # 2. CHARGEMENT DU MODÈLE (SIMPLIFIÉ)
        # =====================================================================
        print("\n🔄 Chargement du modèle (peut prendre 2-3 minutes)...")
        
        # Chargement direct sans options complexes
        modele = AutoModelForCausalLM.from_pretrained(
            str(DOSSIER_MODELE)
        )
        
        # Mode évaluation
        modele.eval()
        
        print(f"\n✅ Modèle chargé avec succès!")
        print(f"   - Type: {type(modele).__name__}")
        print(f"   - Paramètres: {modele.num_parameters() / 1e6:.2f}M")
        
        return tokenizer, modele
        
    except Exception as e:
        print(f"\n❌ ERREUR: {type(e).__name__}")
        print(f"Message: {str(e)}")
        st.error(f"❌ Erreur: {type(e).__name__} - {str(e)[:100]}")
        return None, None

def generer_formation_ia(tokenizer, modele, sujet: str, niveau: str, temperature: float) -> str:
    prompt = (
        f"Génère un contenu de formation avancé sur {sujet} pour niveau {niveau}. "
        f"Inclus des concepts clés, exemples de code et conseils d'expert.\n\n"
        f"CONTENU {sujet.upper()} :\n"
    )
    try:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            outputs = modele.generate(
                **inputs, max_new_tokens=1024, temperature=temperature,
                do_sample=True, top_p=0.9, repetition_penalty=1.1,
                pad_token_id=tokenizer.pad_token_id, eos_token_id=tokenizer.eos_token_id,
            )
        full_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        return full_text[len(prompt):].strip() if full_text.startswith(prompt) else full_text
    except Exception:
        return ""


# ==============================================================================
# STYLES PDF COMMUNS
# ==============================================================================

def get_pdf_styles():
    styles = getSampleStyleSheet()
    s = {}
    s['titre_page'] = ParagraphStyle('TitrePage', parent=styles['Heading1'],
        fontSize=26, textColor=colors.HexColor('#1a1a2e'), alignment=TA_CENTER, spaceAfter=8)
    s['sous_titre'] = ParagraphStyle('SousTitre', parent=styles['Normal'],
        fontSize=13, textColor=colors.HexColor('#4a4a8a'), alignment=TA_CENTER, spaceAfter=4)
    s['badge'] = ParagraphStyle('Badge', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#666'), alignment=TA_CENTER, spaceAfter=20)
    s['chapitre'] = ParagraphStyle('Chapitre', parent=styles['Heading2'],
        fontSize=18, textColor=colors.HexColor('#1a1a2e'), spaceBefore=18, spaceAfter=8,
        backColor=colors.HexColor('#e8eaf6'), borderPadding=(8, 12, 8, 12))
    s['section'] = ParagraphStyle('Section', parent=styles['Heading3'],
        fontSize=13, textColor=colors.HexColor('#3949ab'), spaceBefore=12, spaceAfter=4)
    s['corps'] = ParagraphStyle('Corps', parent=styles['Normal'],
        fontSize=10, leading=16, spaceAfter=6)
    s['code'] = ParagraphStyle('Code', parent=styles['Code'],
        fontSize=8, fontName='Courier', leading=13,
        backColor=colors.HexColor('#1e1e2e'), textColor=colors.HexColor('#cdd6f4'),
        borderPadding=(8, 10, 8, 10), spaceAfter=8,
        borderWidth=0, leftIndent=0, rightIndent=0)
    s['exercice_titre'] = ParagraphStyle('ExerciceTitre', parent=styles['Normal'],
        fontSize=12, textColor=colors.HexColor('#e65100'), fontName='Helvetica-Bold',
        spaceBefore=10, spaceAfter=4)
    s['solution_titre'] = ParagraphStyle('SolutionTitre', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#2e7d32'), fontName='Helvetica-Bold', spaceAfter=4)
    s['erreur'] = ParagraphStyle('Erreur', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor('#b71c1c'),
        leftIndent=10, spaceAfter=3)
    s['quiz_q'] = ParagraphStyle('QuizQ', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#1a237e'), fontName='Helvetica-Bold',
        spaceBefore=10, spaceAfter=3)
    s['quiz_r'] = ParagraphStyle('QuizR', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#37474f'),
        leftIndent=20, spaceAfter=6)
    s['plan_jour'] = ParagraphStyle('PlanJour', parent=styles['Normal'],
        fontSize=10, leading=16, spaceAfter=4)
    s['objectif'] = ParagraphStyle('Objectif', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#1b5e20'),
        leftIndent=10, spaceAfter=3)
    s['footer'] = ParagraphStyle('Footer', parent=styles['Normal'],
        fontSize=8, textColor=colors.gray, alignment=TA_CENTER)
    return s


def ajouter_page_garde(story, sujet, niveau, duree, mode_label, s):
    story.append(Spacer(1, 3 * cm))
    story.append(Paragraph("SKILLFLOW FORMATION IA", s['sous_titre']))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(sujet.upper(), s['titre_page']))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(mode_label, s['sous_titre']))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(
        f"Niveau {niveau.capitalize()}  •  {duree} jours  •  {datetime.now().strftime('%d/%m/%Y')}",
        s['badge']))
    story.append(Spacer(1, 1 * cm))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#3949ab')))
    story.append(PageBreak())


def ajouter_footer(story, sujet, s):
    story.append(Spacer(1, 0.5 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.gray))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        f"Formation {sujet} — SkillFlow Formation IA — {datetime.now().strftime('%d/%m/%Y')}",
        s['footer']))


def code_to_pdf(code_text, s):
    """Convertit un bloc de code en paragraphe PDF."""
    safe = code_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    safe = safe.replace('\n', '<br/>').replace('    ', '&nbsp;&nbsp;&nbsp;&nbsp;')
    return Paragraph(safe, s['code'])


# ==============================================================================
# MODE 1 : COURS COMPLET
# ==============================================================================

def generer_pdf_cours_complet(sujet: str, niveau: str, duree: int, data: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    ajouter_page_garde(story, sujet, niveau, duree, "📖 COURS COMPLET", s)

    # Table des matières
    story.append(Paragraph("TABLE DES MATIÈRES", s['chapitre']))
    story.append(Spacer(1, 0.3 * cm))
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"Chapitre {i} — {ch['titre']}", s['plan_jour']))
        for j, (titre_sec, _, _) in enumerate(ch['sections'], 1):
            story.append(Paragraph(f"  {i}.{j}. {titre_sec}", s['corps']))
    story.append(PageBreak())

    # Chapitres
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"CHAPITRE {i} — {ch['titre']}", s['chapitre']))

        # Objectifs du chapitre
        story.append(Paragraph("🎯 Objectifs", s['section']))
        for obj in ch.get('objectifs', []):
            story.append(Paragraph(f"✓ {obj}", s['objectif']))
        story.append(Spacer(1, 0.3 * cm))

        # Concepts clés
        if ch.get('concepts_cles'):
            concepts = " • ".join(ch['concepts_cles'])
            story.append(Paragraph(f"🔑 Concepts clés : {concepts}", s['corps']))
            story.append(Spacer(1, 0.2 * cm))

        # Sections
        for j, (titre_sec, explication, code) in enumerate(ch['sections'], 1):
            story.append(Paragraph(f"{i}.{j} — {titre_sec}", s['section']))
            story.append(Paragraph(explication, s['corps']))
            story.append(Spacer(1, 0.2 * cm))
            story.append(code_to_pdf(code, s))
            story.append(Spacer(1, 0.3 * cm))

        # Erreurs fréquentes
        story.append(Paragraph("⚠️ Erreurs fréquentes à éviter", s['section']))
        for err in ch.get('erreurs', []):
            story.append(Paragraph(f"⚠ {err}", s['erreur']))
        story.append(Spacer(1, 0.3 * cm))
        story.append(PageBreak())

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_cours_complet(sujet: str, niveau: str, duree: int, data: dict) -> None:
    st.markdown(f"## 📖 Cours Complet — {sujet.upper()}")
    st.markdown(f"**Niveau :** {niveau} | **Durée :** {duree} jours | **{len(data['chapitres'])} chapitres**")
    st.markdown("---")

    for i, ch in enumerate(data['chapitres'], 1):
        with st.expander(f"📚 Chapitre {i} — {ch['titre']}", expanded=(i == 1)):
            # Objectifs
            st.markdown("**🎯 Objectifs du chapitre :**")
            for obj in ch.get('objectifs', []):
                st.markdown(f"  ✅ {obj}")

            if ch.get('concepts_cles'):
                st.markdown("**🔑 Concepts clés :** " + " · ".join(ch['concepts_cles']))

            st.markdown("---")
            for j, (titre_sec, explication, code) in enumerate(ch['sections'], 1):
                st.markdown(f"### {i}.{j} — {titre_sec}")
                st.markdown(explication)
                st.code(code, language="python")
                st.markdown("")

            st.markdown("**⚠️ Erreurs fréquentes :**")
            for err in ch.get('erreurs', []):
                st.warning(f"⚠ {err}")

    st.markdown("---")
    pdf = generer_pdf_cours_complet(sujet, niveau, duree, data)
    st.download_button(
        "📥 Télécharger le cours complet (PDF)",
        data=pdf,
        file_name=f"cours_{sujet.lower().replace(' ', '_')}.pdf",
        mime="application/pdf",
        type="primary",
    )


# ==============================================================================
# MODE 2 : EXERCICES SEULEMENT
# ==============================================================================

def generer_pdf_exercices(sujet: str, niveau: str, data: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    ajouter_page_garde(story, sujet, niveau, 0, "🏋️ CAHIER D'EXERCICES", s)

    # Compteur global
    num_ex = 0
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"CHAPITRE {i} — {ch['titre']}", s['chapitre']))
        story.append(Spacer(1, 0.3 * cm))

        for ex in ch.get('exercices', []):
            num_ex += 1
            # En-tête exercice
            diff_color = {
                'Débutant': '#2e7d32', 'Intermédiaire': '#e65100', 'Avancé': '#b71c1c', 'Expert': '#4a148c'
            }.get(ex.get('difficulte', ''), '#1a237e')

            data_header = [[
                f"Exercice {num_ex} — {ex['titre']}",
                ex.get('difficulte', ''),
                f"⏱ {ex.get('duree', '?')}"
            ]]
            tbl = Table(data_header, colWidths=[11*cm, 3*cm, 3*cm])
            tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#e8eaf6')),
                ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#3949ab')),
                ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.HexColor('#e8eaf6')]),
                ('TEXTCOLOR', (1, 0), (1, 0), colors.HexColor(diff_color)),
            ]))
            story.append(tbl)
            story.append(Spacer(1, 0.3 * cm))

            # Énoncé
            story.append(Paragraph("📋 Énoncé :", s['exercice_titre']))
            for ligne in ex['enonce'].split('\n'):
                if ligne.strip():
                    story.append(Paragraph(ligne.strip(), s['corps']))
            story.append(Spacer(1, 0.3 * cm))

            # Espace réponse (en-tête)
            story.append(Paragraph("📝 Votre solution :", s['solution_titre']))
            story.append(Spacer(1, 0.2 * cm))
            # Lignes vides pour écrire
            for _ in range(8):
                story.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor('#cccccc')))
                story.append(Spacer(1, 0.4 * cm))

            story.append(Spacer(1, 0.5 * cm))

        story.append(PageBreak())

    # Section corrigés (page séparée)
    story.append(Paragraph("CORRIGÉS DÉTAILLÉS", s['chapitre']))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#2e7d32')))
    story.append(Spacer(1, 0.5 * cm))

    num_ex = 0
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"Chapitre {i} — {ch['titre']}", s['section']))
        for ex in ch.get('exercices', []):
            num_ex += 1
            story.append(Paragraph(f"✅ Corrigé Exercice {num_ex} — {ex['titre']}", s['solution_titre']))
            story.append(code_to_pdf(ex['solution'], s))
            story.append(Spacer(1, 0.4 * cm))

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_exercices(sujet: str, niveau: str, data: dict) -> None:
    st.markdown(f"## 🏋️ Exercices — {sujet.upper()}")
    st.markdown(f"**Niveau :** {niveau} | **{sum(len(ch.get('exercices', [])) for ch in data['chapitres'])} exercices au total**")

    couleur_diff = {'Débutant': 'green', 'Intermédiaire': 'orange', 'Avancé': 'red', 'Expert': 'violet'}
    afficher_solutions = st.toggle("👁️ Afficher les solutions", value=False)

    num_ex = 0
    for i, ch in enumerate(data['chapitres'], 1):
        st.markdown(f"### 📚 Chapitre {i} — {ch['titre']}")
        for ex in ch.get('exercices', []):
            num_ex += 1
            diff = ex.get('difficulte', 'Débutant')
            couleur = couleur_diff.get(diff, 'blue')

            with st.container():
                col1, col2, col3 = st.columns([5, 1, 1])
                with col1:
                    st.markdown(f"**Exercice {num_ex} — {ex['titre']}**")
                with col2:
                    st.markdown(f":{couleur}[{diff}]")
                with col3:
                    st.markdown(f"⏱ {ex.get('duree', '?')}")

                st.markdown("**📋 Énoncé :**")
                for ligne in ex['enonce'].split('\n'):
                    if ligne.strip():
                        st.markdown(f"  {ligne}")

                if afficher_solutions:
                    with st.expander("✅ Voir la solution"):
                        st.code(ex['solution'], language="python")

                st.markdown("---")

    pdf = generer_pdf_exercices(sujet, niveau, data)
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "📥 Télécharger cahier d'exercices (PDF)",
            data=pdf,
            file_name=f"exercices_{sujet.lower().replace(' ', '_')}.pdf",
            mime="application/pdf",
            type="primary",
        )
    with col2:
        st.info(f"💡 Le PDF inclut les énoncés ET les corrigés dans des sections séparées")


# ==============================================================================
# MODE 3 : QUIZ
# ==============================================================================

def generer_pdf_quiz(sujet: str, niveau: str, data: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    ajouter_page_garde(story, sujet, niveau, 0, f"❓ QUIZ D'ÉVALUATION — {len(data['quiz'])} QUESTIONS", s)

    # Questions (sans réponses)
    story.append(Paragraph("QUESTIONS", s['chapitre']))
    story.append(Paragraph(
        f"Répondez à toutes les questions sans regarder le corrigé. Score minimum : 8/{len(data['quiz'])}",
        s['corps']))
    story.append(Spacer(1, 0.3 * cm))

    for k, (question, _) in enumerate(data['quiz'], 1):
        story.append(Paragraph(f"Q{k}. {question}", s['quiz_q']))
        for _ in range(3):
            story.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 0.35 * cm))
        story.append(Spacer(1, 0.2 * cm))

    story.append(PageBreak())

    # Corrigé
    story.append(Paragraph("CORRIGÉ DÉTAILLÉ", s['chapitre']))
    story.append(Spacer(1, 0.3 * cm))

    for k, (question, reponse) in enumerate(data['quiz'], 1):
        story.append(Paragraph(f"Q{k}. {question}", s['quiz_q']))
        story.append(Paragraph(f"✅ {reponse}", s['quiz_r']))
        story.append(HRFlowable(width="60%", thickness=0.3, color=colors.HexColor('#e0e0e0')))
        story.append(Spacer(1, 0.2 * cm))

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_quiz(sujet: str, niveau: str, data: dict) -> None:
    st.markdown(f"## ❓ Quiz — {sujet.upper()}")
    st.markdown(f"**{len(data['quiz'])} questions** | Score minimum requis : **8/{len(data['quiz'])}**")

    mode_quiz = st.radio("Mode :", ["📝 Révision (questions + réponses)", "🎯 Évaluation (questions seulement)"],
                          horizontal=True)

    score = 0
    if mode_quiz.startswith("🎯"):
        st.info("Répondez à chaque question mentalement, puis révélez la réponse.")

    for k, (question, reponse) in enumerate(data['quiz'], 1):
        with st.container():
            st.markdown(f"**Q{k}. {question}**")
            if mode_quiz.startswith("📝"):
                st.success(f"✅ {reponse}")
            else:
                if st.button(f"Révéler réponse Q{k}", key=f"quiz_{k}"):
                    st.success(f"✅ {reponse}")
            st.markdown("---")

    pdf = generer_pdf_quiz(sujet, niveau, data)
    st.download_button(
        "📥 Télécharger le quiz (PDF)",
        data=pdf,
        file_name=f"quiz_{sujet.lower().replace(' ', '_')}.pdf",
        mime="application/pdf",
        type="primary",
    )


# ==============================================================================
# MODE 4 : PLAN DÉTAILLÉ
# ==============================================================================

def generer_pdf_plan(sujet: str, niveau: str, duree: int, data: dict, ressources: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    ajouter_page_garde(story, sujet, niveau, duree, "🗓️ PLAN DE FORMATION DÉTAILLÉ", s)

    # Vue d'ensemble
    story.append(Paragraph("VUE D'ENSEMBLE", s['chapitre']))
    story.append(Paragraph(data.get('description', ''), s['corps']))
    story.append(Spacer(1, 0.3 * cm))

    # Stats
    nb_exercices = sum(len(ch.get('exercices', [])) for ch in data['chapitres'])
    data_stats = [
        ["📚 Chapitres", "🏋️ Exercices", "❓ Quiz", "📅 Durée"],
        [str(len(data['chapitres'])), str(nb_exercices), str(len(data.get('quiz', []))), f"{duree} jours"]
    ]
    tbl = Table(data_stats, colWidths=[4*cm, 4*cm, 4*cm, 4*cm])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#e8eaf6')),
        ('BOX', (0, 0), (-1, -1), 2, colors.HexColor('#3949ab')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#9fa8da')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.5 * cm))

    # Planning jour par jour
    story.append(Paragraph("PLANNING JOUR PAR JOUR", s['chapitre']))
    plan = data.get('plan_jours', [])
    data_plan = [["Jour", "Thème principal", "Compétences acquises"]]
    for jour_data in plan:
        if isinstance(jour_data, tuple) and len(jour_data) >= 3:
            jour, theme, competences = jour_data[0], jour_data[1], " | ".join(jour_data[2])
        elif isinstance(jour_data, tuple) and len(jour_data) == 2:
            jour, theme, competences = jour_data[0], jour_data[1], ""
        else:
            jour, theme, competences = str(jour_data), "", ""
        data_plan.append([jour, theme, competences])

    tbl_plan = Table(data_plan, colWidths=[2.5*cm, 7*cm, 6*cm])
    tbl_plan.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3949ab')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4ff')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#9fa8da')),
        ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#3949ab')),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('WORDWRAP', (1, 1), (-1, -1), True),
    ]))
    story.append(tbl_plan)
    story.append(Spacer(1, 0.5 * cm))
    story.append(PageBreak())

    # Plan détaillé par chapitre
    story.append(Paragraph("CONTENU DÉTAILLÉ PAR CHAPITRE", s['chapitre']))
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"Chapitre {i} — {ch['titre']}", s['section']))

        # Objectifs
        for obj in ch.get('objectifs', []):
            story.append(Paragraph(f"→ {obj}", s['objectif']))

        # Sections couvertes
        story.append(Paragraph("Sections couvertes :", s['corps']))
        for j, (titre_sec, _, _) in enumerate(ch['sections'], 1):
            story.append(Paragraph(f"  {i}.{j}. {titre_sec}", s['corps']))

        # Exercices listés
        nb_ex_ch = len(ch.get('exercices', []))
        if nb_ex_ch:
            story.append(Paragraph(f"Exercices ({nb_ex_ch}) :", s['corps']))
            for ex in ch['exercices']:
                story.append(Paragraph(
                    f"  • [{ex.get('difficulte', '')} — {ex.get('duree', '')}] {ex['titre']}",
                    s['corps']))

        story.append(Spacer(1, 0.3 * cm))

    # Ressources
    story.append(PageBreak())
    story.append(Paragraph("RESSOURCES RECOMMANDÉES", s['chapitre']))
    data_res = [["Type", "Lien"]]
    for k, v in ressources.items():
        data_res.append([k.capitalize(), v])

    tbl_res = Table(data_res, colWidths=[4*cm, 12*cm])
    tbl_res.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4ff')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
        ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#3949ab')),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('WORDWRAP', (1, 1), (1, -1), True),
    ]))
    story.append(tbl_res)

    # Checklist
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph("CHECKLIST DE PROGRESSION", s['chapitre']))
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"☐ Chapitre {i} : {ch['titre']}", s['plan_jour']))
    story.append(Paragraph("☐ Tous les exercices complétés", s['plan_jour']))
    story.append(Paragraph(f"☐ Quiz réussi (8/{len(data.get('quiz', []))} minimum)", s['plan_jour']))
    story.append(Paragraph("☐ Projet final terminé et documenté", s['plan_jour']))

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_plan(sujet: str, niveau: str, duree: int, data: dict, ressources: dict) -> None:
    st.markdown(f"## 🗓️ Plan Détaillé — {sujet.upper()}")
    st.markdown(f"**Niveau :** {niveau} | **Durée :** {duree} jours")

    # Stats
    nb_exercices = sum(len(ch.get('exercices', [])) for ch in data['chapitres'])
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📚 Chapitres", len(data['chapitres']))
    col2.metric("🏋️ Exercices", nb_exercices)
    col3.metric("❓ Quiz", len(data.get('quiz', [])))
    col4.metric("📅 Durée", f"{duree} j")

    st.markdown("---")
    st.markdown("### 📅 Planning Jour par Jour")
    for jour_data in data.get('plan_jours', []):
        if isinstance(jour_data, tuple) and len(jour_data) >= 3:
            jour, theme, competences = jour_data[0], jour_data[1], jour_data[2]
        elif isinstance(jour_data, tuple) and len(jour_data) == 2:
            jour, theme, competences = jour_data[0], jour_data[1], []
        else:
            continue
        with st.container():
            col1, col2 = st.columns([1, 4])
            with col1:
                st.markdown(f"**{jour}**")
            with col2:
                st.markdown(f"**{theme}**")
                if competences:
                    st.markdown(" · ".join([f"`{c}`" for c in competences]))
        st.markdown("---")

    st.markdown("### 📚 Contenu par Chapitre")
    for i, ch in enumerate(data['chapitres'], 1):
        with st.expander(f"Chapitre {i} — {ch['titre']}"):
            st.markdown("**Objectifs :**")
            for obj in ch.get('objectifs', []):
                st.markdown(f"  ✅ {obj}")
            st.markdown("**Sections :**")
            for j, (titre_sec, _, _) in enumerate(ch['sections'], 1):
                st.markdown(f"  {i}.{j}. {titre_sec}")
            st.markdown(f"**Exercices ({len(ch.get('exercices', []))}) :**")
            for ex in ch.get('exercices', []):
                st.markdown(f"  • [{ex.get('difficulte', '')} — {ex.get('duree', '')}] {ex['titre']}")

    st.markdown("---")
    st.markdown("### 🔗 Ressources Recommandées")
    cols = st.columns(3)
    for idx, (k, v) in enumerate(ressources.items()):
        with cols[idx % 3]:
            st.markdown(f"**{k.capitalize()}**")
            st.markdown(f"[🔗 Accéder]({v})")

    st.markdown("---")
    pdf = generer_pdf_plan(sujet, niveau, duree, data, ressources)
    st.download_button(
        "📥 Télécharger le plan (PDF)",
        data=pdf,
        file_name=f"plan_{sujet.lower().replace(' ', '_')}.pdf",
        mime="application/pdf",
        type="primary",
    )


# ==============================================================================
# MODE 5 : PDFs PAR CHAPITRE
# ==============================================================================

def generer_pdf_chapitre(sujet: str, niveau: str, num: int, ch: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    # Page de garde du chapitre
    story.append(Spacer(1, 2 * cm))
    story.append(Paragraph(sujet.upper(), s['sous_titre']))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(f"CHAPITRE {num}", s['titre_page']))
    story.append(Paragraph(ch['titre'], s['sous_titre']))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(f"Niveau {niveau.capitalize()}  •  {datetime.now().strftime('%d/%m/%Y')}", s['badge']))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#3949ab')))
    story.append(Spacer(1, 0.5 * cm))

    # Objectifs
    if ch.get('objectifs'):
        story.append(Paragraph("🎯 Objectifs du chapitre", s['section']))
        for obj in ch['objectifs']:
            story.append(Paragraph(f"✓ {obj}", s['objectif']))
        story.append(Spacer(1, 0.3 * cm))

    # Concepts clés
    if ch.get('concepts_cles'):
        story.append(Paragraph("🔑 Concepts clés : " + " • ".join(ch['concepts_cles']), s['corps']))
        story.append(Spacer(1, 0.2 * cm))

    story.append(PageBreak())

    # Contenu du cours
    story.append(Paragraph("COURS", s['chapitre']))
    for j, (titre_sec, explication, code) in enumerate(ch['sections'], 1):
        story.append(Paragraph(f"{num}.{j} — {titre_sec}", s['section']))
        story.append(Paragraph(explication, s['corps']))
        story.append(Spacer(1, 0.2 * cm))
        story.append(code_to_pdf(code, s))
        story.append(Spacer(1, 0.3 * cm))

    story.append(PageBreak())

    # Exercices du chapitre
    story.append(Paragraph("EXERCICES", s['chapitre']))
    for idx, ex in enumerate(ch.get('exercices', []), 1):
        story.append(Paragraph(f"Exercice {idx} — {ex['titre']}", s['exercice_titre']))
        story.append(Paragraph(f"Difficulté : {ex.get('difficulte', '')} | Durée : {ex.get('duree', '')}", s['corps']))
        story.append(Spacer(1, 0.2 * cm))
        story.append(Paragraph("📋 Énoncé :", s['corps']))
        for ligne in ex['enonce'].split('\n'):
            if ligne.strip():
                story.append(Paragraph(ligne, s['corps']))
        story.append(Spacer(1, 0.3 * cm))
        # Espace réponse
        for _ in range(6):
            story.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 0.35 * cm))
        story.append(Spacer(1, 0.3 * cm))

    # Corrigés
    story.append(PageBreak())
    story.append(Paragraph("CORRIGÉS", s['chapitre']))
    for idx, ex in enumerate(ch.get('exercices', []), 1):
        story.append(Paragraph(f"✅ Corrigé {idx} — {ex['titre']}", s['solution_titre']))
        story.append(code_to_pdf(ex['solution'], s))
        story.append(Spacer(1, 0.3 * cm))

    # Erreurs fréquentes
    story.append(PageBreak())
    story.append(Paragraph("⚠️ ERREURS FRÉQUENTES", s['chapitre']))
    for err in ch.get('erreurs', []):
        story.append(Paragraph(f"• {err}", s['erreur']))

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_chapitres_pdf(sujet: str, niveau: str, duree: int, data: dict) -> None:
    st.markdown(f"## 📚 PDFs par Chapitre — {sujet.upper()}")
    st.markdown(f"**{len(data['chapitres'])} chapitres** — Un PDF complet par chapitre avec cours, exercices et corrigés")
    st.markdown("---")

    st.info(
        f"💡 Cette formation est décomposée en **{len(data['chapitres'])} modules indépendants**. "
        f"Chaque PDF contient : le cours complet, les exercices pratiques et les corrigés détaillés."
    )

    # Aperçu de tous les chapitres
    st.markdown("### 📋 Aperçu des chapitres")
    for i, ch in enumerate(data['chapitres'], 1):
        nb_ex = len(ch.get('exercices', []))
        nb_sec = len(ch['sections'])
        with st.expander(f"Chapitre {i} — {ch['titre']}  |  {nb_sec} sections  |  {nb_ex} exercices"):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**🎯 Objectifs :**")
                for obj in ch.get('objectifs', []):
                    st.markdown(f"  ✅ {obj}")
            with col2:
                st.markdown("**🔑 Concepts couverts :**")
                for c in ch.get('concepts_cles', []):
                    st.markdown(f"  • `{c}`")

    st.markdown("---")

    # Téléchargements individuels
    st.markdown("### 📥 Télécharger chaque chapitre")
    cols = st.columns(min(len(data['chapitres']), 2))
    for i, ch in enumerate(data['chapitres'], 1):
        with cols[(i-1) % 2]:
            nb_ex = len(ch.get('exercices', []))
            st.markdown(f"**Chapitre {i}** — {ch['titre']}")
            st.markdown(f"*{len(ch['sections'])} sections · {nb_ex} exercices*")

            if st.button(f"🔄 Générer Chapitre {i}", key=f"gen_ch_{i}"):
                with st.spinner(f"Génération du chapitre {i}..."):
                    pdf_ch = generer_pdf_chapitre(sujet, niveau, i, ch)
                st.download_button(
                    f"📥 Télécharger Chapitre {i} (PDF)",
                    data=pdf_ch,
                    file_name=f"{sujet.lower().replace(' ', '_')}_chapitre{i}.pdf",
                    mime="application/pdf",
                    key=f"dl_ch_{i}",
                )
            st.markdown("---")

    # Générer tous les chapitres
    st.markdown("### 📦 Générer tous les chapitres")
    if st.button("🚀 Générer tous les PDFs en une fois", type="primary"):
        progress = st.progress(0)
        pdfs = []
        for i, ch in enumerate(data['chapitres'], 1):
            progress.progress(i / len(data['chapitres']))
            pdf_ch = generer_pdf_chapitre(sujet, niveau, i, ch)
            pdfs.append((f"{sujet.lower().replace(' ', '_')}_chapitre{i}_{ch['titre'][:20].replace(' ', '_')}.pdf",
                         pdf_ch.getvalue()))
        progress.empty()

        # Créer un ZIP
        import zipfile
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            for nom, contenu in pdfs:
                zf.writestr(nom, contenu)
        zip_buffer.seek(0)

        st.success(f"✅ {len(data['chapitres'])} PDFs générés !")
        st.download_button(
            f"📦 Télécharger tous les chapitres ({len(data['chapitres'])} PDFs zippés)",
            data=zip_buffer,
            file_name=f"formation_{sujet.lower().replace(' ', '_')}_chapitres.zip",
            mime="application/zip",
            type="primary",
        )


# ==============================================================================
# CONTENU GÉNÉRIQUE (pour sujets non répertoriés)
# ==============================================================================

def construire_data_depuis_domaine(sujet: str, niveau: str, duree: int, d: dict) -> dict:
    """
    Convertit une entrée DOMAINES_ETENDUS en structure identique à SUJETS_DATA.
    Génère 4 chapitres complets avec exercices, erreurs, objectifs, quiz et plan.
    """
    chapitres = []
    for idx_ch, titre_ch in enumerate(d["chapitres_titres"]):
        competence_ch = d["competences"][idx_ch] if idx_ch < len(d["competences"]) else ""
        outil_ch = d["outils"][idx_ch] if idx_ch < len(d["outils"]) else d["outils"][0] if d["outils"] else sujet
        exercice_ch = d["exercices_types"][idx_ch] if idx_ch < len(d["exercices_types"]) else f"Exercice pratique {idx_ch+1}"

        ch = {
            "titre": titre_ch,
            "sections": [
                (f"Introduction : {titre_ch}",
                 f"Ce chapitre couvre : {titre_ch}. Compétence visée : {competence_ch}. "
                 f"Domaine : {d['domaine']}. Prérequis : {d['prerequis']}. "
                 f"Débouchés : {', '.join(d['debouches'][:2])}.",
                 f"# {sujet} — {titre_ch}\n"
                 f"# Outil principal : {outil_ch}\n"
                 f"# Objectif : {competence_ch}\n\n"
                 f"# Installation\n# pip install {outil_ch.lower().replace(' ', '-').replace('/', '-')}\n\n"
                 f"# Exemple de base\nprint('Démarrage : {titre_ch}')"),
                (f"Concepts clés et bonnes pratiques",
                 f"Les concepts essentiels de ce chapitre incluent les fondamentaux de {titre_ch.lower()}, "
                 f"les patterns recommandés et les erreurs à éviter dans le domaine {d['domaine']}.",
                 f"# Concepts clés — {titre_ch}\n"
                 f"# 1. Comprendre la théorie fondamentale\n"
                 f"# 2. Appliquer les bonnes pratiques du domaine\n"
                 f"# 3. Éviter les pièges classiques\n"
                 f"# 4. Pratiquer avec des exemples réels\n\n"
                 f"# Ressources : {', '.join(d['outils'][:3])}"),
            ],
            "exercices": [
                {
                    "titre": exercice_ch,
                    "difficulte": "Débutant" if idx_ch == 0 else ("Intermédiaire" if idx_ch == 1 else "Avancé"),
                    "duree": "45 min" if idx_ch == 0 else ("90 min" if idx_ch == 1 else "2h"),
                    "enonce": (
                        f"Réalisez l'exercice suivant sur {titre_ch} :\n"
                        f"1. Préparer votre environnement ({outil_ch})\n"
                        f"2. Implémenter la fonctionnalité principale\n"
                        f"3. Tester avec différents cas d'usage\n"
                        f"4. Documenter votre code\n"
                        f"Objectif : {competence_ch}"
                    ),
                    "solution": (
                        f"# Solution — {exercice_ch}\n"
                        f"# Étape 1 : Setup {outil_ch}\n"
                        f"# Étape 2 : Implémentation\n"
                        f"# Voir la documentation officielle de {outil_ch} pour les détails\n\n"
                        f"# Concepts appliqués :\n"
                        f"# - {competence_ch}\n"
                        f"# - Bonnes pratiques {d['domaine']}\n"
                        f"# - Tests et validation"
                    ),
                },
            ],
            "erreurs": [
                f"Ne pas lire la documentation de {outil_ch} avant de commencer → perte de temps",
                f"Sauter les fondamentaux de {titre_ch.lower()} → bases fragiles",
                f"Ne pas pratiquer régulièrement → oubli rapide des concepts",
            ],
            "objectifs": [
                competence_ch,
                f"Maîtriser les outils : {outil_ch}",
                f"Appliquer les bonnes pratiques de {d['domaine']}",
            ],
            "concepts_cles": [outil_ch] + [o for o in d["outils"][1:4] if o != outil_ch],
        }
        chapitres.append(ch)

    plan_jours = []
    for j_data in d.get("plan_jours_texte", []):
        if isinstance(j_data, tuple) and len(j_data) >= 2:
            plan_jours.append((j_data[0], j_data[1], []))
        else:
            plan_jours.append(("Jour", str(j_data), []))

    quiz_raw = d.get("quiz_qa", [])
    quiz = [(q, r) for q, r in quiz_raw]

    return {
        "titre": f"{sujet.upper()} — {d['titre' if 'titre' in d else 'domaine']}",
        "description": d["description"],
        "chapitres": chapitres,
        "quiz": quiz,
        "plan_jours": plan_jours[:min(len(plan_jours), duree)],
    }


def generer_data_generique(sujet: str, niveau: str, duree: int) -> dict:
    """Génère une structure de données pour tout sujet non répertorié."""
    chapitres = [
        {
            "titre": f"Installation et Fondamentaux de {sujet}",
            "sections": [
                (f"Introduction à {sujet}",
                 f"{sujet} est un outil/langage/framework largement utilisé dans l'industrie. "
                 f"Cette formation niveau {niveau} vous guide de l'installation jusqu'aux projets professionnels.",
                 f"# Installation de {sujet}\n# Vérifier l'installation\n# Créer votre premier projet\n# Hello World !"),
                ("Structure et architecture",
                 f"Comprendre la structure d'un projet {sujet} est essentiel avant d'écrire du code.",
                 f"# Structure recommandée\n# projet/\n#   src/       ← code source\n#   tests/     ← tests\n#   docs/      ← documentation\n#   README.md"),
            ],
            "exercices": [
                {"titre": f"Premier programme {sujet}", "difficulte": "Débutant", "duree": "30 min",
                 "enonce": f"Installer {sujet}, configurer l'environnement et créer un programme 'Hello World' fonctionnel.",
                 "solution": f"# Solution : suivre la documentation officielle de {sujet}\n# Étape 1 : Installation\n# Étape 2 : Configuration\n# Étape 3 : Premier programme"},
            ],
            "erreurs": [f"Ne pas vérifier l'installation → erreurs en cascade",
                        f"Ignorer les messages d'erreur → problèmes difficiles à déboguer"],
            "objectifs": [f"Installer et configurer {sujet}", f"Comprendre l'architecture de base"],
            "concepts_cles": ["installation", "configuration", "structure", "premier projet"],
        },
        {
            "titre": f"Concepts Fondamentaux de {sujet}",
            "sections": [
                ("Syntaxe et types de base",
                 f"Les bases de {sujet} : syntaxe, types de données, structures de contrôle.",
                 f"# Types de base en {sujet}\n# Structures de contrôle\n# Fonctions et modules"),
                ("Structures de données",
                 f"Les structures de données natives de {sujet} et leurs opérations principales.",
                 f"# Collections : listes, maps, sets\n# Opérations : ajout, suppression, recherche, tri"),
            ],
            "exercices": [
                {"titre": "Manipulation des structures de données", "difficulte": "Débutant", "duree": "45 min",
                 "enonce": f"Créer un programme qui utilise les principales structures de données de {sujet}.",
                 "solution": f"# Utiliser les structures natives de {sujet}\n# Pratiquer les opérations CRUD"},
            ],
            "erreurs": ["Confondre types mutables et immuables", "Choisir la mauvaise structure de données"],
            "objectifs": [f"Maîtriser la syntaxe de {sujet}", "Utiliser les structures de données efficacement"],
            "concepts_cles": ["syntaxe", "types", "boucles", "fonctions", "modules"],
        },
        {
            "titre": f"Fonctionnalités Avancées de {sujet}",
            "sections": [
                ("Patterns et bonnes pratiques",
                 f"Les patterns avancés de {sujet} pour écrire du code maintenable et performant.",
                 f"# Pattern 1 : gestion des erreurs\n# Pattern 2 : modularité\n# Pattern 3 : tests\n# Pattern 4 : documentation"),
                ("Bibliothèques et écosystème",
                 f"L'écosystème de {sujet} : bibliothèques incontournables et outils de productivité.",
                 f"# Bibliothèques essentielles de {sujet}\n# Gestionnaire de paquets\n# Outils de test\n# Linter et formateur de code"),
            ],
            "exercices": [
                {"titre": f"Application intermédiaire avec {sujet}", "difficulte": "Intermédiaire", "duree": "90 min",
                 "enonce": f"Construire une application qui utilise les fonctionnalités avancées de {sujet} et intègre des bibliothèques tierces.",
                 "solution": f"# Architecture modulaire\n# Gestion des erreurs robuste\n# Tests unitaires\n# Documentation"},
            ],
            "erreurs": ["Ne pas gérer les exceptions → crashes inattendus", "Réinventer la roue au lieu des bibliothèques existantes"],
            "objectifs": ["Appliquer les bonnes pratiques de développement", f"Intégrer l'écosystème de {sujet}"],
            "concepts_cles": ["patterns", "bibliothèques", "tests", "documentation", "qualité"],
        },
        {
            "titre": f"Projet Final — Application Complète {sujet}",
            "sections": [
                ("Cahier des charges et architecture",
                 f"Concevoir et implémenter une application complète avec {sujet} en appliquant toutes les notions vues.",
                 f"# Architecture du projet final\n# src/\n#   models/    ← données\n#   services/  ← logique\n#   api/       ← interface\n# tests/      ← tests complets"),
                ("Tests, documentation et déploiement",
                 "Tester, documenter et déployer votre application de manière professionnelle.",
                 f"# Tests unitaires et d'intégration\n# Documentation API\n# Déploiement\n# Monitoring et logs"),
            ],
            "exercices": [
                {"titre": "Projet final complet", "difficulte": "Avancé", "duree": "4-8h",
                 "enonce": f"Développer une application {sujet} complète avec :\n- CRUD complet\n- Gestion des erreurs\n- Tests unitaires\n- Documentation\n- Déploiement",
                 "solution": f"# Solution complète\n# Voir le dépôt GitHub du projet\n# Toutes les fonctionnalités documentées\n# Tests avec couverture > 80%"},
            ],
            "erreurs": ["Négliger les tests → bugs découverts trop tard", "Ne pas documenter → code impossible à maintenir"],
            "objectifs": [f"Réaliser un projet {sujet} de bout en bout", "Maîtriser le cycle de développement complet"],
            "concepts_cles": ["architecture", "CRUD", "tests", "documentation", "déploiement", "CI/CD"],
        },
    ]

    quiz = [
        (f"Qu'est-ce que {sujet} et dans quel contexte est-il utilisé ?",
         f"{sujet} est un outil professionnel utilisé pour développer des applications robustes. Très demandé sur le marché de l'emploi."),
        ("Comment installer et configurer l'environnement de développement ?",
         "Télécharger depuis le site officiel, installer en ajoutant au PATH, vérifier avec la commande version, configurer l'éditeur."),
        ("Quelle est la différence entre les structures de données mutables et immuables ?",
         "Mutables : peuvent être modifiées après création. Immuables : ne peuvent pas changer, garantissent l'intégrité des données."),
        (f"Comment gérer les erreurs de manière robuste dans {sujet} ?",
         "Utiliser les mécanismes de gestion d'exceptions, valider les entrées, prévoir les cas limites, logger les erreurs."),
        ("Qu'est-ce que le principe DRY et pourquoi est-il important ?",
         "Don't Repeat Yourself — factoriser le code dupliqué. Réduit les bugs, facilite la maintenance et l'évolution."),
        (f"Comment organiser un projet {sujet} de manière professionnelle ?",
         "Séparer le code en modules par responsabilité, écrire des tests, documenter, utiliser git pour le versioning."),
        ("Qu'est-ce qu'un test unitaire et pourquoi en écrire ?",
         "Test qui vérifie le comportement d'une seule fonction de manière isolée. Détecte les régressions, permet de refactoriser en confiance."),
        ("Comment optimiser les performances ?",
         "Profiler pour identifier les goulots d'étranglement, mettre en cache les calculs coûteux, optimiser les accès aux données."),
        ("Quelles sont les bonnes pratiques de nommage ?",
         "Noms expressifs qui décrivent le rôle. Éviter les abréviations cryptiques. Cohérence dans tout le projet."),
        (f"Comment rester à jour avec les évolutions de {sujet} ?",
         "Suivre la documentation officielle, les changelogs, la communauté GitHub/forums, pratiquer régulièrement."),
    ]

    plan_jours = [
        ("Jour 1", f"Introduction & Installation de {sujet}", [f"install", "hello world", "config"]),
        ("Jour 2", "Fondamentaux et syntaxe de base", ["variables", "types", "fonctions"]),
        ("Jour 3", "Structures de données et collections", ["lists", "maps", "sets"]),
        ("Jour 4", "Fonctionnalités avancées et patterns", ["patterns", "erreurs", "modules"]),
        ("Jour 5", "Bibliothèques et écosystème", ["libs", "packages", "outils"]),
        ("Jour 6", "Tests, qualité et bonnes pratiques", ["tests", "lint", "doc"]),
        ("Jour 7", "Projet final : application complète", ["CRUD", "déploiement", "CI/CD"]),
    ]

    return {
        "titre": f"{sujet.upper()} — Formation Complète",
        "description": f"{sujet} est un outil/langage/framework professionnel. Cette formation couvre les fondamentaux jusqu'aux sujets avancés.",
        "chapitres": chapitres[:min(len(chapitres), max(3, duree // 2))],
        "quiz": quiz,
        "plan_jours": plan_jours[:min(len(plan_jours), duree)],
    }


# ==============================================================================
# INTERFACE PRINCIPALE
# ==============================================================================

def afficher_sidebar(tokenizer=None, modele=None) -> tuple:
    with st.sidebar:
        st.markdown("### 🎯 SkillFlow Formation IA")
        st.markdown("---")

        # ==========================================================================
        # ASSISTANT VOCAL + IA LOCALE (CODE EXISTANT AMÉLIORÉ)
        # ==========================================================================
        st.header("🎤 Assistant IA Vocal")

        # Utiliser les variables de session (maintenant initialisées)
        vocal_ok = st.session_state.get("vocal_ok", False)
        
        # Afficher le statut vocal
        col_v, col_t = st.columns(2)
        with col_v:
            if vocal_ok:
                st.success("🎤 OK")
            else:
                st.error("🎤 ✗")
        with col_t:
            # Vérifier TTS
            tts_ok = TTS_DISPONIBLE or _GTTS_OK
            if tts_ok:
                st.success("🔊 OK")
            else:
                st.warning("🔊 ✗")

        # Instructions d'installation si nécessaire
        if not vocal_ok:
            st.caption("📦 Pour activer le micro: pip install speechrecognition pyaudio")
            st.caption("📦 Modèle Vosk: téléchargez depuis https://alphacephei.com/vosk/models")

        st.markdown("")

        # ==========================================================================
        # BOUTON MICRO (CODE EXISTANT AVEC GESTION D'ERREURS AMÉLIORÉE)
        # ==========================================================================
        if vocal_ok and st.button("🎙️ Écouter (micro)", use_container_width=True):
            with st.spinner("🎤 Écoute… parlez maintenant"):
                try:
                    texte_entendu = ecouter(timeout=7)
                    
                    if texte_entendu:
                        st.session_state["derniere_commande"] = texte_entendu
                        st.success(f"📝 Entendu : **{texte_entendu}**")
                        
                        if tokenizer and modele:
                            # Traiter la commande vocale
                            result = traiter_commande_vocale(texte_entendu, tokenizer, modele)
                            
                            if result.get("reponse"):
                                # Lire la réponse
                                parler(result["reponse"])
                                
                                # Ajouter à l'historique du chat
                                st.session_state.setdefault("chat_historique", []).append(
                                    {"role": "user", "content": texte_entendu}
                                )
                                st.session_state["chat_historique"].append(
                                    {"role": "assistant", "content": result["reponse"]}
                                )
                                
                                # Pré-remplir le sujet si c'est une formation
                                if result.get("action") == "formation" and result.get("sujet"):
                                    st.session_state["sujet_prefill"] = result["sujet"]
                                
                                st.rerun()
                    else:
                        st.warning("😕 Rien compris. Réessayez.")
                        st.session_state.setdefault("logs_vocaux", []).append("⚠️ Silence détecté")
                
                except Exception as e:
                    st.error(f"❌ Erreur micro: {e}")
                    st.session_state.setdefault("logs_vocaux", []).append(f"❌ Erreur: {e}")

        # ==========================================================================
        # BOUTON TEST VOCAL (NOUVEAU)
        # ==========================================================================
        col_test1, col_test2 = st.columns(2)
        
        with col_test1:
            if st.button("🔊 TEST VOIX", use_container_width=True):
                with st.spinner("Test vocal en cours..."):
                    try:
                        test_message = "Ceci est un test vocal. SkillFlow est opérationnel."
                        parler(test_message)
                        st.success("✅ Test vocal effectué")
                        st.session_state.setdefault("logs_vocaux", []).append("✅ Test vocal OK")
                    except Exception as e:
                        st.error(f"❌ Erreur: {e}")
        
        with col_test2:
            if st.button("🔧 DIAG", use_container_width=True):
                # Afficher les logs vocaux
                if st.session_state.get("logs_vocaux"):
                    for log in st.session_state.logs_vocaux[-5:]:
                        st.caption(log)
                else:
                    st.info("Aucun log vocal disponible")

        st.markdown("---")
        st.caption("**Commandes vocales :**")
        st.caption("🗣 « Formation Python »")
        st.caption("📰 « Actualités »")
        st.caption("🌤 « Météo à Paris »")
        st.caption("💡 « Fait aléatoire »")
        st.caption("🤖 Toute question → IA locale")

        # ==========================================================================
        # PARAMÈTRES DE GÉNÉRATION (CODE EXISTANT)
        # ==========================================================================
        st.markdown("---")
        st.header("⚙️ Paramètres")
        niveau      = st.selectbox("Niveau", ["débutant", "intermédiaire", "avancé"])
        duree       = st.slider("Durée (jours)", 3, 14, 7)
        temperature = st.slider("Température IA", 0.1, 1.5, 0.7, 0.1)

        # ==========================================================================
        # MODÈLE LOCAL (CODE EXISTANT)
        # ==========================================================================
        st.markdown("---")
        st.header("📁 Modèle local")
        st.code(str(DOSSIER_MODELE), language=None)
        
        fichiers = lister_fichiers()
        if fichiers:
            for nom, taille in fichiers[:5]:  # Limiter à 5 fichiers pour éviter l'encombrement
                st.text(f"• {nom[:20]}... ({taille:.1f} Mo)")
            if len(fichiers) > 5:
                st.caption(f"... et {len(fichiers)-5} autres fichiers")
        else:
            st.warning("Dossier modèle vide.")

        # ==========================================================================
        # PDF GÉNÉRÉS (CODE EXISTANT)
        # ==========================================================================
        st.markdown("---")
        st.header("📂 PDF générés")
        pdfs = list(DOSSIER_SORTIE.glob("*.pdf"))
        if pdfs:
            st.success(f"✅ {len(pdfs)} PDF")
            for p in sorted(pdfs)[-3:]:
                st.text(f"• {p.name[:30]}...")
        else:
            st.info("Aucun PDF encore.")

        # ==========================================================================
        # STATISTIQUES (CODE EXISTANT)
        # ==========================================================================
        if "count" in st.session_state:
            st.markdown("---")
            st.metric("Formations générées", st.session_state.get("count", 0))
            
        # ==========================================================================
        # STATUT VOCAL DÉTAILLÉ (NOUVEAU)
        # ==========================================================================
        with st.expander("📋 Statut vocal détaillé", expanded=False):
            st.write(f"**vocal_ok:** {st.session_state.get('vocal_ok', False)}")
            st.write(f"**TTS disponible:** {TTS_DISPONIBLE}")
            st.write(f"**gTTS disponible:** {_GTTS_OK}")
            st.write(f"**Vosk models:**")
            
            # Vérifier les modèles Vosk
            vosk_paths = [
                Path("models/vosk-model-small-fr-0.22"),
                Path("models/vosk-model-fr-0.22"),
                Path("models/vosk-model-small-en-us-0.15"),
                Path("models/vosk-model-en-us-0.22"),
            ]
            
            for path in vosk_paths:
                if path.exists():
                    st.write(f"  ✅ {path.name}")
                else:
                    st.write(f"  ❌ {path.name}")
            
            # Afficher les logs récents
            if st.session_state.get("logs_vocaux"):
                st.write("**Derniers logs:**")
                for log in st.session_state.logs_vocaux[-3:]:
                    st.caption(log)

    return niveau, duree, temperature
# ==============================================================================
# SECTION CHAT IA LOCALE — Version avec micro ACTIF
# ==============================================================================
def afficher_chat_ia(tokenizer, modele) -> None:
    """
    Interface de chat avec IA locale - AVEC RÉPONSES VOCALES
    """
    
    # ==========================================================================
    # 1. INITIALISATION DE TOUTES LES VARIABLES DE SESSION
    # ==========================================================================
    if "chat_historique" not in st.session_state:
        st.session_state.chat_historique = []
        st.session_state.logs_vocaux = []
        st.session_state.vocal_reponse = True
        st.session_state.vocal_initialized = False
    
    if "vocal_ok" not in st.session_state:
        st.session_state.vocal_ok = False
        st.session_state.assistant_vocal = None
    
    # ==========================================================================
    # 2. IMPORT ET INITIALISATION DE L'ASSISTANT VOCAL
    # ==========================================================================
    if not st.session_state.vocal_initialized:
        try:
            from modules.assistant_vocal import AssistantVocal
            VOCAL_MODULE_OK = True
            print("✅ Module assistant_vocal importé")
        except ImportError as e:
            VOCAL_MODULE_OK = False
            print(f"❌ Erreur import assistant_vocal: {e}")
            AssistantVocal = None
        
        # Chercher le modèle Vosk
        if VOCAL_MODULE_OK and AssistantVocal:
            possible_paths = [
                Path("models/vosk-model-small-fr-0.22"),
                Path("models/vosk-model-fr-0.22"),
                Path("models/vosk-model-small-en-us-0.15"),
                Path("models/vosk-model-en-us-0.22"),
            ]
            
            model_path = None
            st.session_state.logs_vocaux.append("🔍 Recherche du modèle Vosk...")
            
            for path in possible_paths:
                if path.exists():
                    model_path = str(path)
                    st.session_state.logs_vocaux.append(f"✅ Modèle trouvé: {path}")
                    break
            
            if model_path:
                try:
                    st.session_state.assistant_vocal = AssistantVocal(model_path)
                    if st.session_state.assistant_vocal.est_disponible():
                        st.session_state.vocal_ok = True
                        st.session_state.logs_vocaux.append("✅ Assistant vocal prêt !")
                    else:
                        st.session_state.logs_vocaux.append("⚠️ Assistant vocal partiellement initialisé")
                except Exception as e:
                    st.session_state.logs_vocaux.append(f"❌ Erreur initialisation: {e}")
            else:
                st.session_state.logs_vocaux.append("❌ Modèle Vosk non trouvé")
        
        st.session_state.vocal_initialized = True
    
    # ==========================================================================
    # 3. CSS POUR L'INTERFACE
    # ==========================================================================
    st.markdown("""
    <style>
        .vocal-status-active {
            background: #d4edda;
            color: #155724;
            padding: 15px;
            border-radius: 10px;
            border-left: 5px solid #28a745;
            margin: 10px 0;
            font-weight: bold;
        }
        .vocal-status-inactive {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 10px;
            border-left: 5px solid #dc3545;
            margin: 10px 0;
        }
        .user-message {
            background: #e3f2fd;
            border-left: 4px solid #2196f3;
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
        }
        .assistant-message {
            background: #f5f5f5;
            border-left: 4px solid #4caf50;
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # ==========================================================================
    # 4. EN-TÊTE AVEC STATUT VOCAL
    # ==========================================================================
    st.markdown("## 🤖 Chat avec l'IA Locale")
    
    # AFFICHAGE DYNAMIQUE DU STATUT
    if st.session_state.vocal_ok:
        st.markdown("""
        <div class="vocal-status-active">
            🎤 MICRO ACTIF - Vous pouvez parler ! Cliquez sur PARLER
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="vocal-status-inactive">
            🔇 MICRO DÉSACTIVÉ - Mode texte uniquement
        </div>
        """, unsafe_allow_html=True)
        
        # Afficher les logs pour debug
        if st.session_state.logs_vocaux:
            with st.expander("🔧 Diagnostic vocal", expanded=True):
                for log in st.session_state.logs_vocaux[-5:]:
                    st.caption(log)
    
    st.markdown("---")
    
    # ==========================================================================
    # 5. HISTORIQUE DE LA CONVERSATION
    # ==========================================================================
    for msg in st.session_state.chat_historique:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class="user-message">
                <b>👤 Vous :</b> {msg['content']}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="assistant-message">
                <b>🤖 Assistant :</b> {msg['content']}
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ==========================================================================
    # 6. ZONE DE SAISIE AVEC BOUTON MICRO
    # ==========================================================================
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        question = st.text_input(
            "Votre question :",
            placeholder="Posez votre question ici...",
            key="chat_input",
            label_visibility="collapsed"
        )
    
    with col2:
        # BOUTON MICRO
        micro_disabled = not st.session_state.vocal_ok
        if st.button(
            "🎤 PARLER", 
            disabled=micro_disabled,
            use_container_width=True,
            type="primary" if st.session_state.vocal_ok else "secondary"
        ):
            if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                with st.spinner("🎤 Écoute en cours... (5 secondes)"):
                    try:
                        texte = st.session_state.assistant_vocal.ecouter(timeout=5)
                        
                        if texte:
                            st.success(f"📝 J'ai entendu : {texte}")
                            question = texte
                            st.session_state.logs_vocaux.append(f"✅ OK: {texte}")
                        else:
                            st.warning("😕 Rien entendu. Réessayez.")
                            st.session_state.logs_vocaux.append("⚠️ Silence détecté")
                    except Exception as e:
                        st.error(f"❌ Erreur micro: {e}")
                        st.session_state.logs_vocaux.append(f"❌ Erreur: {e}")
    
    with col3:
        if st.button("🗑️ EFFACER", use_container_width=True):
            st.session_state.chat_historique = []
            st.rerun()
    
    # ==========================================================================
    # 7. TRAITEMENT DE LA QUESTION
    # ==========================================================================
    if question and question.strip():
        st.session_state.chat_historique.append({"role": "user", "content": question})
        
        with st.spinner("🧠 L'IA réfléchit..."):
            reponse = repondre_ia_locale(tokenizer, modele, question)
            st.session_state.chat_historique.append({"role": "assistant", "content": reponse})
            
            # ✅ SUPPRIMER le [:400] pour lire TOUTE la réponse
            if st.session_state.get("vocal_reponse", True):
                lire_reponse_vocalement(reponse, async_mode=False)  # ← PLUS DE TRONCATURE !
        
        st.rerun()                
                # =================================================================
                # 8. LECTURE VOCALE DE LA RÉPONSE (AJOUT CRUCIAL)
                # =================================================================
        if st.session_state.get("vocal_reponse", True):
                    try:
                        # Méthode 1: Utiliser l'assistant vocal
                        if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                            st.session_state.assistant_vocal.parler(reponse[:300])
                        else:
                            # Méthode 2: pyttsx3 direct
                            try:
                                import pyttsx3
                                engine = pyttsx3.init()
                                engine.setProperty('rate', 155)
                                engine.say(reponse[:300])
                                engine.runAndWait()
                            except:
                                pass
                    except Exception as e:
                        st.session_state.logs_vocaux.append(f"⚠️ Erreur lecture: {e}")
                
                    except Exception as e:
                        st.session_state.chat_historique.append({
                    "role": "assistant",
                    "content": f"❌ Erreur: {str(e)}"
                })
        
        st.rerun()
    
    # ==========================================================================
    # 9. OPTIONS VOCALES
    # ==========================================================================
    with st.expander("⚙️ Options vocales", expanded=False):
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            st.checkbox(
                "🔊 Réponses vocales",
                key="vocal_reponse",
                value=True,
                help="L'assistant lit ses réponses à voix haute"
            )
        
        with col_b:
            if st.button("🔊 Tester la voix", use_container_width=True):
                try:
                    if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                        st.session_state.assistant_vocal.parler("Ceci est un test vocal. SkillFlow est opérationnel.")
                    else:
                        import pyttsx3
                        engine = pyttsx3.init()
                        engine.say("Test vocal")
                        engine.runAndWait()
                    st.success("✅ Test vocal effectué")
                except Exception as e:
                    st.error(f"❌ Erreur: {e}")
        
        with col_c:
            if st.button("🎤 TESTER MICRO", use_container_width=True):
                if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                    with st.spinner("Test... Dites quelque chose"):
                        texte = st.session_state.assistant_vocal.ecouter(timeout=3)
                        if texte:
                            st.success(f"✅ OK: {texte}")
                        else:
                            st.warning("⚠️ Rien entendu")
                else:
                    st.error("❌ Micro non disponible")
        
        # Statut
        if st.session_state.vocal_ok:
            st.success("✅ Micro actif | 🔊 TTS prêt")
        else:
            st.info("ℹ️ Mode texte uniquement")
    
    # ==========================================================================
    # 10. SUGGESTIONS
    # ==========================================================================
    if not st.session_state.chat_historique:
        st.markdown("### 💡 Suggestions")
        suggestions = [
            "Explique les décorateurs Python",
            "Comment créer une classe ?",
            "Différence liste et tuple",
            "Qu'est-ce que le Machine Learning ?",
            "Comment fonctionne une API REST ?",
            "Explique la programmation orientée objet"
        ]
        
        cols = st.columns(2)
        for i, sugg in enumerate(suggestions):
            with cols[i % 2]:
                if st.button(f"💭 {sugg}", use_container_width=True, key=f"sugg_{i}"):
                    # Traiter la suggestion
                    st.session_state.chat_historique.append({"role": "user", "content": sugg})
                    
                    with st.spinner("🧠 Réflexion..."):
                        reponse = repondre_ia_locale(tokenizer, modele, sugg, "")
                        st.session_state.chat_historique.append({"role": "assistant", "content": reponse})
                        
                        # Lecture vocale de la suggestion
                        if st.session_state.get("vocal_reponse", True):
                            try:
                                if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                                    st.session_state.assistant_vocal.parler(reponse[:300])
                                else:
                                    import pyttsx3
                                    engine = pyttsx3.init()
                                    engine.say(reponse[:300])
                                    engine.runAndWait()
                            except:
                                pass
                    
                    st.rerun()

# À AJOUTER dans afficher_chat_ia() - nouveau mode "temps réel"

def afficher_mode_temps_reel(tokenizer, modele):
    """Interface pour le mode temps réel (version sans import externe)"""
    
    st.markdown("## ⚡ Mode Temps Réel")
    st.markdown("Parlez naturellement, l'agent vous répond en temps réel")
    
    # ==========================================================================
    # INITIALISATION DE L'ASSISTANT RÉEL
    # ==========================================================================
    if st.session_state.assistant_reel is None:
        # Vérifier que l'assistant vocal est disponible
        if st.session_state.assistant_vocal is None or not st.session_state.vocal_ok:
            st.warning("⚠️ Assistant vocal non disponible. Vérifiez votre micro.")
            
            with st.expander("🔧 Diagnostic"):
                st.write(f"assistant_vocal: {st.session_state.assistant_vocal}")
                st.write(f"vocal_ok: {st.session_state.vocal_ok}")
                if st.session_state.logs_vocaux:
                    for log in st.session_state.logs_vocaux[-3:]:
                        st.caption(log)
            return
        
        # Créer l'agent vocal (utilisation de la classe locale)
        try:
            st.session_state.assistant_reel = AgentVocal(
                tokenizer=tokenizer,
                modele=modele,
                assistant_vocal=st.session_state.assistant_vocal
            )
            st.success("✅ Assistant temps réel initialisé avec succès!")
            print("✅ Assistant temps réel créé")
        except Exception as e:
            st.error(f"❌ Erreur lors de l'initialisation: {e}")
            print(f"❌ Erreur création AgentVocal: {e}")
            return
    
    agent = st.session_state.assistant_reel
    
    # ==========================================================================
    # INTERFACE DE CONTRÔLE
    # ==========================================================================
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎤 DÉMARRER", type="primary", use_container_width=True):
            if not st.session_state.mode_reel_actif:
                try:
                    agent.start()
                    st.session_state.mode_reel_actif = True
                    st.success("✅ Agent temps réel démarré")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Erreur au démarrage: {e}")
    
    with col2:
        if st.button("⏹ ARRÊTER", use_container_width=True):
            if st.session_state.mode_reel_actif:
                try:
                    agent.stop()
                    st.session_state.mode_reel_actif = False
                    st.info("⏹ Agent arrêté")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Erreur à l'arrêt: {e}")
    
    with col3:
        st.checkbox("🔊 Réponses", key="agent_vocal_reponse", value=True)
    
    # ==========================================================================
    # STATUT EN DIRECT
    # ==========================================================================
    if st.session_state.get("mode_reel_actif", False):
        status_col1, status_col2, status_col3 = st.columns(3)
        
        with status_col1:
            if agent.is_listening:
                st.info("🎤 Écoute en cours...")
            else:
                st.warning("⏸ En pause")
        
        with status_col2:
            if agent.is_processing:
                st.warning("🧠 Traitement...")
            else:
                st.info("⏳ En attente")
        
        with status_col3:
            if agent.is_speaking:
                st.success("🔊 Réponse en cours...")
            else:
                st.info("🤐 Silencieux")
    
    # ==========================================================================
    # CONVERSATION EN DIRECT
    # ==========================================================================
    st.markdown("---")
    st.markdown("### 💬 Conversation en direct")
    
    if agent.conversation:
        for msg in agent.conversation[-6:]:
            if msg["role"] == "user":
                st.markdown(f"👤 **Vous:** {msg['content']}")
            else:
                st.markdown(f"🤖 **Agent:** {msg['content']}")
    else:
        st.info("💬 La conversation apparaîtra ici après avoir démarré l'agent")
    
    # ==========================================================================
    # TEST RAPIDE
    # ==========================================================================
    with st.expander("🧪 Test rapide"):
        if st.button("🔊 Tester la synthèse vocale"):
            test_msg = "Ceci est un test de la synthèse vocale"
            if st.session_state.assistant_vocal:
                st.session_state.assistant_vocal.parler(test_msg)
                st.success("✅ Test vocal effectué")
            else:
                st.error("❌ Assistant vocal non disponible")
def section_aide():
    with st.expander("📖 Aide & Modes disponibles"):
        st.markdown("""
| Mode | Description |
|------|-------------|
| 📖 Cours Complet | Tout le contenu théorique avec code, organisé par chapitres |
| 🏋️ Exercices | Cahier d'exercices avec énoncés, espace réponse et corrigés |
| ❓ Quiz | Questions d'évaluation avec mode révision ou évaluation |
| 🗓️ Plan Détaillé | Planning jour par jour, objectifs, ressources |
| 📚 PDFs par Chapitre | Un PDF complet par chapitre (ZIP téléchargeable) |
| 🤖 Chat IA | Conversation libre avec votre modèle local |

**Installation vocale :**
```bash
pip install speechrecognition pyttsx3 gtts pyaudio requests randfacts
# Windows : pipwin install pyaudio
# Linux   : sudo apt-get install portaudio19-dev && pip install pyaudio
```

**Clés API (optionnelles) :**
```bash
# Météo : openweathermap.org/api (gratuit)
set WEATHER_API_KEY=votre_cle
# News : newsapi.org (gratuit)
set NEWS_API_KEY=votre_cle
```
        """)


def main():
    
    # Vérifier si le service audio tourne
    try:
        from ctypes import wintypes
        winmm = ctypes.WinDLL('winmm')
        result = winmm.waveOutGetNumDevs()
        print(f"🎧 Périphériques audio disponibles: {result}")
        return result > 0
    except:
        return False

def main():
    # ==========================================================================
    # 1. CSS D'ABORD (pas de session_state nécessaire)
    # ==========================================================================
    st.markdown("""
    <style>
    .stButton > button { border-radius: 8px; font-weight: 600; }
    .main-header {
        background: linear-gradient(135deg, #0d1117 0%, #161b22 50%, #1f2937 100%);
        padding: 1.5rem 2rem; border-radius: 12px; margin-bottom: 1.5rem;
        color: white; text-align: center;
        border: 1px solid #30363d;
    }
    .vocal-badge {
        display: inline-block; background: #1f6feb; color: white;
        border-radius: 20px; padding: 2px 12px; font-size: 0.8em;
        margin: 0 4px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="main-header">
        <h1>🎯 SkillFlow Formation IA</h1>
        <p>
          <span class="vocal-badge">🎤 Vocal</span>
          <span class="vocal-badge">🤖 IA Locale</span>
          <span class="vocal-badge">📚 5 Modes</span>
          <span class="vocal-badge">🆓 Gratuit & Offline</span>
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ==========================================================================
    # 2. VÉRIFICATION MODÈLE (pas de session_state)
    # ==========================================================================
    if not DOSSIER_MODELE.exists() or not (DOSSIER_MODELE / "config.json").exists():
        st.error(f"❌ Modèle introuvable dans `{DOSSIER_MODELE}`.")
        section_aide()
        return

    # ==========================================================================
    # 3. CHARGEMENT DU MODÈLE (AVANT toute initialisation session_state)
    # ==========================================================================
    # ICI on vérifie si le modèle est DÉJÀ chargé dans session_state
    if "modele_charge" not in st.session_state:
        # PREMIÈRE EXÉCUTION - on charge le modèle
        with st.spinner("🔄 Chargement du modèle local (3–5 min)…"):
            progress = st.progress(0)
            try:
                progress.progress(30)
                tokenizer, modele = charger_modele()
                progress.progress(100)
                progress.empty()
                
                # Stocker dans session_state
                st.session_state.tokenizer = tokenizer
                st.session_state.modele = modele
                st.session_state.modele_charge = True
                st.session_state.count = 0
                
                st.success("✅ Modèle local chargé !")
                parler("Bonjour ! SkillFlow est prêt. Comment puis-je vous aider ?")
            except Exception as exc:
                progress.empty()
                st.error(f"❌ Erreur : {exc}")
                section_aide()
                return
    else:
        # EXÉCUTIONS SUIVANTES - modèle déjà chargé
        print("🔄 Modèle déjà chargé, réutilisation...")

    # ==========================================================================
    # 4. MAINTENANT on peut initialiser les AUTRES variables de session
    # ==========================================================================
    # Variables vocales
    if "vocal_ok" not in st.session_state:
        st.session_state.vocal_ok = False
        print("✅ session_state.vocal_ok initialisé à False")
    
    if "assistant_vocal" not in st.session_state:
        st.session_state.assistant_vocal = None
        print("✅ session_state.assistant_vocal initialisé")
    
    if "logs_vocaux" not in st.session_state:
        st.session_state.logs_vocaux = []
        print("✅ session_state.logs_vocaux initialisé")
    
    if "vocal_reponse" not in st.session_state:
        st.session_state.vocal_reponse = True
        print("✅ session_state.vocal_reponse initialisé à True")
    
    if "vocal_initialized" not in st.session_state:
        st.session_state.vocal_initialized = False
        print("✅ session_state.vocal_initialized initialisé")
    
    # Variables du chat
    if "chat_historique" not in st.session_state:
        st.session_state.chat_historique = []
        print("✅ session_state.chat_historique initialisé")
    
    # Variables pour le mode temps réel
    if "mode_reel_actif" not in st.session_state:
        st.session_state.mode_reel_actif = False
        print("✅ session_state.mode_reel_actif initialisé")
    
    if "assistant_reel" not in st.session_state:
        st.session_state.assistant_reel = None
        print("✅ session_state.assistant_reel initialisé")
    
    # Pour les suggestions et pré-remplissage
    if "sujet_prefill" not in st.session_state:
        st.session_state.sujet_prefill = ""
        print("✅ session_state.sujet_prefill initialisé")
    
    if "derniere_commande" not in st.session_state:
        st.session_state.derniere_commande = ""
        print("✅ session_state.derniere_commande initialisé")

    # ==========================================================================
    # 5. ACCÈS SÉCURISÉ AUX VARIABLES
    # ==========================================================================
    # Vérification que le modèle est bien chargé
    if not st.session_state.get("modele_charge", False):
        st.error("❌ Le modèle n'a pas pu être chargé.")
        section_aide()
        return
    
    # Récupération des variables
    tokenizer = st.session_state.tokenizer
    modele = st.session_state.modele

    # ==========================================================================
    # 6. SUITE DU CODE (sidebar, onglets, etc.)
    # ==========================================================================
    niveau, duree, temperature = afficher_sidebar(tokenizer, modele)

    # Navigation par onglets
    tab_formation, tab_chat, tab_reel = st.tabs([
        "📚 Générer une Formation",
        "💬 Chat IA",
        "⚡ Temps Réel"
    ])
    # ==========================================================================
    # ONGLET 1 : GÉNÉRATION DE FORMATION
    # ==========================================================================
    with tab_formation:
        col_sujet, col_mode = st.columns([2, 2])
        with col_sujet:
            st.markdown("### 📝 Sujet de la formation")
            sujet_defaut = st.session_state.pop("sujet_prefill", "")
            sujet = st.text_input(
                "Sujet",
                value=sujet_defaut,
                placeholder="Ex : Python, Django, React, Machine Learning, SQL…",
                label_visibility="collapsed",
            )
        with col_mode:
            st.markdown("### 🎛️ Mode de génération")
            mode_label = st.selectbox("Mode", list(MODES.keys()), label_visibility="collapsed")
        mode = MODES[mode_label]

        _, col_btn, _ = st.columns([2, 1, 2])
        with col_btn:
            generer = st.button("🚀 GÉNÉRER", type="primary", use_container_width=True)

        if generer:
            if not sujet.strip():
                st.warning("⚠️ Veuillez saisir un sujet.")
            else:
                sujet_clean = sujet.strip().lower()
                parler(f"Génération d'une formation sur {sujet} en cours.")

                with st.spinner(f"📚 Mode **{mode_label}** — Sujet **{sujet}**…"):
                    bar = st.progress(0)
                    for pct in range(0, 80, 15):
                        bar.progress(pct)
                        time.sleep(0.1)

                    source, cle = _resoudre_sujet(sujet_clean)
                    if source == "sujets":
                        data = SUJETS_DATA[cle]
                    elif source == "domaines":
                        data = construire_data_depuis_domaine(sujet.strip(), niveau, duree, DOMAINES_ETENDUS[cle])
                    else:
                        data = generer_data_generique(sujet.strip(), niveau, duree)
                        contenu_ia = generer_formation_ia(tokenizer, modele, sujet, niveau, temperature)
                        if contenu_ia:
                            data["description"] += f"\n\n{contenu_ia[:500]}"

                    ressources = get_ressources(sujet)
                    bar.progress(100)
                    bar.empty()

                st.session_state.count = st.session_state.get("count", 0) + 1
                st.markdown("---")
                parler("Formation générée avec succès !")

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

    # ==========================================================================
    # ONGLET 2 : CHAT IA LOCALE
    # ==========================================================================
    with tab_chat:
        afficher_chat_ia(tokenizer, modele)

    # ==========================================================================
    # ONGLET 3 : TEMPS RÉEL
    # ==========================================================================
    with tab_reel:
        if st.session_state.vocal_ok:
            if 'afficher_mode_temps_reel' in globals():
                afficher_mode_temps_reel(tokenizer, modele)
            else:
                st.warning("⚠️ La fonction 'afficher_mode_temps_reel' n'est pas encore définie")
                st.info("Ajoutez la fonction pour activer le mode temps réel")
        else:
            st.warning("⚠️ Le mode temps réel nécessite un micro fonctionnel")
            st.info("Installez les dépendances vocales et vérifiez votre micro")
            
            if st.session_state.logs_vocaux:
                with st.expander("🔧 Diagnostic vocal"):
                    for log in st.session_state.logs_vocaux:
                        st.caption(log)

    # ==========================================================================
    # SECTION AIDE
    # ==========================================================================
    section_aide()

    # ==========================================================================
    # FOOTER
    # ==========================================================================
    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:gray;'>"
        "🎯 <b>SkillFlow Formation IA</b> — Vocal + IA Locale + 5 Modes | 100% Gratuit & Offline"
        "</div>",
        unsafe_allow_html=True,
    )
    
if __name__ == "__main__":
    main()#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SKILLFLOW FORMATION IA — VERSION MODULAIRE + ASSISTANT VOCAL + IA LOCALE
5 modes : Exercices | Cours complet | Quiz | Plan détaillé | PDFs par chapitre
+ Assistant vocal gratuit (speech recognition) + IA locale (checkpoint-5)
+ Chat IA local : pose des questions, l'IA te répond avec TON modèle

Installation des dépendances vocales :
    pip install speechrecognition pyttsx3 gtts pyaudio requests randfacts
    # Windows : pip install pipwin && pipwin install pyaudio
    # Linux   : sudo apt-get install portaudio19-dev python3-pyaudio
"""

import queue
import time
import io
import json
import re
import os
import tempfile
import threading
from pathlib import Path
from datetime import datetime
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamlit as st
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
# À mettre temporairement après les imports
import os
from pathlib import Path
class awesome_parser:  # type: ignore
    @staticmethod
    def demande_reponse_courte(q): return False
    @staticmethod
    def construire_reponse(q, rep, sujet=""): return rep
    @staticmethod
    def awesome_disponible(): return False
    @staticmethod
    def get_resources_for(s): return {}
st.sidebar.write("🔍 **Diagnostic Vosk**")
model_path = Path("models/vosk-model-small-fr-0.22")
st.sidebar.write(f"Chemin: {model_path}")
st.sidebar.write(f"Existe: {model_path.exists()}")

if model_path.exists():
    st.sidebar.write("✅ Dossier trouvé !")
    st.sidebar.write(f"Contenu: {[f.name for f in model_path.iterdir()]}")
else:
    st.sidebar.write("❌ Dossier non trouvé")
    st.sidebar.write("Chemins alternatifs:")
    for p in [Path("models/"), Path("../models/")]:
        if p.exists():
            st.sidebar.write(f"Dans {p}: {[f.name for f in p.iterdir() if 'vosk' in f.name.lower()]}")
# ==============================================================================
# IMPORTS VOCAUX — chargement optionnel (l'app fonctionne même sans micro)
# ==============================================================================

VOCAL_DISPONIBLE = False
TTS_DISPONIBLE   = False
_engine          = None   # moteur pyttsx3 (partagé, thread-safe via lock)
_engine_lock     = threading.Lock()
# ==============================================================================
# IMPORT DE L'ASSISTANT VOCAL
# ==============================================================================

# ==============================================================================
# IMPORT DE L'ASSISTANT VOCAL
# ==============================================================================
try:
    from modules.vocal import (        # type: ignore
        AssistantVocal,
        analyser_commande_formation,
        detecter_sujet,
        UNIVERSAL_TOPIC_MAP,
    )
    __all__ = ["AssistantVocal", "analyser_commande_formation", "detecter_sujet"]
except ImportError:
    # Fallback si vocal.py pas encore en place
    from modules.vocal import AssistantVocal
try:
    import pyttsx3
    _engine = pyttsx3.init()
    _engine.setProperty('rate', 155)
    _engine.setProperty('volume', 0.92)
    # Chercher une voix française si disponible
    for v in _engine.getProperty('voices'):
        if 'fr' in v.id.lower() or 'french' in v.name.lower():
            _engine.setProperty('voice', v.id)
            break
    TTS_DISPONIBLE = True
except Exception:
    pass

try:
    from gtts import gTTS
    import pygame
    pygame.mixer.init()
    _GTTS_OK = True
except Exception:
    _GTTS_OK = False

try:
    import requests as _requests
    _REQUESTS_OK = True
except ImportError:
    _REQUESTS_OK = False

try:
    import randfacts
    _RANDFACTS_OK = True
except ImportError:
    _RANDFACTS_OK = False

# Clés API (facultatives — l'app fonctionne sans)
NEWS_API_KEY    = os.environ.get("NEWS_API_KEY", "")
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")
# ==============================================================================
# CLASSE ASSISTANT_TEMPS_REEL (À AJOUTER)
# ==============================================================================

class AssistantTempsReel:
    """
    Version temps réel de votre assistant vocal
    Inspiré du code cloud mais adapté pour 100% local
    """
    
    def __init__(self, tokenizer, modele, assistant_vocal):
        self.tokenizer = tokenizer
        self.modele = modele
        self.assistant_vocal = assistant_vocal
        
        # File d'attente pour le streaming
        self.audio_queue = queue.Queue()
        self.is_listening = False
        self.is_speaking = False
        
        # Historique de conversation
        self.conversation = []
        
        # Threads
        self.listen_thread = None
        self.process_thread = None
        
    def start(self):
        """Démarre l'assistant en mode temps réel"""
        self.is_listening = True
        self.listen_thread = threading.Thread(target=self._boucle_ecoute)
        self.process_thread = threading.Thread(target=self._boucle_traitement)
        self.listen_thread.start()
        self.process_thread.start()
        
    def stop(self):
        """Arrête l'assistant"""
        self.is_listing = False
        if self.listen_thread:
            self.listen_thread.join()
        if self.process_thread:
            self.process_thread.join()
    
    def _boucle_ecoute(self):
        """Écoute en continu et détecte les fins de phrase"""
        buffer = []
        silence_duration = 0
        last_speech_time = time.time()
        
        while self.is_listening:
            # Écouter par petits segments
            texte = self.assistant_vocal.ecouter(timeout=1)
            
            if texte:
                buffer.append(texte)
                last_speech_time = time.time()
                silence_duration = 0
                print(f"🎤 Partiel: {texte}")
            else:
                # Détection de silence
                silence_duration = time.time() - last_speech_time
                
                # Si silence > 1.5 secondes ET qu'on a du texte
                if silence_duration > 1.5 and buffer:
                    phrase_complete = " ".join(buffer)
                    self.audio_queue.put({
                        "type": "user",
                        "text": phrase_complete
                    })
                    buffer = []
    
    def _boucle_traitement(self):
        """Traite les phrases et génère des réponses"""
        while self.is_listening:
            try:
                # Attendre un message
                message = self.audio_queue.get(timeout=1)
                
                if message["type"] == "user":
                    # Ajouter à la conversation
                    self.conversation.append({
                        "role": "user",
                        "content": message["text"]
                    })
                    
                    # Générer réponse (dans un thread pour ne pas bloquer)
                    threading.Thread(
                        target=self._generer_et_repondre,
                        args=(message["text"],)
                    ).start()
                    
            except queue.Empty:
                continue
    
    def _generer_et_repondre(self, question):
        """Génère une réponse et la lit"""
        # Construire contexte
        contexte = ""
        for msg in self.conversation[-6:-1]:
            role = "Patient" if msg["role"] == "user" else "Assistant"
            contexte += f"{role}: {msg['content']}\n"
        
        # Générer réponse
        reponse = repondre_ia_locale(
            self.tokenizer, 
            self.modele, 
            question, 
            contexte
        )
        
        # Ajouter à la conversation
        self.conversation.append({
            "role": "assistant",
            "content": reponse
        })
        
        # Lire la réponse
        self.is_speaking = True
        self.assistant_vocal.parler(reponse, async_mode=False)
        self.is_speaking = False
# ==============================================================================
# DÉTECTEUR DE FIN DE PHRASE INTELLIGENT
# ==============================================================================

class DetecteurPhrase:
    """Détecte quand une phrase est terminée"""
    
    def __init__(self):
        self.patterns_fin = [
            r'[.!?]$',                    # Ponctuation
            r'(merci|au revoir|stop)$',    # Mots clés
            r'(oui|non)$',                 # Réponses courtes
            r'(et|donc|mais)$'              # Conjonctions (pas fin)
        ]
        
        self.silence_threshold = 1.5  # secondes
        self.min_words = 3  # mots minimum pour considérer
        
    def est_phrase_terminee(self, texte, silence_duree):
        """Détermine si la phrase est terminée"""
        if not texte:
            return False
            
        mots = texte.strip().split()
        
        # Trop court ?
        if len(mots) < self.min_words:
            return silence_duree > 2.0  # Attendre plus longtemps
        
        # Vérifier ponctuation
        for pattern in self.patterns_fin[:1]:  # Ponctuation d'abord
            if re.search(pattern, texte):
                return True
        
        # Silence prolongé
        if silence_duree > self.silence_threshold:
            return True
            
        return False
# ==============================================================================
# GESTION DES INTERRUPTIONS
# ==============================================================================

class GestionnaireInterruption:
    """Permet à l'utilisateur d'interrompre l'assistant"""
    
    def __init__(self, assistant):
        self.assistant = assistant
        self.interrupt_requested = False
        
    def ecouter_interruption(self):
        """Écoute en continu pendant que l'assistant parle"""
        while self.assistant.is_speaking:
            # Écouter brièvement
            texte = self.assistant.assistant_vocal.ecouter(timeout=0.5)
            
            if texte:
                # Mots d'interruption
                if any(mot in texte.lower() for mot in ["stop", "arrête", "tais-toi"]):
                    self.interrupt_requested = True
                    self.assistant.is_speaking = False
                    print("🛑 Interruption détectée!")
                    break   

# ==============================================================================
# CLASSE AGENT VOCAL (À AJOUTER SI MANQUANTE)
# ==============================================================================

# ==============================================================================
# CLASSE AGENT VOCAL POUR MODE TEMPS RÉEL (À AJOUTER VERS LIGNE 4300)
# ==============================================================================

# ==============================================================================
# CLASSE AGENT VOCAL POUR MODE TEMPS RÉEL (VERSION CORRIGÉE)
# ==============================================================================

class AgentVocal:
    """
    Agent vocal temps réel - Version avec paramètres optimisés
    """
    
    def __init__(self, tokenizer, modele, assistant_vocal):
        self.tokenizer = tokenizer
        self.modele = modele
        self.assistant_vocal = assistant_vocal
    
    # État de l'agent
        self.is_listening = False
        self.is_speaking = False
        self.is_processing = False
    
    # File d'attente
        import queue
        self.transcript_queue = queue.Queue()
        self.response_queue = queue.Queue()
    
    # Historique de conversation
        self.conversation = []
    
    # Threads
        self.listen_thread = None
        self.process_thread = None
        self.speak_thread = None
    
    # ======================================================================
    # PARAMÈTRES AJUSTÉS (CORRECTION)
    # ======================================================================
        self.silence_threshold = 1.5  # Secondes de silence (un peu plus court)
        self.min_phrase_length = 1     # ← CHANGÉ à 1 mot minimum !
        self.timeout_ecoute = 2        # Durée d'écoute par segment
    
        print(f"✅ AgentVocal initialisé (seuil silence: {self.silence_threshold}s, mots min: {self.min_phrase_length})")
    def start(self):
        """Démarre l'agent"""
        if self.is_listening:
            print("⚠️ Agent déjà en cours d'exécution")
            return
        
        self.is_listening = True
        self.is_processing = True
        
        import threading
        
        self.listen_thread = threading.Thread(target=self._listening_loop)
        self.listen_thread.daemon = True
        self.listen_thread.start()
        
        self.process_thread = threading.Thread(target=self._processing_loop)
        self.process_thread.daemon = True
        self.process_thread.start()
        
        self.speak_thread = threading.Thread(target=self._speak_loop)
        self.speak_thread.daemon = True
        self.speak_thread.start()
        
        print("✅ Agent vocal temps réel démarré")
        return True
    
    def stop(self):
        """Arrête l'agent"""
        self.is_listening = False
        self.is_processing = False
        self.is_speaking = False
        print("⏹ Agent vocal arrêté")
    
    def _listening_loop(self):
        """Boucle d'écoute avec meilleure détection"""
        import time
        buffer = []
        last_speech_time = time.time()
        consecutive_silence = 0
        
        while self.is_listening:
            if self.is_speaking:
                time.sleep(0.2)
                continue
            
            try:
                # Écouter avec timeout plus long
                texte = self.assistant_vocal.ecouter(timeout=self.timeout_ecoute)
                
                if texte and len(texte.strip()) > 0:
                    # Du son détecté !
                    buffer.append(texte)
                    last_speech_time = time.time()
                    consecutive_silence = 0
                    print(f"🎤 Partiel: {texte[:50]}...")
                else:
                    # Silence
                    consecutive_silence += 1
                    silence_duration = time.time() - last_speech_time
                    
                    # Si assez de silence ET qu'on a du texte dans le buffer
                    if buffer and silence_duration > self.silence_threshold:
                        # Vérifier que la phrase a une longueur minimale
                        full_text = " ".join(buffer)
                        word_count = len(full_text.split())
                        
                        if word_count >= self.min_phrase_length:
                            print(f"✅ Phrase complète ({word_count} mots): {full_text[:50]}...")
                            self.transcript_queue.put(full_text)
                        else:
                            print(f"⚠️ Phrase trop courte ({word_count} mots), ignorée")
                        
                        buffer = []
                        consecutive_silence = 0
                        
            except Exception as e:
                print(f"❌ Erreur écoute: {e}")
                time.sleep(0.5)
    
    def _processing_loop(self):
        import time
    
    while self.is_processing:
        try:
            text = self.transcript_queue.get(timeout=1)
            
            if not text:
                continue
                
            # Ajouter à l'historique
            self.conversation.append({"role": "user", "content": text})
            
            # =============================================================
            # UTILISER LA VRAIE IA
            # =============================================================
            try:
                # IMPORTANT: Importer ici pour éviter les problèmes de contexte
                from app import repondre_ia_locale
                
                # Contexte pour l'IA (derniers messages)
                contexte = ""
                for msg in self.conversation[-3:-1]:
                    role = "Utilisateur" if msg["role"] == "user" else "Assistant"
                    contexte += f"{role}: {msg['content']}\n"
                
                response = repondre_ia_locale(
                    self.tokenizer, 
                    self.modele, 
                    text, 
                    contexte
                )
                
                print(f"✅ Réponse IA générée ({len(response)} caractères)")
                
            except Exception as e:
                print(f"⚠️ Erreur IA: {e}")
                response = f"J'ai bien reçu: '{text}'. Comment puis-je vous aider?"
            
            # Ajouter à l'historique
            self.conversation.append({
                "role": "assistant", 
                "content": response
            })
            
            # Mettre en file d'attente pour la réponse
            self.response_queue.put(response)
            
        except queue.Empty:
            # Timeout normal, continuer
            continue
        except Exception as e:
            print(f"❌ Erreur processing: {e}")
            time.sleep(0.5)

    def _speak_loop(self):
        """Boucle de réponse vocale"""
        import time
        
        while self.is_listening:
            try:
                response = self.response_queue.get(timeout=1)
                
                if response:
                    self.is_speaking = True
                    
                    # Utiliser l'assistant vocal pour parler
                    if self.assistant_vocal:
                        self.assistant_vocal.parler(response, async_mode=False)
                    else:
                        print(f"🔊 [TTS indisponible] {response[:100]}...")
                    
                    self.is_speaking = False
                    
            except:
                continue
    
    def get_current_time_sync(self):
        """Outil: heure actuelle"""
        from datetime import datetime
        return datetime.now().strftime("%H:%M")
    
# ==============================================================================
# FONCTIONS VOCALES
# ==============================================================================

def parler(texte: str) -> None:
    """Synthèse vocale : pyttsx3 (offline) → gTTS (online) → fallback affichage."""
    if not texte:
        return
    # Affichage dans l'UI quoi qu'il arrive
    st.session_state.setdefault("vocal_log", []).append(f"🗣️ {texte}")

    # pyttsx3 offline (recommandé)
    if TTS_DISPONIBLE and _engine:
        try:
            with _engine_lock:
                _engine.say(texte)
                _engine.runAndWait()
            return
        except Exception:
            pass

    # gTTS + pygame (nécessite internet)
    if _GTTS_OK:
        try:
            tts = gTTS(text=texte, lang='fr', slow=False)
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp:
                chemin = tmp.name
            tts.save(chemin)
            pygame.mixer.music.load(chemin)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            os.unlink(chemin)
            return
        except Exception:
            pass


def ecouter(timeout: int = 6) -> str | None:
    """Reconnaissance vocale Google (fallback si Vosk non dispo)."""
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        r.energy_threshold = 10000
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=1.0)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=8)
        return r.recognize_google(audio, language='fr-FR').lower().strip()
    except Exception:
        return None
 
def init_assistant_vocal():
    """Initialise l'assistant vocal avec mise à jour correcte de session_state"""
    
    # Vérifier que les variables existent (au cas où)
    if "vocal_ok" not in st.session_state:
        st.session_state.vocal_ok = False
    
    if "assistant_vocal" not in st.session_state:
        st.session_state.assistant_vocal = None
    
    # Ne pas réinitialiser si déjà fait
    if st.session_state.assistant_vocal is not None:
        return
    
    # Chercher le modèle Vosk
    possible_paths = [
        Path("models/vosk-model-small-fr-0.22"),
        Path("models/vosk-model-fr-0.22"),
        Path("models/vosk-model-small-en-us-0.15"),
        Path("models/vosk-model-en-us-0.22"),
    ]
    
    model_path = None
    st.session_state.logs_vocaux.append("🔍 Recherche du modèle Vosk...")
    
    for path in possible_paths:
        if path.exists():
            model_path = str(path)
            st.session_state.logs_vocaux.append(f"✅ Modèle trouvé: {path}")
            break
    
    if model_path:
        try:
            from modules.assistant_vocal import AssistantVocal
            st.session_state.assistant_vocal = AssistantVocal(model_path)
            if st.session_state.assistant_vocal.est_disponible():
                st.session_state.vocal_ok = True
                st.session_state.logs_vocaux.append("✅ Assistant vocal prêt !")
            else:
                st.session_state.logs_vocaux.append("⚠️ Assistant vocal partiellement initialisé")
        except Exception as e:
            st.session_state.logs_vocaux.append(f"❌ Erreur initialisation: {e}")
    else:
        st.session_state.logs_vocaux.append("❌ Modèle Vosk non trouvé")

def get_news_fr() -> list[str]:
    if not _REQUESTS_OK or not NEWS_API_KEY:
        return ["⚠️ Clé NewsAPI non configurée"]
    try:
        url = f"https://newsapi.org/v2/top-headlines?country=fr&pageSize=3&apiKey={NEWS_API_KEY}"
        data = _requests.get(url, timeout=5).json()
        if data.get('status') == 'ok':
            return [f"📰 {a['title']}" for a in data['articles'][:3]]
    except Exception:
        pass
    return ["❌ Impossible de récupérer les actualités"]
 
 
def get_meteo(ville: str = "Paris") -> str:
    if not _REQUESTS_OK or not WEATHER_API_KEY:
        return "⚠️ Clé OpenWeatherMap non configurée"
    try:
        url = (f"http://api.openweathermap.org/data/2.5/weather"
               f"?q={ville}&appid={WEATHER_API_KEY}&lang=fr&units=metric")
        d = _requests.get(url, timeout=5).json()
        if d.get('cod') == 200:
            return f"{round(d['main']['temp'])}°C, {d['weather'][0]['description']} à {ville}"
    except Exception:
        pass
    return f"❌ Météo indisponible pour {ville}"
 
 
def get_fait_aleatoire() -> str:
    if _RANDFACTS_OK:
        try:
            return randfacts.getFact()
        except Exception:
            pass
    import random
    faits = [
        "Python a été créé par Guido van Rossum en 1991.",
        "Le premier ordinateur pesait 27 tonnes.",
        "90% des données mondiales ont été créées au cours des 2 dernières années.",
    ]
    return random.choice(faits)
    """Reconnaissance vocale Google (gratuite, nécessite internet)."""
    if not VOCAL_DISPONIBLE:
        return None
    r = sr.Recognizer()
    r.energy_threshold = 10000
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=1.0)
            audio = r.listen(source, timeout=timeout, phrase_time_limit=8)
        texte = r.recognize_google(audio, language='fr-FR')
        return texte.lower().strip()
    except sr.WaitTimeoutError:
        return None
    except sr.UnknownValueError:
        return None
    except Exception:
        return None


def get_news_fr() -> list[str]:
    """Top 3 actualités françaises via NewsAPI (gratuit avec clé)."""
    if not _REQUESTS_OK or not NEWS_API_KEY:
        return ["⚠️ Clé NewsAPI non configurée (variable NEWS_API_KEY)"]
    try:
        url = f"https://newsapi.org/v2/top-headlines?country=fr&pageSize=3&apiKey={NEWS_API_KEY}"
        data = _requests.get(url, timeout=5).json()
        if data.get('status') == 'ok':
            return [f"📰 {a['title']}" for a in data['articles'][:3]]
    except Exception:
        pass
    return ["❌ Impossible de récupérer les actualités"]


def get_meteo(ville: str = "Paris") -> str:
    """Météo via OpenWeatherMap (gratuit avec clé)."""
    if not _REQUESTS_OK or not WEATHER_API_KEY:
        return "⚠️ Clé OpenWeatherMap non configurée (variable WEATHER_API_KEY)"
    try:
        url = (f"http://api.openweathermap.org/data/2.5/weather"
               f"?q={ville}&appid={WEATHER_API_KEY}&lang=fr&units=metric")
        d = _requests.get(url, timeout=5).json()
        if d.get('cod') == 200:
            t   = round(d['main']['temp'])
            desc = d['weather'][0]['description']
            return f"{t}°C, {desc} à {ville}"
    except Exception:
        pass
    return f"❌ Météo indisponible pour {ville}"


def get_fait_aleatoire() -> str:
    if _RANDFACTS_OK:
        try:
            return randfacts.getFact()
        except Exception:
            pass
    faits = [
        "Python a été créé par Guido van Rossum en 1991.",
        "Le premier ordinateur pesait 27 tonnes.",
        "Il y a plus de lignes de code dans Windows 10 que d'étoiles dans la Voie Lactée.",
        "Le bug informatique vient d'un vrai insecte (papillon de nuit) trouvé en 1947.",
        "90% des données mondiales ont été créées au cours des 2 dernières années.",
    ]
    import random
    return random.choice(faits)


# ==============================================================================
# ASSISTANT IA LOCAL — utilise directement le checkpoint-5
# ==============================================================================
# ==============================================================================
# FONCTION repondre_ia_locale() CORRIGÉE (vers ligne 250)
# ==============================================================================

def repondre_ia_locale(tokenizer, modele, question: str, contexte: str = "") -> str:
    """Génère une réponse COMPLÈTE avec l'IA locale"""
    if tokenizer is None or modele is None:
        return "⚠️ Modèle non chargé."
    
    prompt = f"Tu es SkillFlow, expert pédagogique. Réponds en français de façon détaillée.\n\n{contexte}Question: {question}\n\nRéponse:"
    
    try:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        
        with torch.no_grad():
            outputs = modele.generate(
                **inputs,
                max_new_tokens=700,  # ← AUGMENTER pour des réponses plus longues
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                repetition_penalty=1.15,
                pad_token_id=tokenizer.pad_token_id,
            )
        
        full = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        if "Réponse:" in full:
            reponse = full.split("Réponse:")[-1].strip()
        else:
            reponse = full[len(prompt):].strip()
        
        return reponse if reponse else "Je n'ai pas pu générer de réponse."
    
    except Exception as e:
        return f"❌ Erreur: {str(e)}"
    
def générer_reponse_par_defaut(question: str) -> str:
    """
    Génère une réponse par défaut quand le modèle échoue
    """
    question_lower = question.lower()
    
    # Réponses pré-définies pour les sujets courants
    if "machine learning" in question_lower:
        return """Le **Machine Learning** (apprentissage automatique) est un sous-domaine de l'intelligence artificielle qui permet aux ordinateurs d'apprendre à partir de données sans être explicitement programmés.

**Types principaux :**
- 🔹 **Supervisé** : apprentissage avec des données étiquetées (classification, régression)
- 🔹 **Non supervisé** : découverte de patterns sans étiquettes (clustering)
- 🔹 **Par renforcement** : apprentissage par essais/erreurs avec récompenses

**Applications courantes :**
- Reconnaissance d'images
- Traitement du langage naturel
- Systèmes de recommandation
- Détection de fraudes

**Bibliothèques Python populaires :** scikit-learn, TensorFlow, PyTorch"""
    
    elif "python" in question_lower:
        return "Python est un langage de programmation interprété, multi-paradigme. Il est plébiscité pour sa syntaxe claire et sa riche bibliothèque standard."
    
    elif "django" in question_lower:
        return "Django est un framework web Python de haut niveau qui encourage un développement rapide et une conception propre et pragmatique."
    
    else:
        return f"Je n'ai pas pu générer une réponse détaillée pour votre question sur '{question}'. Pouvez-vous reformuler ou préciser votre demande ?"
        
# ==============================================================================
# FONCTION DE LECTURE VOCALE DES RÉPONSES
# ==============================================================================

# ==============================================================================
# FONCTION DE LECTURE VOCALE (À AJOUTER DANS VOTRE CODE)
# ==============================================================================

# ==============================================================================
# FONCTION lire_reponse_vocalement() CORRIGÉE (vers ligne 950)
# ==============================================================================

# Ajoutez ce code TEMPORAIREMENT dans lire_reponse_vocalement() pour debug
def lire_reponse_vocalement(reponse: str, async_mode: bool = True) -> None:
    """Version CORRIGÉE avec gestion complète des périphériques audio et nettoyage des ressources"""
    import sys
    import os
    
    if not reponse or not reponse.strip():
        return
    
    # Nettoyage du texte
    texte = reponse
    texte = re.sub(r'https?://\S+', '', texte)
    texte = re.sub(r'```[\s\S]*?```', ' exemple de code. ', texte)
    texte = re.sub(r'`[^`]+`', '', texte)
    texte = re.sub(r'[─═•·▶◀→←✅❌⚠️🔗📂🎯🔊🎤📚💡🧠👤🤖#*_]', '', texte)
    texte = re.sub(r'\s+', ' ', texte).strip()
    
    # Limite raisonnable
    if len(texte) > 3000:
        texte = texte[:3000].rsplit('.', 1)[0] + '.'
    
    print(f"\n{'='*60}")
    print(f"🔊 TENTATIVE DE LECTURE VOCALE")
    print(f"📝 Texte: {len(texte)} caractères")
    print(f"{'='*60}")
    
    # =========================================================================
    # MÉTHODE 1: pyttsx3 avec gestion complète Windows
    # =========================================================================
    engine = None  # Initialiser pour le finally
    pythoncom_initialized = False
    
    try:
        import pyttsx3
        import pythoncom
        
        # Initialiser COM (obligatoire sous Windows)
        pythoncom.CoInitialize()
        pythoncom_initialized = True
        
        # Créer le moteur
        engine = pyttsx3.init()
        
        # Configuration de base
        engine.setProperty('rate', 150)      # Vitesse
        engine.setProperty('volume', 1.0)    # Volume max
        
        # Lister et choisir la meilleure voix
        voices = engine.getProperty('voices')
        french_voice_found = False
        
        print("\n🔍 Voix disponibles:")
        for i, voice in enumerate(voices):
            print(f"  {i}: {voice.name}")
            print(f"     ID: {voice.id}")
            print(f"     Langues: {voice.languages}")
            
            # Chercher une voix française
            if ('fr' in voice.id.lower() or 
                'french' in voice.name.lower() or 
                'français' in voice.name.lower()):
                engine.setProperty('voice', voice.id)
                french_voice_found = True
                print(f"  ✅ VOIX FRANÇAISE SÉLECTIONNÉE: {voice.name}")
        
        # Si pas de voix française, prendre la première
        if not french_voice_found and voices:
            engine.setProperty('voice', voices[0].id)
            print(f"  ⚠️ Utilisation de la voix par défaut: {voices[0].name}")
        
        print("\n🔊 Début de la lecture...")
        
        # Lecture SYNCHRONE (bloquante)
        engine.say(texte)
        engine.runAndWait()
        
        print("✅ Lecture terminée avec succès!")
        
    except Exception as e:
        print(f"❌ Erreur pyttsx3: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # =====================================================================
        # NETTOYAGE DES RESSOURCES (AJOUT CRITIQUE)
        # =====================================================================
        print("🧹 Nettoyage des ressources...")
        
        # Nettoyer le moteur pyttsx3
        if engine is not None:
            try:
                engine.stop()
                print("  ✅ Moteur pyttsx3 arrêté")
            except Exception as e:
                print(f"  ⚠️ Erreur arrêt moteur: {e}")
        
        # Nettoyer COM
        if pythoncom_initialized:
            try:
                pythoncom.CoUninitialize()
                print("  ✅ COM désinitialisé")
            except Exception as e:
                print(f"  ⚠️ Erreur désinitialisation COM: {e}")
    
    # =========================================================================
    # MÉTHODE 2: gTTS (fallback) - AVEC SON PROPRE NETTOYAGE
    # =========================================================================
    try:
        print("\n🔄 Tentative avec gTTS...")
        from gtts import gTTS
        import pygame
        import tempfile
        import os
        
        # Initialiser pygame mixer
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Créer le fichier audio
        tts = gTTS(text=texte, lang='fr', slow=False)
        
        chemin = None
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp:
            chemin = tmp.name
        
        print(f"📁 Fichier temporaire: {chemin}")
        tts.save(chemin)
        
        # Jouer l'audio
        pygame.mixer.music.load(chemin)
        pygame.mixer.music.play()
        
        # Attendre la fin
        while pygame.mixer.music.get_busy():
            pygame.time.wait(100)
        
        print("✅ Lecture gTTS terminée")
        
        # =====================================================================
        # NETTOYAGE DES RESSOURCES gTTS
        # =====================================================================
        try:
            pygame.mixer.music.unload()
            if chemin and os.path.exists(chemin):
                os.unlink(chemin)
                print(f"  ✅ Fichier temporaire supprimé: {chemin}")
        except Exception as e:
            print(f"  ⚠️ Erreur nettoyage gTTS: {e}")
        
        return
        
    except Exception as e:
        print(f"❌ Erreur gTTS: {e}")
    
    # =========================================================================
    # MÉTHODE 3: Message dans la console (dernier recours)
    # =========================================================================
    print(f"\n🗣️ [AUDIO INDISPONIBLE] Texte à lire:")
    print(f"{texte[:200]}...")

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, PageBreak, HRFlowable)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from pptx import Presentation
from pptx.util import Inches, Pt

# ==============================================================================
# CONFIGURATION GLOBALE
# ==============================================================================

st.set_page_config(
    page_title="SkillFlow Formation IA",
    page_icon="🎯",
    layout="wide",
)

DOSSIER_MODELE    = Path("models/checkpoint-5")
DOSSIER_PROCESSED = Path("data/01_processed")
DOSSIER_RAW       = Path("data/00_raw")
DOSSIER_SORTIE    = Path("data/00_raw/formations_entreprise")
DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)

# Modes disponibles
MODES = {
    "📖 Cours Complet":         "cours",
    "🏋️ Exercices":             "exercices",
    "❓ Quiz":                   "quiz",
    "🗓️ Plan Détaillé":         "plan",
    "📚 PDFs par Chapitre":     "chapitres_pdf",
}

RESSOURCES_GENERIQUES = {
    "docs":          "https://www.google.com/search?q={sujet}+documentation",
    "tutoriel":      "https://www.google.com/search?q={sujet}+tutorial",
    "exercices":     "https://www.google.com/search?q={sujet}+exercises",
    "video":         "https://www.youtube.com/results?search_query={sujet}+tutorial",
    "livre":         "https://www.google.com/search?q={sujet}+book",
    "certification": "https://www.google.com/search?q={sujet}+certification",
}

# ==============================================================================
# BASE DE DONNÉES DE FORMATIONS
# ==============================================================================

SUJETS_DATA = {
    "django": {
        "titre": "DJANGO — Framework Web Python",
        "description": "Framework web Python haute productivité, basé sur le pattern MVT. Utilisé par Instagram, Pinterest, Mozilla, NASA.",
        "chapitres": [
            {
                "titre": "Installation, Projet et Architecture MVT",
                "sections": [
                    ("Qu'est-ce que Django ?",
                     "Django est un framework web Python open-source créé en 2005, basé sur le pattern "
                     "MVT (Model-View-Template). Il fournit tout le nécessaire : ORM, admin automatique, "
                     "authentification, formulaires, migrations, protection CSRF. Utilisé par Instagram, "
                     "Pinterest, Mozilla, Disqus et la NASA.",
                     "python -m venv venv\nsource venv/bin/activate\npip install django pillow\n"
                     "django-admin startproject monsite .\npython manage.py startapp blog\n"
                     "python manage.py runserver\n# → http://127.0.0.1:8000/"),
                    ("Structure d'un projet Django",
                     "Un projet Django contient un fichier manage.py et un dossier de configuration. "
                     "Chaque fonctionnalité est isolée dans une application (app). "
                     "INSTALLED_APPS dans settings.py liste toutes les apps actives.",
                     "# monsite/settings.py\nINSTALLED_APPS = [\n"
                     "    'django.contrib.admin',\n    'django.contrib.auth',\n"
                     "    'django.contrib.contenttypes',\n    'django.contrib.sessions',\n"
                     "    'django.contrib.messages',\n    'django.contrib.staticfiles',\n"
                     "    'blog',  # votre application\n]\n\n"
                     "DATABASES = {\n    'default': {\n        'ENGINE': 'django.db.backends.sqlite3',\n"
                     "        'NAME': BASE_DIR / 'db.sqlite3',\n    }\n}\n\n"
                     "LANGUAGE_CODE = 'fr-fr'\nTIME_ZONE = 'Europe/Paris'\n"
                     "STATIC_URL = '/static/'\nMEDIA_URL = '/media/'\nMEDIA_ROOT = BASE_DIR / 'media'"),
                ],
                "exercices": [
                    {
                        "titre": "Créer un projet Django avec une app 'catalogue'",
                        "difficulte": "Débutant",
                        "duree": "30 min",
                        "enonce": (
                            "1. Créer un environnement virtuel et installer Django\n"
                            "2. Créer le projet : django-admin startproject boutique .\n"
                            "3. Créer l'app : python manage.py startapp catalogue\n"
                            "4. Enregistrer l'app dans INSTALLED_APPS\n"
                            "5. Lancer le serveur et vérifier http://127.0.0.1:8000/"
                        ),
                        "solution": (
                            "python -m venv venv && source venv/bin/activate\n"
                            "pip install django\n"
                            "django-admin startproject boutique .\n"
                            "python manage.py startapp catalogue\n"
                            "# Dans boutique/settings.py → INSTALLED_APPS ajouter 'catalogue'\n"
                            "python manage.py migrate\n"
                            "python manage.py createsuperuser\n"
                            "python manage.py runserver"
                        ),
                    },
                    {
                        "titre": "Configuration settings.py pour la production",
                        "difficulte": "Intermédiaire",
                        "duree": "45 min",
                        "enonce": (
                            "1. Séparer settings en base.py, dev.py, prod.py\n"
                            "2. Utiliser les variables d'environnement pour SECRET_KEY\n"
                            "3. Configurer ALLOWED_HOSTS, DEBUG=False en prod\n"
                            "4. Configurer la gestion des fichiers statiques"
                        ),
                        "solution": (
                            "# settings/base.py\nimport os\nfrom pathlib import Path\n\n"
                            "BASE_DIR = Path(__file__).resolve().parent.parent.parent\n"
                            "SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'changeme')\n\n"
                            "# settings/dev.py\nfrom .base import *\nDEBUG = True\n"
                            "ALLOWED_HOSTS = ['localhost', '127.0.0.1']\n\n"
                            "# settings/prod.py\nfrom .base import *\nDEBUG = False\n"
                            "ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')\n"
                            "STATIC_ROOT = BASE_DIR / 'staticfiles'"
                        ),
                    },
                ],
                "erreurs": [
                    "Oublier d'enregistrer l'app dans INSTALLED_APPS → les modèles ne sont pas détectés",
                    "Lancer migrate sans makemigrations → la BDD ne correspond pas aux modèles",
                    "Ne pas activer l'environnement virtuel → mauvaise version de Django installée",
                    "Mettre DEBUG=True en production → fuite d'informations sensibles",
                ],
                "objectifs": [
                    "Installer et configurer un projet Django complet",
                    "Comprendre l'architecture MVT",
                    "Créer et enregistrer des applications Django",
                ],
                "concepts_cles": ["manage.py", "settings.py", "INSTALLED_APPS", "MVT", "migrations", "admin"],
            },
            {
                "titre": "Modèles et ORM",
                "sections": [
                    ("Définir des modèles complets",
                     "Chaque classe héritant de models.Model devient une table SQL. "
                     "Les attributs sont des instances de champs (CharField, IntegerField, ForeignKey...). "
                     "La classe Meta configure le tri, le nom de la table, les contraintes.",
                     "from django.db import models\nfrom django.contrib.auth.models import User\n"
                     "from django.utils import timezone\n\nclass Categorie(models.Model):\n"
                     "    nom  = models.CharField(max_length=100, unique=True)\n"
                     "    slug = models.SlugField(max_length=100, unique=True)\n"
                     "    class Meta:\n        ordering = ['nom']\n    def __str__(self):\n        return self.nom\n\n"
                     "class Article(models.Model):\n"
                     "    STATUTS = [('brouillon','Brouillon'),('publie','Publié'),('archive','Archivé')]\n"
                     "    titre    = models.CharField(max_length=200)\n"
                     "    slug     = models.SlugField(unique_for_date='date_publication')\n"
                     "    auteur   = models.ForeignKey(User, on_delete=models.CASCADE, related_name='articles')\n"
                     "    categorie= models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)\n"
                     "    contenu  = models.TextField()\n"
                     "    image    = models.ImageField(upload_to='articles/%Y/%m/', blank=True, null=True)\n"
                     "    date_pub = models.DateTimeField(default=timezone.now)\n"
                     "    statut   = models.CharField(max_length=20, choices=STATUTS, default='brouillon')\n"
                     "    vues     = models.PositiveIntegerField(default=0)\n"
                     "    class Meta:\n        ordering = ['-date_pub']\n"
                     "    def __str__(self):\n        return self.titre"),
                    ("QuerySet et ORM avancé",
                     "Le QuerySet est paresseux (lazy). "
                     "select_related et prefetch_related évitent le problème N+1.",
                     "# CRUD complet\nArticle.objects.create(titre='Test', auteur=user, statut='publie')\n"
                     "Article.objects.all()\nArticle.objects.filter(statut='publie')\n"
                     "Article.objects.get(slug='mon-article')\n"
                     "Article.objects.filter(titre__icontains='django')\n"
                     "Article.objects.filter(vues__gt=100)\n"
                     "Article.objects.select_related('auteur', 'categorie')\n"
                     "Article.objects.prefetch_related('tags')\n"
                     "Article.objects.filter(statut='brouillon').update(statut='archive')"),
                ],
                "exercices": [
                    {
                        "titre": "Créer les modèles Produit, Commande, LigneCommande",
                        "difficulte": "Intermédiaire",
                        "duree": "60 min",
                        "enonce": (
                            "Créer trois modèles liés :\n"
                            "- Produit : nom, prix (DecimalField), stock, categorie\n"
                            "- Commande : client (FK vers User), date (auto), statut\n"
                            "- LigneCommande : commande (FK), produit (FK), quantite\n"
                            "Ajouter une méthode total() sur Commande et sous_total() sur LigneCommande"
                        ),
                        "solution": (
                            "class Produit(models.Model):\n"
                            "    nom   = models.CharField(max_length=200)\n"
                            "    prix  = models.DecimalField(max_digits=10, decimal_places=2)\n"
                            "    stock = models.PositiveIntegerField(default=0)\n"
                            "    def __str__(self): return f'{self.nom} ({self.prix}€)'\n\n"
                            "class Commande(models.Model):\n"
                            "    client = models.ForeignKey(User, on_delete=models.CASCADE)\n"
                            "    date   = models.DateTimeField(auto_now_add=True)\n"
                            "    def total(self): return sum(l.sous_total() for l in self.lignes.all())\n\n"
                            "class LigneCommande(models.Model):\n"
                            "    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='lignes')\n"
                            "    produit  = models.ForeignKey(Produit, on_delete=models.PROTECT)\n"
                            "    quantite = models.PositiveIntegerField()\n"
                            "    def sous_total(self): return self.produit.prix * self.quantite"
                        ),
                    },
                    {
                        "titre": "Requêtes ORM avancées avec select_related",
                        "difficulte": "Avancé",
                        "duree": "45 min",
                        "enonce": (
                            "1. Récupérer toutes les commandes avec infos client et lignes en 1 requête\n"
                            "2. Trouver les 5 produits les plus commandés\n"
                            "3. Calculer le CA total par mois avec annotation\n"
                            "4. Trouver les clients sans commande (EXISTS / annotation)"
                        ),
                        "solution": (
                            "from django.db.models import Sum, Count, F\n\n"
                            "# 1. Commandes optimisées\nCommande.objects.select_related('client').prefetch_related(\n"
                            "    'lignes__produit').all()\n\n"
                            "# 2. Top 5 produits\nProduit.objects.annotate(\n"
                            "    total_vendu=Sum('lignecommande__quantite')\n"
                            ").order_by('-total_vendu')[:5]\n\n"
                            "# 3. CA par mois\nfrom django.db.models.functions import TruncMonth\n"
                            "Commande.objects.annotate(mois=TruncMonth('date')).values('mois').annotate(\n"
                            "    ca=Sum(F('lignes__quantite') * F('lignes__produit__prix'))\n"
                            ").order_by('mois')\n\n"
                            "# 4. Clients sans commande\nfrom django.contrib.auth.models import User\n"
                            "User.objects.filter(commande__isnull=True)"
                        ),
                    },
                ],
                "erreurs": [
                    "Utiliser .get() quand plusieurs objets peuvent correspondre → MultipleObjectsReturned",
                    "Oublier select_related sur des boucles → des centaines de requêtes SQL (N+1)",
                    "Modifier un objet sans appeler .save() → les changements ne sont pas persistés",
                    "Ne pas utiliser update_fields=['champ'] sur .save() → recalcule tout inutilement",
                ],
                "objectifs": [
                    "Définir des modèles Django avec tous types de champs",
                    "Maîtriser le QuerySet API pour des requêtes complexes",
                    "Optimiser les requêtes avec select_related et prefetch_related",
                ],
                "concepts_cles": ["Model", "CharField", "ForeignKey", "QuerySet", "select_related", "migrations"],
            },
            {
                "titre": "Vues, URLs et Templates",
                "sections": [
                    ("Vues FBV et CBV",
                     "Les FBV (Function-Based Views) sont des fonctions simples. "
                     "Les CBV (Class-Based Views) réduisent la répétition pour le CRUD standard.",
                     "# FBV\nfrom django.shortcuts import render, get_object_or_404\n"
                     "from django.contrib.auth.decorators import login_required\n\n"
                     "def liste_articles(request):\n"
                     "    articles = Article.objects.filter(statut='publie').select_related('auteur')\n"
                     "    return render(request, 'blog/liste.html', {'articles': articles})\n\n"
                     "@login_required\ndef creer_article(request):\n"
                     "    if request.method == 'POST':\n        form = ArticleForm(request.POST)\n"
                     "        if form.is_valid():\n            art = form.save(commit=False)\n"
                     "            art.auteur = request.user\n            art.save()\n"
                     "            return redirect(art.get_absolute_url())\n"
                     "    else:\n        form = ArticleForm()\n"
                     "    return render(request, 'blog/form.html', {'form': form})\n\n"
                     "# CBV\nfrom django.views.generic import ListView, DetailView\n\n"
                     "class ArticleListView(ListView):\n    model = Article\n"
                     "    template_name = 'blog/liste.html'\n    context_object_name = 'articles'\n"
                     "    paginate_by = 10\n"
                     "    def get_queryset(self):\n        return Article.objects.filter(statut='publie')"),
                    ("URLs et Templates",
                     "Le fichier urls.py mappe les chemins vers les vues. "
                     "Les templates utilisent {{ variable }} et {% balise %}.",
                     "# blog/urls.py\nfrom django.urls import path\nfrom . import views\n"
                     "app_name = 'blog'\nurlpatterns = [\n"
                     "    path('', views.ArticleListView.as_view(), name='liste'),\n"
                     "    path('<slug:slug>/', views.detail_article, name='detail'),\n"
                     "    path('nouveau/', views.creer_article, name='creer'),\n]\n\n"
                     "# Template base.html\n{% load static %}\n<!DOCTYPE html>\n<html lang='fr'>\n"
                     "<head><title>{% block title %}Mon Site{% endblock %}</title></head>\n"
                     "<body>\n  {% block content %}{% endblock %}\n</body></html>\n\n"
                     "# Template liste.html\n{% extends 'base.html' %}\n{% block content %}\n"
                     "{% for article in articles %}\n  <h2><a href='{{ article.get_absolute_url }}'>{{ article.titre }}</a></h2>\n"
                     "  <p>{{ article.resume|truncatewords:30 }}</p>\n{% empty %}\n  <p>Aucun article.</p>\n{% endfor %}\n{% endblock %}"),
                ],
                "exercices": [
                    {
                        "titre": "Vue liste + détail avec pagination",
                        "difficulte": "Intermédiaire",
                        "duree": "60 min",
                        "enonce": (
                            "1. Créer une ListView paginée (10 éléments/page) pour les articles publiés\n"
                            "2. Créer une DetailView avec compteur de vues\n"
                            "3. Configurer les URLs avec namespace 'blog'\n"
                            "4. Créer les templates avec héritage de base.html"
                        ),
                        "solution": (
                            "# views.py\nclass ArticleListView(ListView):\n"
                            "    queryset = Article.objects.filter(statut='publie')\n"
                            "    template_name = 'blog/liste.html'\n    paginate_by = 10\n\n"
                            "def detail_article(request, slug):\n"
                            "    article = get_object_or_404(Article, slug=slug, statut='publie')\n"
                            "    article.incrementer_vues()\n"
                            "    return render(request, 'blog/detail.html', {'article': article})\n\n"
                            "# urls.py\napp_name = 'blog'\nurlpatterns = [\n"
                            "    path('', ArticleListView.as_view(), name='liste'),\n"
                            "    path('<slug:slug>/', views.detail_article, name='detail'),\n]\n\n"
                            "# liste.html — pagination\n{% if is_paginated %}\n"
                            "  {% if page_obj.has_previous %}<a href='?page={{ page_obj.previous_page_number }}'>←</a>{% endif %}\n"
                            "  Page {{ page_obj.number }} / {{ page_obj.paginator.num_pages }}\n"
                            "  {% if page_obj.has_next %}<a href='?page={{ page_obj.next_page_number }}'>→</a>{% endif %}\n{% endif %}"
                        ),
                    },
                    {
                        "titre": "Formulaire de création d'article avec validation",
                        "difficulte": "Avancé",
                        "duree": "90 min",
                        "enonce": (
                            "1. Créer ArticleForm héritant de ModelForm\n"
                            "2. Ajouter validation personnalisée (titre unique, contenu > 100 chars)\n"
                            "3. Vue creer_article avec @login_required\n"
                            "4. Gérer l'upload d'image et la génération de slug automatique"
                        ),
                        "solution": (
                            "# forms.py\nfrom django import forms\nfrom django.utils.text import slugify\n\n"
                            "class ArticleForm(forms.ModelForm):\n    class Meta:\n"
                            "        model = Article\n        fields = ['titre', 'contenu', 'categorie', 'image', 'statut']\n\n"
                            "    def clean_titre(self):\n        titre = self.cleaned_data['titre']\n"
                            "        if Article.objects.filter(titre=titre).exists():\n"
                            "            raise forms.ValidationError('Ce titre existe déjà.')\n"
                            "        return titre\n\n"
                            "    def clean_contenu(self):\n        contenu = self.cleaned_data['contenu']\n"
                            "        if len(contenu) < 100:\n"
                            "            raise forms.ValidationError('Le contenu doit faire au moins 100 caractères.')\n"
                            "        return contenu\n\n"
                            "    def save(self, commit=True):\n        instance = super().save(commit=False)\n"
                            "        if not instance.slug:\n"
                            "            instance.slug = slugify(instance.titre)\n"
                            "        if commit: instance.save()\n        return instance"
                        ),
                    },
                ],
                "erreurs": [
                    "Oublier le namespace dans include() → noms d'URL en conflit",
                    "Utiliser {{ variable }} au lieu de {% balise %} → erreur de syntaxe template",
                    "Ne pas appeler as_view() sur une CBV → TypeError",
                    "Oublier enctype='multipart/form-data' sur un formulaire avec upload → fichiers non reçus",
                ],
                "objectifs": [
                    "Créer des vues FBV et CBV pour le CRUD",
                    "Configurer les URLs avec namespaces",
                    "Construire des templates avec héritage",
                ],
                "concepts_cles": ["FBV", "CBV", "ListView", "DetailView", "urls.py", "templates", "forms"],
            },
            {
                "titre": "Authentification, Admin et Déploiement",
                "sections": [
                    ("Système d'authentification Django",
                     "Django fournit un système d'auth complet : login, logout, register, "
                     "gestion des permissions, groupes. Tout est configurable.",
                     "# urls.py principal\nfrom django.contrib.auth import views as auth_views\n\n"
                     "urlpatterns += [\n    path('login/', auth_views.LoginView.as_view(\n"
                     "        template_name='auth/login.html'), name='login'),\n"
                     "    path('logout/', auth_views.LogoutView.as_view(), name='logout'),\n"
                     "    path('password-change/', auth_views.PasswordChangeView.as_view(), name='pwd_change'),\n]\n\n"
                     "# Vue register personnalisée\nfrom django.contrib.auth.forms import UserCreationForm\n\n"
                     "def register(request):\n    if request.method == 'POST':\n"
                     "        form = UserCreationForm(request.POST)\n"
                     "        if form.is_valid():\n            user = form.save()\n"
                     "            login(request, user)\n            return redirect('home')\n"
                     "    else:\n        form = UserCreationForm()\n"
                     "    return render(request, 'auth/register.html', {'form': form})"),
                    ("Admin Django avancé",
                     "L'admin Django est personnalisable : list_display, search_fields, "
                     "list_filter, actions personnalisées.",
                     "from django.contrib import admin\n\n"
                     "@admin.register(Article)\nclass ArticleAdmin(admin.ModelAdmin):\n"
                     "    list_display  = ['titre', 'auteur', 'statut', 'date_pub', 'vues']\n"
                     "    list_filter   = ['statut', 'categorie', 'date_pub']\n"
                     "    search_fields = ['titre', 'contenu', 'auteur__username']\n"
                     "    prepopulated_fields = {'slug': ('titre',)}\n"
                     "    date_hierarchy = 'date_pub'\n"
                     "    ordering = ['-date_pub']\n\n"
                     "    actions = ['publier_articles']\n\n"
                     "    def publier_articles(self, request, queryset):\n"
                     "        queryset.update(statut='publie')\n"
                     "    publier_articles.short_description = 'Publier les articles sélectionnés'"),
                ],
                "exercices": [
                    {
                        "titre": "Système de permissions par rôle",
                        "difficulte": "Avancé",
                        "duree": "90 min",
                        "enonce": (
                            "1. Créer deux groupes : 'Rédacteurs' et 'Modérateurs'\n"
                            "2. Rédacteurs : peuvent créer/modifier leurs propres articles\n"
                            "3. Modérateurs : peuvent publier/archiver tous les articles\n"
                            "4. Décorateur @permission_required sur les vues sensibles\n"
                            "5. Vérification de permission dans les templates"
                        ),
                        "solution": (
                            "# Création des groupes (dans une migration ou script)\n"
                            "from django.contrib.auth.models import Group, Permission\n\n"
                            "redacteurs = Group.objects.create(name='Rédacteurs')\n"
                            "moderateurs = Group.objects.create(name='Modérateurs')\n\n"
                            "# Permissions\nadd_article = Permission.objects.get(codename='add_article')\n"
                            "change_article = Permission.objects.get(codename='change_article')\n"
                            "redacteurs.permissions.add(add_article, change_article)\n\n"
                            "# Vue protégée\nfrom django.contrib.auth.decorators import permission_required\n\n"
                            "@permission_required('blog.add_article', raise_exception=True)\n"
                            "def creer_article(request): ...\n\n"
                            "# Template\n{% if perms.blog.add_article %}\n"
                            "  <a href='{% url \"blog:creer\" %}'>Nouvel article</a>\n{% endif %}"
                        ),
                    },
                    {
                        "titre": "Déploiement sur un serveur Linux avec Gunicorn + Nginx",
                        "difficulte": "Expert",
                        "duree": "120 min",
                        "enonce": (
                            "1. Configurer settings/prod.py (DEBUG=False, ALLOWED_HOSTS, BDD PostgreSQL)\n"
                            "2. Collecter les fichiers statiques : python manage.py collectstatic\n"
                            "3. Configurer Gunicorn comme serveur WSGI\n"
                            "4. Configurer Nginx comme reverse proxy\n"
                            "5. Sécuriser avec HTTPS (Let's Encrypt)"
                        ),
                        "solution": (
                            "# Installation\npip install gunicorn psycopg2-binary\n\n"
                            "# Lancer Gunicorn\ngunicorn monsite.wsgi:application --bind 0.0.0.0:8000 --workers 3\n\n"
                            "# /etc/nginx/sites-available/monsite\nserver {\n"
                            "    listen 80;\n    server_name example.com;\n\n"
                            "    location /static/ {\n        alias /var/www/monsite/staticfiles/;\n    }\n"
                            "    location /media/ {\n        alias /var/www/monsite/media/;\n    }\n"
                            "    location / {\n        proxy_pass http://127.0.0.1:8000;\n"
                            "        proxy_set_header Host $host;\n"
                            "        proxy_set_header X-Real-IP $remote_addr;\n    }\n}\n\n"
                            "# Systemd service pour Gunicorn\n[Unit]\nDescription=Gunicorn monsite\n\n"
                            "[Service]\nUser=www-data\nWorkingDirectory=/var/www/monsite\n"
                            "ExecStart=/var/www/monsite/venv/bin/gunicorn monsite.wsgi:application\n\n"
                            "[Install]\nWantedBy=multi-user.target"
                        ),
                    },
                ],
                "erreurs": [
                    "Laisser DEBUG=True en production → affiche le traceback complet aux visiteurs",
                    "Ne pas collecter les statiques → fichiers CSS/JS introuvables en prod",
                    "Stocker SECRET_KEY en dur dans le code → faille de sécurité critique",
                    "Ne pas configurer CSRF_TRUSTED_ORIGINS en prod → formulaires bloqués",
                ],
                "objectifs": [
                    "Implémenter l'authentification complète (login, logout, register)",
                    "Personnaliser l'interface d'administration Django",
                    "Déployer un projet Django en production",
                ],
                "concepts_cles": ["auth", "login_required", "admin", "permissions", "Gunicorn", "Nginx", "collectstatic"],
            },
        ],
        "quiz": [
            ("Que signifie MVT ?", "Model (données), View (logique métier), Template (présentation HTML). Equivalent du MVC."),
            ("Différence null=True et blank=True ?", "null=True : NULL autorisé en BDD. blank=True : champ vide autorisé dans les formulaires Django."),
            ("Comment récupérer un objet ou renvoyer 404 ?", "get_object_or_404(Model, pk=pk) — lève Http404 si absent."),
            ("À quoi sert select_related() ?", "Optimise les requêtes ForeignKey/OneToOne avec un JOIN SQL. Évite le problème N+1 dans les boucles."),
            ("Différence FBV vs CBV ?", "FBV = fonctions simples et flexibles. CBV = classes réutilisables, idéales pour le CRUD standard."),
            ("Comment protéger une vue aux connectés ?", "@login_required pour FBV, LoginRequiredMixin pour CBV."),
            ("Que fait form.save(commit=False) ?", "Crée l'objet en mémoire sans sauvegarder en BDD. Permet d'ajouter des champs avant le .save() final."),
            ("Comment afficher une URL dans un template ?", "{% url 'blog:detail' slug=article.slug %} — utilise les noms définis dans urls.py."),
            ("Quelle commande crée et applique les migrations ?", "python manage.py makemigrations puis python manage.py migrate."),
            ("Comment lancer les tests Django ?", "python manage.py test ou python manage.py test blog pour une app spécifique."),
            ("Qu'est-ce que le middleware CSRF ?", "Protection contre les attaques Cross-Site Request Forgery. Exige {% csrf_token %} dans les formulaires POST."),
            ("Différence MEDIA et STATIC ?", "STATIC : fichiers CSS/JS/images du code source. MEDIA : fichiers uploadés par les utilisateurs."),
        ],
        "plan_jours": [
            ("Jour 1", "Installation, projet, apps, settings, Hello World", ["python manage.py startproject", "python manage.py runserver", "INSTALLED_APPS"]),
            ("Jour 2", "Modèles, migrations, QuerySet, shell Django", ["makemigrations", "migrate", "shell", "CRUD QuerySet"]),
            ("Jour 3", "Vues FBV/CBV, URLs avec namespaces, routing", ["views.py", "urls.py", "path()", "include()"]),
            ("Jour 4", "Templates : héritage, filtres, tags, contexte", ["{% extends %}", "{% block %}", "{{ var|filter }}", "{% for %}"]),
            ("Jour 5", "Formulaires, validation, login/logout/register", ["ModelForm", "is_valid()", "clean()", "login_required"]),
            ("Jour 6", "Admin avancé, fichiers statiques/media, settings prod", ["admin.register", "collectstatic", "DEBUG=False"]),
            ("Jour 7", "Projet blog complet : modèles + vues + templates + auth + déploiement", ["Gunicorn", "Nginx", "PostgreSQL"]),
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
                     "Python est dynamiquement typé. Les types de base sont int, float, str, bool, list, dict, tuple, set.",
                     "# Variables et types\nnom    = 'Alice'\nage    = 30\nprix   = 19.99\nactif  = True\n\n"
                     "# f-strings (Python 3.6+)\nprint(f'Bonjour {nom}, tu as {age} ans')\n\n"
                     "# Fonctions\ndef calculer_tva(prix, taux=0.20):\n    \"\"\"Calcule le prix TTC.\"\"\"\n"
                     "    return prix * (1 + taux)\n\n"
                     "# Lambda\ndoubler = lambda x: x * 2\n\n"
                     "# Déstructuration\na, b, *reste = [1, 2, 3, 4, 5]  # a=1, b=2, reste=[3,4,5]\n\n"
                     "# Opérateur walrus (Python 3.8+)\nif (n := len(a)) > 10:\n    print(f'Trop long : {n}')"),
                ],
                "exercices": [
                    {
                        "titre": "Calculateur de notes avec statistiques",
                        "difficulte": "Débutant",
                        "duree": "30 min",
                        "enonce": "Créer une fonction qui prend une liste de notes et retourne : moyenne, min, max, médiane, nombre de notes au-dessus de la moyenne",
                        "solution": (
                            "def analyser_notes(notes):\n    if not notes:\n        return None\n"
                            "    notes_triees = sorted(notes)\n    n = len(notes)\n"
                            "    moyenne = sum(notes) / n\n"
                            "    mediane = notes_triees[n//2] if n % 2 else (notes_triees[n//2-1] + notes_triees[n//2]) / 2\n"
                            "    return {\n        'moyenne': round(moyenne, 2),\n"
                            "        'min': min(notes),\n        'max': max(notes),\n"
                            "        'mediane': mediane,\n"
                            "        'au_dessus_moyenne': sum(1 for n in notes if n > moyenne)\n    }\n\n"
                            "notes = [12, 15, 8, 18, 14, 11, 16, 9, 13]\nprint(analyser_notes(notes))"
                        ),
                    },
                    {
                        "titre": "Manipulation de fichiers CSV",
                        "difficulte": "Intermédiaire",
                        "duree": "45 min",
                        "enonce": "Lire un fichier CSV d'employés, filtrer par département, calculer la masse salariale et sauvegarder le résultat",
                        "solution": (
                            "import csv\nfrom pathlib import Path\n\n"
                            "def analyser_employes(fichier_csv, departement):\n"
                            "    employes = []\n    with open(fichier_csv, 'r', encoding='utf-8') as f:\n"
                            "        reader = csv.DictReader(f)\n"
                            "        for row in reader:\n            employes.append(row)\n\n"
                            "    dept_employes = [e for e in employes if e['departement'] == departement]\n"
                            "    masse_salariale = sum(float(e['salaire']) for e in dept_employes)\n\n"
                            "    sortie = Path(f'rapport_{departement}.csv')\n"
                            "    with open(sortie, 'w', newline='', encoding='utf-8') as f:\n"
                            "        writer = csv.DictWriter(f, fieldnames=dept_employes[0].keys())\n"
                            "        writer.writeheader()\n        writer.writerows(dept_employes)\n\n"
                            "    return {'nb': len(dept_employes), 'masse_salariale': masse_salariale}"
                        ),
                    },
                ],
                "erreurs": [
                    "Utiliser == pour comparer à None → utiliser 'is None' ou 'is not None'",
                    "Modifier une liste pendant qu'on l'itère → résultats imprévisibles",
                    "Utiliser des arguments mutables comme valeurs par défaut → def f(lst=[]) : bug classique",
                ],
                "objectifs": [
                    "Maîtriser les types de données Python",
                    "Écrire des fonctions claires et documentées",
                    "Utiliser les structures de contrôle efficacement",
                ],
                "concepts_cles": ["int", "str", "list", "dict", "def", "f-strings", "lambda", "comprehensions"],
            },
            {
                "titre": "Programmation Orientée Objet",
                "sections": [
                    ("Classes et Objets",
                     "Python supporte la POO complète : classes, héritage, encapsulation, polymorphisme, méthodes spéciales.",
                     "class CompteBancaire:\n    taux_interet = 0.02  # attribut de classe\n\n"
                     "    def __init__(self, titulaire, solde=0):\n"
                     "        self.titulaire = titulaire\n        self._solde    = solde  # _: convention 'privé'\n"
                     "        self._historique = []\n\n"
                     "    @property\n    def solde(self): return self._solde\n\n"
                     "    def deposer(self, montant):\n        if montant <= 0: raise ValueError('Montant invalide')\n"
                     "        self._solde += montant\n        self._historique.append(f'+{montant}€')\n\n"
                     "    def retirer(self, montant):\n        if montant > self._solde: raise ValueError('Solde insuffisant')\n"
                     "        self._solde -= montant\n\n"
                     "    def __str__(self): return f'Compte de {self.titulaire} : {self._solde}€'\n"
                     "    def __repr__(self): return f'CompteBancaire({self.titulaire!r}, {self._solde})'"),
                ],
                "exercices": [
                    {
                        "titre": "Système de gestion de bibliothèque",
                        "difficulte": "Intermédiaire",
                        "duree": "90 min",
                        "enonce": (
                            "Créer une bibliothèque avec :\n"
                            "- Classe Livre : titre, auteur, isbn, disponible\n"
                            "- Classe Membre : nom, email, livres_empruntes (max 3)\n"
                            "- Classe Bibliotheque : catalogue, membres, emprunts\n"
                            "- Méthodes : ajouter_livre(), inscrire_membre(), emprunter(), retourner()\n"
                            "- Gestion des erreurs : livre non disponible, quota dépassé"
                        ),
                        "solution": (
                            "from datetime import datetime, timedelta\n\n"
                            "class Livre:\n    def __init__(self, titre, auteur, isbn):\n"
                            "        self.titre = titre\n        self.auteur = auteur\n"
                            "        self.isbn = isbn\n        self.disponible = True\n"
                            "    def __str__(self): return f'{self.titre} — {self.auteur}'\n\n"
                            "class Membre:\n    QUOTA_MAX = 3\n"
                            "    def __init__(self, nom, email):\n"
                            "        self.nom = nom\n        self.email = email\n        self.emprunts = []\n"
                            "    def peut_emprunter(self): return len(self.emprunts) < self.QUOTA_MAX\n\n"
                            "class Bibliotheque:\n    def __init__(self):\n"
                            "        self.catalogue = {}\n        self.membres = {}\n        self.historique = []\n\n"
                            "    def ajouter_livre(self, livre):\n        self.catalogue[livre.isbn] = livre\n\n"
                            "    def emprunter(self, isbn, email):\n"
                            "        livre = self.catalogue.get(isbn)\n"
                            "        membre = self.membres.get(email)\n"
                            "        if not livre: raise ValueError('Livre introuvable')\n"
                            "        if not livre.disponible: raise ValueError('Livre non disponible')\n"
                            "        if not membre.peut_emprunter(): raise ValueError('Quota atteint')\n"
                            "        livre.disponible = False\n        membre.emprunts.append(isbn)\n"
                            "        self.historique.append({'isbn': isbn, 'email': email, 'date': datetime.now()})"
                        ),
                    },
                ],
                "erreurs": [
                    "Oublier 'self' comme premier paramètre des méthodes → TypeError",
                    "Utiliser des attributs de classe mutables partagés entre instances → bugs subtils",
                    "Ne pas appeler super().__init__() dans une sous-classe → attributs du parent manquants",
                ],
                "objectifs": [
                    "Concevoir des classes Python bien structurées",
                    "Utiliser l'héritage et le polymorphisme",
                    "Maîtriser les méthodes spéciales (dunder methods)",
                ],
                "concepts_cles": ["class", "__init__", "self", "héritage", "@property", "__str__", "super()"],
            },
            {
                "titre": "Modules Avancés et Bonnes Pratiques",
                "sections": [
                    ("Gestion des Exceptions et Context Managers",
                     "Python gère les exceptions avec try/except/else/finally. Les context managers (with) garantissent le nettoyage.",
                     "# Exceptions personnalisées\nclass ValidationError(Exception):\n    def __init__(self, champ, message):\n"
                     "        self.champ = champ\n        super().__init__(f'{champ}: {message}')\n\n"
                     "# try/except/else/finally\ntry:\n    result = 10 / diviseur\nexcept ZeroDivisionError:\n"
                     "    print('Division par zéro')\nexcept (TypeError, ValueError) as e:\n"
                     "    print(f'Type invalide: {e}')\nelse:\n    print(f'Résultat: {result}')  # si pas d'exception\n"
                     "finally:\n    print('Toujours exécuté')  # nettoyage\n\n"
                     "# Context manager personnalisé\nfrom contextlib import contextmanager\n\n"
                     "@contextmanager\ndef timer(label):\n    import time\n    debut = time.time()\n    try:\n        yield\n"
                     "    finally:\n        print(f'{label} : {time.time() - debut:.3f}s')\n\n"
                     "with timer('Calcul'):\n    result = sum(range(1_000_000))"),
                ],
                "exercices": [
                    {
                        "titre": "Décorateurs et métaprogrammation",
                        "difficulte": "Avancé",
                        "duree": "60 min",
                        "enonce": (
                            "1. Créer un décorateur @retry(n=3, delay=1) pour réessayer une fonction en cas d'exception\n"
                            "2. Créer un décorateur @cache_result pour mémoriser les résultats\n"
                            "3. Créer un décorateur @validate_types pour vérifier les types des arguments"
                        ),
                        "solution": (
                            "import functools\nimport time\n\n"
                            "def retry(n=3, delay=1, exceptions=(Exception,)):\n"
                            "    def decorator(func):\n        @functools.wraps(func)\n"
                            "        def wrapper(*args, **kwargs):\n            for attempt in range(n):\n"
                            "                try:\n                    return func(*args, **kwargs)\n"
                            "                except exceptions as e:\n"
                            "                    if attempt == n - 1: raise\n"
                            "                    time.sleep(delay)\n        return wrapper\n    return decorator\n\n"
                            "def cache_result(func):\n    cache = {}\n    @functools.wraps(func)\n"
                            "    def wrapper(*args):\n        if args not in cache:\n"
                            "            cache[args] = func(*args)\n        return cache[args]\n    return wrapper\n\n"
                            "@retry(n=3, delay=0.5)\n@cache_result\ndef appel_api(endpoint): ..."
                        ),
                    },
                ],
                "erreurs": [
                    "Attraper Exception de façon trop large → masque les vraies erreurs",
                    "Oublier @functools.wraps dans un décorateur → perd le __name__ et __doc__ de la fonction",
                    "Ne pas fermer les fichiers → fuites de ressources (toujours utiliser 'with open')",
                ],
                "objectifs": [
                    "Gérer les exceptions de manière robuste",
                    "Créer des décorateurs réutilisables",
                    "Utiliser les générateurs et comprehensions avancées",
                ],
                "concepts_cles": ["try/except", "with", "décorateurs", "générateurs", "comprehensions", "functools"],
            },
        ],
        "quiz": [
            ("Différence list et tuple ?", "List : mutable (modifiable), syntaxe []. Tuple : immuable, syntaxe (). Tuples sont plus rapides et hashables."),
            ("Qu'est-ce que GIL ?", "Global Interpreter Lock — verrou Python qui empêche l'exécution parallèle de threads Python. Contourné avec multiprocessing."),
            ("Différence == et 'is' ?", "== compare les valeurs. 'is' compare les références mémoire (identité d'objet). Utiliser 'is' seulement pour None/True/False."),
            ("Qu'est-ce qu'un générateur ?", "Fonction avec 'yield' qui produit des valeurs à la demande sans tout stocker en mémoire. Économique pour les grandes séquences."),
            ("À quoi sert @property ?", "Permet d'accéder à une méthode comme un attribut, avec un getter/setter/deleter. Encapsulation propre."),
            ("Différence *args et **kwargs ?", "*args : arguments positionnels variables (tuple). **kwargs : arguments nommés variables (dict)."),
            ("Qu'est-ce qu'une comprehension ?", "[x*2 for x in range(10) if x%2==0] — liste créée en une ligne. Aussi dict {k:v for k,v in items} et set {x for x}."),
            ("Qu'est-ce que 'with' ?", "Context manager : garantit l'exécution de __exit__ même en cas d'exception. Idéal pour fichiers, connexions BDD, locks."),
            ("Différence deepcopy et copy ?", "copy.copy() : copie superficielle (objets imbriqués partagés). copy.deepcopy() : copie récursive complète."),
            ("Qu'est-ce que __slots__ ?", "Remplace __dict__ par une liste fixe d'attributs. Réduit l'utilisation mémoire des classes avec beaucoup d'instances."),
        ],
        "plan_jours": [
            ("Jour 1", "Variables, types, opérateurs, input/output, f-strings", ["int", "str", "list", "print", "input"]),
            ("Jour 2", "Structures de contrôle, boucles, fonctions, portée", ["if/elif/else", "for", "while", "def", "return"]),
            ("Jour 3", "Listes, tuples, dictionnaires, sets, comprehensions", ["list", "dict", "set", "zip", "enumerate"]),
            ("Jour 4", "POO : classes, objets, héritage, méthodes spéciales", ["class", "__init__", "super()", "@property"]),
            ("Jour 5", "Fichiers, exceptions, modules, packages", ["open()", "try/except", "import", "pathlib"]),
            ("Jour 6", "Décorateurs, générateurs, fonctions avancées", ["@decorator", "yield", "functools", "itertools"]),
            ("Jour 7", "Projet final : application complète avec modules, tests, doc", ["unittest", "pytest", "argparse"]),
        ],
    },
}

# Alias de sujets
# ==============================================================================
# ALIAS + DOMAINES ÉTENDUS — 100+ sujets, tous domaines
# ==============================================================================

# Alias techniques
ALIAS = {
    # Programmation web
    "js": "javascript", "nodejs": "javascript", "node": "javascript",
    "typescript": "javascript", "ts": "javascript",
    "reactjs": "react", "react.js": "react",
    "vuejs": "vue", "vue.js": "vue", "angular": "angular",
    "flask": "python", "fastapi": "python",
    "spring": "java", "spring boot": "java",
    "mysql": "sql", "postgresql": "sql", "postgres": "sql", "sqlite": "sql",
    "mongodb": "nosql", "redis": "nosql", "elasticsearch": "nosql",
    # IA / Data
    "ml": "machine learning", "deep learning": "machine learning",
    "ia": "machine learning", "ai": "machine learning",
    "sklearn": "machine learning", "pandas": "machine learning",
    "tensorflow": "deep learning", "pytorch": "deep learning",
    "nlp": "deep learning", "computer vision": "deep learning",
    "llm": "deep learning", "gpt": "deep learning",
    # DevOps / Cloud
    "docker": "devops", "kubernetes": "devops", "k8s": "devops",
    "ci/cd": "devops", "jenkins": "devops", "github actions": "devops",
    "aws": "cloud", "azure": "cloud", "gcp": "cloud",
    "google cloud": "cloud", "amazon web services": "cloud",
    "terraform": "devops", "ansible": "devops",
    # Business
    "excel": "microsoft excel", "vba": "microsoft excel",
    "powerbi": "power bi", "power bi": "power bi",
    "tableau": "data visualization",
    "gestion de projet": "project management", "pmp": "project management",
    "agile": "project management", "scrum": "project management",
    "kanban": "project management",
    "rh": "ressources humaines", "hr": "ressources humaines",
    "compta": "comptabilité", "accounting": "comptabilité",
    "mkt": "marketing", "digital marketing": "marketing",
    "seo": "marketing", "sem": "marketing", "ads": "marketing",
    # Langues
    "english": "anglais", "english for work": "anglais",
    "español": "espagnol", "spanish": "espagnol",
    "deutsch": "allemand", "german": "allemand",
    # Design
    "ui": "ux/ui design", "ux": "ux/ui design", "figma": "ux/ui design",
    "adobe": "graphic design", "photoshop": "graphic design",
    "illustrator": "graphic design",
    # Sciences
    "physique": "physique", "chimie": "chimie", "bio": "biologie",
    "maths": "mathématiques", "statistics": "statistiques", "stats": "statistiques",
    "finance": "finance", "économie": "économie", "economy": "économie",
}

# Catalogue étendu de domaines — structure légère pour 100+ sujets
# Chaque domaine a : description, chapitres (4), objectifs, quiz (10), plan (7j)
DOMAINES_ETENDUS = {
    # ════════════════════════════════
    # DÉVELOPPEMENT WEB & MOBILE
    # ════════════════════════════════
    "vue": {
        "domaine": "Développement Web",
        "icone": "⚡",
        "description": "Framework JavaScript progressif pour construire des interfaces utilisateur réactives. Léger, flexible et facile à apprendre.",
        "prerequis": "HTML, CSS, JavaScript de base",
        "debouches": ["Développeur Frontend", "Développeur Full-Stack", "Architecte Vue.js"],
        "chapitres_titres": [
            "Installation, syntaxe et composants Vue 3",
            "Réactivité, Composition API et Pinia (state management)",
            "Vue Router, composants avancés et transitions",
            "Tests, optimisation et déploiement production",
        ],
        "competences": [
            "Créer des composants Vue 3 avec Composition API",
            "Gérer l'état global avec Pinia",
            "Implémenter la navigation avec Vue Router",
            "Optimiser et déployer une application Vue",
        ],
        "outils": ["Vue 3", "Vite", "Pinia", "Vue Router", "Vitest", "Nuxt.js"],
        "exercices_types": [
            "Todo App réactive avec Composition API",
            "Dashboard avec gestion d'état Pinia",
            "SPA avec routing et authentification",
            "Application e-commerce complète",
        ],
        "quiz_qa": [
            ("Différence Options API vs Composition API ?",
             "Options API : structure par options (data, methods, computed). Composition API (Vue 3) : logique organisée par fonctionnalité avec setup(), ref(), reactive(). Plus flexible et réutilisable."),
            ("À quoi sert ref() ?",
             "Crée une valeur réactive pour les types primitifs. Accès via .value en JS, directement dans le template."),
            ("Différence ref() et reactive() ?",
             "ref() : pour primitifs (string, number, boolean). reactive() : pour objets/tableaux. ref() retourne un objet avec .value, reactive() retourne un proxy de l'objet."),
            ("Qu'est-ce que Pinia ?",
             "Store officiel Vue 3, successeur de Vuex. Plus simple, compatible TypeScript, sans mutations. Stores définis avec defineStore()."),
            ("À quoi sert computed() ?",
             "Crée une valeur dérivée mise en cache. Elle se recalcule uniquement quand ses dépendances changent. Équivalent d'un getter optimisé."),
            ("Différence v-if et v-show ?",
             "v-if : détruit/crée le DOM. v-show : toggle display:none. v-show plus rapide pour toggle fréquent, v-if pour affichage conditionnel rare."),
            ("Qu'est-ce que provide/inject ?",
             "Mécanisme pour partager des données entre composants parents/enfants sans passer par les props à chaque niveau (évite le prop drilling)."),
            ("Cycle de vie Vue 3 ?",
             "onBeforeMount, onMounted, onBeforeUpdate, onUpdated, onBeforeUnmount, onUnmounted. Définis dans setup() avec Composition API."),
            ("Qu'est-ce qu'un composable ?",
             "Fonction commençant par 'use' qui encapsule de la logique réutilisable avec Composition API (ex: useFetch, useAuth)."),
            ("Comment optimiser les perfs Vue ?",
             "v-once pour contenu statique, v-memo pour listes, defineAsyncComponent() pour lazy loading, shallowRef/shallowReactive pour grandes structures."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Setup Vite + Vue 3, premier composant, template syntax, v-bind, v-on"),
            ("Jour 2", "ref(), reactive(), computed(), watch(), Composition API complète"),
            ("Jour 3", "Composants : props, emits, slots, provide/inject, composables"),
            ("Jour 4", "Vue Router : routes, params, guards, navigation programmatique"),
            ("Jour 5", "Pinia : stores, actions, getters, persistance"),
            ("Jour 6", "Tests Vitest, optimisation, lazy loading, code splitting"),
            ("Jour 7", "Projet final : app complète avec Router + Pinia + API REST"),
        ],
    },

    "angular": {
        "domaine": "Développement Web",
        "icone": "🔴",
        "description": "Framework TypeScript complet développé par Google. Architecture MVC stricte, idéal pour grandes applications enterprise.",
        "prerequis": "TypeScript, HTML, CSS",
        "debouches": ["Développeur Angular", "Développeur Enterprise", "Tech Lead Frontend"],
        "chapitres_titres": [
            "Angular CLI, modules, composants et TypeScript",
            "Services, injection de dépendances et RxJS",
            "Routing, formulaires et validation",
            "Tests, lazy loading et déploiement",
        ],
        "competences": [
            "Créer des composants Angular avec TypeScript",
            "Utiliser RxJS et les Observables",
            "Gérer le routing et les formulaires réactifs",
            "Tester avec Jasmine/Karma",
        ],
        "outils": ["Angular 17+", "TypeScript", "RxJS", "Angular CLI", "Jasmine", "NgRx"],
        "exercices_types": [
            "CRUD avec services et HttpClient",
            "Formulaires réactifs avec validation",
            "Authentification JWT avec guards",
            "Application enterprise complète",
        ],
        "quiz_qa": [
            ("Qu'est-ce que l'injection de dépendances Angular ?",
             "Mécanisme qui fournit automatiquement les dépendances (services) aux composants via le constructeur. Géré par l'Injector Angular."),
            ("Différence Observable et Promise ?",
             "Observable (RxJS) : flux de données multiples, annulable, lazy. Promise : une seule valeur future, non annulable, eager."),
            ("Qu'est-ce qu'un module Angular ?",
             "Classe avec @NgModule qui regroupe composants, directives, pipes et services liés. AppModule est le module racine."),
            ("Différence ngOnInit et constructor ?",
             "Constructor : initialisation TS basique, injection de deps. ngOnInit : initialisation Angular, accès aux @Input, appels API."),
            ("Qu'est-ce que le Change Detection ?",
             "Mécanisme qui détecte les changements de données et met à jour le DOM. Deux stratégies : Default (vérifie tout) et OnPush (vérifie si Input change)."),
            ("À quoi sert async pipe ?",
             "Souscrit automatiquement à un Observable/Promise dans le template et se désabonne à la destruction du composant."),
            ("Qu'est-ce qu'un resolver ?",
             "Guard de routing qui charge des données AVANT la navigation vers une route, évitant les états de chargement dans le composant."),
            ("Différence FormGroup et FormControl ?",
             "FormControl : contrôle un seul champ. FormGroup : regroupe plusieurs FormControl. FormArray : liste dynamique de contrôles."),
            ("Qu'est-ce que NgRx ?",
             "Gestion d'état Redux pour Angular. Store centralisé, Actions, Reducers purs, Effects pour les side effects async."),
            ("Comment optimiser une app Angular ?",
             "OnPush change detection, lazy loading des modules, trackBy dans ngFor, pure pipes, tree shaking, budgets de build."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Angular CLI, structure projet, composants, templates, data binding"),
            ("Jour 2", "Directives (ngIf, ngFor, ngClass), pipes, communication composants"),
            ("Jour 3", "Services, injection de dépendances, HttpClient, RxJS basique"),
            ("Jour 4", "Routing : routes, paramètres, guards, lazy loading"),
            ("Jour 5", "Formulaires réactifs, validation, formulaires dynamiques"),
            ("Jour 6", "Tests unitaires Jasmine, optimisation, build production"),
            ("Jour 7", "Projet final : application complète avec authentification"),
        ],
    },

    "nosql": {
        "domaine": "Bases de Données",
        "icone": "🍃",
        "description": "Bases de données non-relationnelles : MongoDB, Redis, Elasticsearch. Scalabilité horizontale, flexibilité des schémas.",
        "prerequis": "Notions de base de données, JSON",
        "debouches": ["DBA NoSQL", "Architecte Data", "Backend Developer"],
        "chapitres_titres": [
            "MongoDB : documents, collections, CRUD et agrégations",
            "Redis : cache, pub/sub, structures de données",
            "Elasticsearch : indexation, recherche full-text, agrégations",
            "Architecture NoSQL : choix, patterns, scalabilité",
        ],
        "competences": [
            "Modéliser des données pour MongoDB",
            "Utiliser Redis comme cache et message broker",
            "Indexer et rechercher avec Elasticsearch",
            "Choisir la bonne BDD NoSQL selon le cas d'usage",
        ],
        "outils": ["MongoDB 7+", "Mongoose", "Redis 7", "Elasticsearch 8", "Docker"],
        "exercices_types": [
            "API REST avec MongoDB et Mongoose",
            "Système de cache Redis pour une API",
            "Moteur de recherche Elasticsearch",
            "Architecture hybride SQL + NoSQL",
        ],
        "quiz_qa": [
            ("Différence SQL et NoSQL ?",
             "SQL : schéma fixe, ACID, relations, vertical scaling. NoSQL : schéma flexible, BASE, horizontal scaling. Pas de remplacement, usages différents."),
            ("Quand utiliser MongoDB ?",
             "Documents JSON flexibles, données hiérarchiques, prototypage rapide, catalogues produits, CMS. Éviter pour transactions complexes multi-documents."),
            ("Quand utiliser Redis ?",
             "Cache (sessions, requêtes), compteurs temps réel, pub/sub, leaderboards, rate limiting. Redis est in-memory donc très rapide."),
            ("Qu'est-ce qu'un index MongoDB ?",
             "Structure B-tree qui accélère les requêtes. Sans index = collection scan. Créer sur les champs filtrés/triés fréquemment."),
            ("Différence embedding et referencing MongoDB ?",
             "Embedding : sous-documents imbriqués (1 seule lecture). Referencing : ObjectId vers autre collection (jointure via $lookup). Embedding si données liées toujours lues ensemble."),
            ("Qu'est-ce que le pipeline d'agrégation ?",
             "Suite d'étapes ($match, $group, $sort, $project, $lookup) qui transforment les documents. Équivalent des requêtes SQL complexes."),
            ("TTL en Redis ?",
             "Time To Live : durée de vie d'une clé. EXPIRE key 3600 pour expirer après 1h. Essentiel pour les caches et sessions."),
            ("Qu'est-ce qu'un shard MongoDB ?",
             "Partition horizontale des données sur plusieurs serveurs. Chaque shard contient un sous-ensemble des données. Scale-out pour les très grands volumes."),
            ("Différence replica set et sharding ?",
             "Replica set : haute disponibilité (copies des mêmes données). Sharding : scalabilité (données réparties). Souvent combinés."),
            ("Qu'est-ce qu'Elasticsearch ?",
             "Moteur de recherche distribué basé sur Lucene. Indexe des documents JSON, recherche full-text ultra-rapide, analytics en temps réel."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Introduction NoSQL, MongoDB : installation, CRUD, opérateurs"),
            ("Jour 2", "MongoDB avancé : agrégations, index, schéma design"),
            ("Jour 3", "Mongoose : ODM, modèles, validation, middleware"),
            ("Jour 4", "Redis : structures de données, cache, expiration, pub/sub"),
            ("Jour 5", "Elasticsearch : indexation, mapping, requêtes, agrégations"),
            ("Jour 6", "Architecture : patterns, migration, monitoring, performance"),
            ("Jour 7", "Projet final : backend avec MongoDB + Redis + Elasticsearch"),
        ],
    },

    "devops": {
        "domaine": "DevOps & Infrastructure",
        "icone": "⚙️",
        "description": "Culture, pratiques et outils pour unifier développement et opérations. Docker, Kubernetes, CI/CD, Infrastructure as Code.",
        "prerequis": "Linux de base, notions de réseau",
        "debouches": ["DevOps Engineer", "SRE", "Platform Engineer", "Cloud Architect"],
        "chapitres_titres": [
            "Docker : conteneurs, images, Docker Compose",
            "CI/CD : GitHub Actions, pipelines, tests automatisés",
            "Kubernetes : pods, services, déploiements, Helm",
            "Infrastructure as Code : Terraform, Ansible, monitoring",
        ],
        "competences": [
            "Conteneuriser des applications avec Docker",
            "Créer des pipelines CI/CD automatisés",
            "Orchestrer des conteneurs avec Kubernetes",
            "Gérer l'infrastructure avec Terraform",
        ],
        "outils": ["Docker", "Kubernetes", "GitHub Actions", "Terraform", "Ansible", "Prometheus", "Grafana"],
        "exercices_types": [
            "Dockeriser une app web full-stack",
            "Pipeline CI/CD complet avec tests et déploiement",
            "Déploiement Kubernetes avec auto-scaling",
            "Infrastructure cloud avec Terraform",
        ],
        "quiz_qa": [
            ("Différence VM et conteneur ?",
             "VM : OS complet virtualisé, lourd (Go). Conteneur : partage le kernel host, léger (Mo), démarrage rapide. Docker utilise les namespaces et cgroups Linux."),
            ("Qu'est-ce qu'un Dockerfile ?",
             "Fichier de configuration pour construire une image Docker. Chaque instruction (FROM, RUN, COPY, CMD) crée un layer mis en cache."),
            ("Qu'est-ce que Docker Compose ?",
             "Outil pour définir et lancer des applications multi-conteneurs via un fichier YAML. Idéal pour le développement local (app + BDD + cache)."),
            ("Différence CMD et ENTRYPOINT ?",
             "ENTRYPOINT : commande principale non-overridable facilement. CMD : arguments par défaut, facilement overridables. Souvent combinés."),
            ("Qu'est-ce qu'un Pod Kubernetes ?",
             "Plus petite unité déployable. Contient 1+ conteneurs partageant réseau et stockage. Éphémère, géré par des controllers (Deployment, StatefulSet)."),
            ("Différence Deployment et StatefulSet ?",
             "Deployment : pods sans état, interchangeables, scale facile. StatefulSet : pods avec identité stable, pour BDD et apps stateful."),
            ("Qu'est-ce qu'un Service Kubernetes ?",
             "Abstraction réseau stable pour accéder aux pods. Types : ClusterIP (interne), NodePort (port fixe), LoadBalancer (cloud), Ingress (HTTP)."),
            ("Qu'est-ce que l'Infrastructure as Code ?",
             "Gérer l'infrastructure via du code versionné (Terraform, Ansible). Reproductible, auditable, automatisable. Évite les configurations manuelles."),
            ("Différence Terraform et Ansible ?",
             "Terraform : provisioning d'infrastructure (créer/détruire ressources cloud). Ansible : configuration et déploiement sur serveurs existants."),
            ("Qu'est-ce que le blue-green deployment ?",
             "Deux environnements identiques. Blue = production actuelle. Green = nouvelle version. Bascule instantanée du trafic. Rollback immédiat possible."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Linux essentiel, Docker : images, conteneurs, Dockerfile"),
            ("Jour 2", "Docker Compose, réseaux Docker, volumes, registry"),
            ("Jour 3", "CI/CD : GitHub Actions, tests automatisés, qualité de code"),
            ("Jour 4", "Kubernetes : architecture, pods, deployments, services"),
            ("Jour 5", "Kubernetes avancé : Helm, ConfigMaps, Secrets, HPA"),
            ("Jour 6", "Terraform, Ansible, monitoring Prometheus + Grafana"),
            ("Jour 7", "Projet final : app conteneurisée avec CI/CD + déploiement K8s"),
        ],
    },

    "cloud": {
        "domaine": "Cloud Computing",
        "icone": "☁️",
        "description": "Maîtriser les services cloud AWS, Azure ou GCP. Compute, stockage, bases de données managées, serverless, IAM.",
        "prerequis": "Réseaux de base, Linux",
        "debouches": ["Cloud Architect", "Cloud Engineer", "Solutions Architect"],
        "chapitres_titres": [
            "Fondamentaux Cloud : modèles IaaS/PaaS/SaaS, régions, IAM",
            "Compute & Networking : VM, Load Balancer, VPC, DNS",
            "Stockage & Bases de données managées : S3, RDS, DynamoDB",
            "Serverless, CI/CD cloud et architecture haute disponibilité",
        ],
        "competences": [
            "Déployer des applications sur AWS/Azure/GCP",
            "Configurer le réseau et la sécurité cloud",
            "Utiliser les services managés (BDD, cache, queue)",
            "Architecturer pour la haute disponibilité",
        ],
        "outils": ["AWS / Azure / GCP", "Terraform", "CloudFormation", "Lambda", "S3", "RDS", "CloudWatch"],
        "exercices_types": [
            "Déployer une app web avec load balancer",
            "Architecture serverless avec Lambda + API Gateway",
            "Pipeline MLOps sur cloud",
            "Infrastructure multi-région haute disponibilité",
        ],
        "quiz_qa": [
            ("Différence IaaS, PaaS, SaaS ?",
             "IaaS : infrastructure virtualisée (EC2). PaaS : plateforme gérée (Elastic Beanstalk). SaaS : logiciel complet (Gmail). Plus on monte, moins on gère."),
            ("Qu'est-ce qu'un bucket S3 ?",
             "Stockage objet AWS : fichiers de n'importe quelle taille, durabilité 99.999999999%, accessible via URL. Idéal pour assets statiques, backups, data lake."),
            ("Qu'est-ce que IAM ?",
             "Identity and Access Management : gestion des permissions cloud. Utilisateurs, groupes, rôles, politiques JSON. Principe du moindre privilège."),
            ("Différence horizontal et vertical scaling ?",
             "Vertical : ajouter RAM/CPU à une machine (scale up). Horizontal : ajouter des machines (scale out). Cloud favorise l'horizontal + load balancer."),
            ("Qu'est-ce que le serverless ?",
             "Pas de serveur à gérer. Le cloud exécute du code à la demande (AWS Lambda, Azure Functions). Facturation à l'invocation. Auto-scaling natif."),
            ("Qu'est-ce qu'une VPC ?",
             "Virtual Private Cloud : réseau privé isolé dans le cloud. Subnets publics/privés, security groups, NAT gateway, routage personnalisé."),
            ("Différence RDS et DynamoDB ?",
             "RDS : SQL managé (PostgreSQL, MySQL, Aurora). DynamoDB : NoSQL clé-valeur serverless, scalabilité massive, latence milliseconde."),
            ("Qu'est-ce qu'un CDN ?",
             "Content Delivery Network (CloudFront, Azure CDN) : distribue les contenus statiques depuis des serveurs proches des utilisateurs. Réduit la latence."),
            ("Qu'est-ce que l'auto-scaling ?",
             "Ajuste automatiquement le nombre de serveurs selon la charge (CPU, requêtes). Scale out quand charge ↑, scale in quand charge ↓. Économique et résilient."),
            ("Différence disponibilité zone et région ?",
             "Région : zone géographique (eu-west-1). Availability Zone : datacenter isolé dans la région. Déployer sur plusieurs AZ garantit la haute disponibilité."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Compte cloud, IAM, régions, AZ, services fondamentaux"),
            ("Jour 2", "Compute : VM, auto-scaling, load balancer, images"),
            ("Jour 3", "Réseau : VPC, subnets, security groups, DNS"),
            ("Jour 4", "Stockage : S3, EBS, EFS, Glacier — BDD managées : RDS, DynamoDB"),
            ("Jour 5", "Serverless : Lambda, API Gateway, Step Functions"),
            ("Jour 6", "CI/CD cloud, monitoring CloudWatch, gestion des coûts"),
            ("Jour 7", "Projet final : architecture 3-tiers haute disponibilité sur cloud"),
        ],
    },

    # ════════════════════════════════
    # BUSINESS & MANAGEMENT
    # ════════════════════════════════
    "project management": {
        "domaine": "Management",
        "icone": "📋",
        "description": "Planifier, exécuter et livrer des projets avec succès. Méthodes Agile, Scrum, Kanban, PRINCE2 et outils modernes.",
        "prerequis": "Aucun prérequis technique",
        "debouches": ["Chef de Projet", "Scrum Master", "Product Owner", "PMO"],
        "chapitres_titres": [
            "Fondamentaux : triangle coût/délai/qualité, cycle de vie projet",
            "Agile & Scrum : sprints, ceremonies, backlog, vélocité",
            "Planification : WBS, Gantt, gestion des risques et parties prenantes",
            "Leadership, communication et clôture de projet",
        ],
        "competences": [
            "Planifier un projet avec WBS et Gantt",
            "Animer des sprints Scrum efficaces",
            "Gérer les risques et parties prenantes",
            "Livrer dans les délais et budget",
        ],
        "outils": ["Jira", "Trello", "Asana", "MS Project", "Confluence", "Miro", "Monday.com"],
        "exercices_types": [
            "Créer un backlog produit priorisé",
            "Planifier un sprint de 2 semaines",
            "Analyse et matrice des risques",
            "Plan de communication projet",
        ],
        "quiz_qa": [
            ("Triangle de contraintes projet ?",
             "Scope, Time, Cost — la triple contrainte. Changer l'un impacte les deux autres. La qualité est souvent ajoutée comme 4ème dimension."),
            ("Différence Agile et Waterfall ?",
             "Waterfall : séquentiel, phases fixes, peu flexible. Agile : itératif, adaptatif, livraisons fréquentes. Agile mieux pour l'incertitude et l'innovation."),
            ("Qu'est-ce qu'un sprint Scrum ?",
             "Itération de 1-4 semaines avec objectif fixe. Comprend : Sprint Planning, Daily Stand-up, Sprint Review, Retrospective."),
            ("Rôles Scrum ?",
             "Product Owner (priorise le backlog), Scrum Master (facilite, retire les obstacles), Development Team (auto-organisée, livre l'incrément)."),
            ("Différence User Story et tâche ?",
             "User Story : besoin fonctionnel du point de vue utilisateur (En tant que... Je veux... Afin de...). Tâche : action technique pour réaliser la User Story."),
            ("Qu'est-ce que la vélocité ?",
             "Quantité de story points livrée par sprint. Mesure la capacité de l'équipe. Sert à planifier les sprints futurs (stable après 3-4 sprints)."),
            ("Qu'est-ce qu'une rétrospective ?",
             "Cérémonie Scrum de fin de sprint : What went well, What didn't, What to improve. L'équipe s'améliore continuellement."),
            ("Différence Product Backlog et Sprint Backlog ?",
             "Product Backlog : toutes les User Stories du produit, priorisées par le PO. Sprint Backlog : sous-ensemble sélectionné pour le sprint en cours."),
            ("Qu'est-ce que le chemin critique ?",
             "Séquence de tâches la plus longue qui détermine la durée minimale du projet. Tout retard sur le chemin critique retarde le projet."),
            ("Definition of Done ?",
             "Critères qu'un incrément doit satisfaire pour être considéré terminé. Partagée par toute l'équipe, évite les malentendus sur 'fini'."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Fondamentaux projet, parties prenantes, charte de projet"),
            ("Jour 2", "Planification : WBS, Gantt, estimation, budget"),
            ("Jour 3", "Gestion des risques, qualité, communication"),
            ("Jour 4", "Agile : valeurs, principes, User Stories, backlog"),
            ("Jour 5", "Scrum : rôles, ceremonies, sprint planning, daily"),
            ("Jour 6", "Kanban, Lean, outils (Jira/Trello), métriques"),
            ("Jour 7", "Projet final : planifier un projet complet de A à Z"),
        ],
    },

    "marketing": {
        "domaine": "Business & Communication",
        "icone": "📣",
        "description": "Marketing digital moderne : SEO, réseaux sociaux, email marketing, publicité payante, analytics et stratégie de contenu.",
        "prerequis": "Aucun prérequis",
        "debouches": ["Digital Marketer", "Community Manager", "SEO Manager", "Growth Hacker"],
        "chapitres_titres": [
            "Fondamentaux marketing : 4P, personas, funnel, positionnement",
            "SEO & Content Marketing : référencement, copywriting, blog",
            "Réseaux sociaux & publicité payante (Meta Ads, Google Ads)",
            "Email marketing, analytics Google, growth hacking",
        ],
        "competences": [
            "Créer une stratégie marketing digitale complète",
            "Optimiser un site pour le SEO",
            "Créer et analyser des campagnes publicitaires",
            "Mesurer le ROI marketing",
        ],
        "outils": ["Google Analytics 4", "Google Ads", "Meta Ads", "Semrush", "Mailchimp", "Canva", "HubSpot"],
        "exercices_types": [
            "Audit SEO d'un site existant",
            "Calendrier éditorial 30 jours",
            "Campagne Meta Ads de A à Z",
            "Tableau de bord analytics",
        ],
        "quiz_qa": [
            ("Les 4P du marketing ?",
             "Product (produit), Price (prix), Place (distribution), Promotion (communication). Cadre fondamental de toute stratégie marketing."),
            ("Qu'est-ce qu'un persona ?",
             "Représentation semi-fictive du client idéal basée sur des données réelles : démographie, comportements, objectifs, frustrations. Guide les décisions marketing."),
            ("Différence SEO et SEA ?",
             "SEO : référencement naturel (gratuit, long terme, durable). SEA : publicité payante search (Google Ads, immédiat, s'arrête sans budget)."),
            ("Qu'est-ce que le funnel marketing ?",
             "Entonnoir de conversion : Awareness → Interest → Consideration → Intent → Conversion → Loyalty. Chaque étape a ses tactiques."),
            ("Qu'est-ce que le CTR ?",
             "Click-Through Rate : (clics / impressions) × 100. Mesure l'attractivité d'une annonce ou d'un résultat organique. Benchmark : 2-5% pour Google Ads."),
            ("Différence reach et impressions ?",
             "Reach : nombre de personnes uniques touchées. Impressions : nombre total d'affichages (une personne peut voir plusieurs fois). Reach ≤ Impressions."),
            ("Qu'est-ce que le ROAS ?",
             "Return On Ad Spend : revenus générés / budget publicitaire. ROAS de 4 = 4€ gagnés pour 1€ dépensé. Objectif minimum souvent 3-4x."),
            ("Qu'est-ce que l'email marketing ?",
             "Canal direct avec le client. Taux d'ouverture moyen 20-25%. ROI excellent (36$ pour 1$ investi). Clé : segmentation, personnalisation, A/B test."),
            ("KPIs essentiels à suivre ?",
             "Traffic, taux de conversion, CAC (coût acquisition client), LTV (valeur vie client), taux de rebond, positions SEO, engagement social."),
            ("Qu'est-ce que le growth hacking ?",
             "Approche expérimentale de croissance rapide avec budget limité. Tests A/B rapides, viral loops, referral programs, product-led growth."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Stratégie marketing, personas, positionnement, objectifs SMART"),
            ("Jour 2", "SEO : mots-clés, on-page, technique, netlinking"),
            ("Jour 3", "Content marketing : blog, copywriting, calendrier éditorial"),
            ("Jour 4", "Réseaux sociaux : stratégie organique, community management"),
            ("Jour 5", "Publicité payante : Google Ads, Meta Ads, LinkedIn Ads"),
            ("Jour 6", "Email marketing, marketing automation, CRM"),
            ("Jour 7", "Analytics, A/B testing, reporting ROI, growth hacking"),
        ],
    },

    "microsoft excel": {
        "domaine": "Bureautique & Productivité",
        "icone": "📊",
        "description": "Maîtrise complète d'Excel : formules avancées, tableaux croisés dynamiques, macros VBA, Power Query et visualisation.",
        "prerequis": "Utilisation de base d'un ordinateur",
        "debouches": ["Analyste Business", "Contrôleur de Gestion", "Data Analyst", "Assistant Comptable"],
        "chapitres_titres": [
            "Formules essentielles : RECHERCHEV, INDEX/EQUIV, SI imbriqués",
            "Tableaux croisés dynamiques (TCD) et graphiques avancés",
            "Power Query : import, nettoyage et transformation de données",
            "Macros VBA : automatisation et formulaires",
        ],
        "competences": [
            "Maîtriser les formules avancées Excel",
            "Créer des TCD et tableaux de bord",
            "Automatiser avec Power Query et VBA",
            "Analyser et visualiser des données complexes",
        ],
        "outils": ["Excel 365", "Power Query", "Power Pivot", "VBA", "Power BI (optionnel)"],
        "exercices_types": [
            "Tableau de bord commercial avec TCD",
            "Consolidation de fichiers avec Power Query",
            "Macro VBA pour rapport automatique",
            "Modèle financier avec simulation",
        ],
        "quiz_qa": [
            ("Différence RECHERCHEV et INDEX/EQUIV ?",
             "RECHERCHEV : cherche dans la première colonne, retourne vers la droite. INDEX/EQUIV : plus flexible, cherche n'importe où, ne dépend pas de la position de colonne."),
            ("Qu'est-ce qu'une référence absolue ?",
             "Référence fixe avec $ : $A$1 (ligne et colonne fixes), $A1 (colonne fixe), A$1 (ligne fixe). Essentielle pour les formules copiées."),
            ("À quoi sert SIERREUR ?",
             "Capture les erreurs (#N/A, #DIV/0!, #REF!) et retourne une valeur alternative. =SIERREUR(RECHERCHEV(...), 'Non trouvé')."),
            ("Qu'est-ce qu'un TCD ?",
             "Tableau Croisé Dynamique : résume et analyse rapidement de grandes quantités de données. Drag & drop de champs, filtres, sous-totaux automatiques."),
            ("Différence SOMME.SI et SOMME.SI.ENS ?",
             "SOMME.SI : un seul critère. SOMME.SI.ENS : plusieurs critères simultanés. SOMME.SI.ENS(plage_somme; plage1; critère1; plage2; critère2)."),
            ("Qu'est-ce que Power Query ?",
             "Outil ETL intégré Excel : importe données depuis diverses sources, les transforme (nettoie, pivot, fusionne) sans formules. Rafraîchissement automatique."),
            ("Qu'est-ce qu'une macro VBA ?",
             "Code Visual Basic for Applications qui automatise des tâches répétitives. Enregistrement automatique ou écriture manuelle dans l'éditeur VBE."),
            ("Raccourcis essentiels Excel ?",
             "Ctrl+Shift+L (filtres), Ctrl+T (tableau), F4 (répéter/référence absolue), Ctrl+; (date), Alt+= (somme auto), Ctrl+Shift+Fin (sélection fin)."),
            ("Qu'est-ce que XLOOKUP ?",
             "Successeur de RECHERCHEV (Excel 365) : cherche dans n'importe quel sens, gère les erreurs natitement, retourne des plages, syntaxe simplifiée."),
            ("Comment protéger un classeur ?",
             "Révision → Protéger la feuille (mots de passe, cellules verrouillées). Protéger le classeur (structure). Format → Cellules → Protection pour définir les cellules éditables."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Interface, navigation, formules de base, mise en forme"),
            ("Jour 2", "Formules avancées : RECHERCHEV, INDEX/EQUIV, logiques imbriquées"),
            ("Jour 3", "Tableaux, TCD, graphiques dynamiques, slicers"),
            ("Jour 4", "Power Query : import multi-sources, nettoyage, transformation"),
            ("Jour 5", "Fonctions statistiques, financières, texte, date"),
            ("Jour 6", "VBA : macros, procédures, boucles, formulaires"),
            ("Jour 7", "Projet final : tableau de bord complet automatisé"),
        ],
    },

    "comptabilité": {
        "domaine": "Finance & Gestion",
        "icone": "💰",
        "description": "Comptabilité générale, analytique et de gestion. PCG, états financiers, fiscalité et analyse de la performance.",
        "prerequis": "Notions de mathématiques de base",
        "debouches": ["Comptable", "Assistant Comptable", "Contrôleur de Gestion", "Expert-Comptable"],
        "chapitres_titres": [
            "Fondamentaux : plan comptable, débit/crédit, journaux",
            "États financiers : bilan, compte de résultat, tableau de flux",
            "Comptabilité analytique et contrôle de gestion",
            "Fiscalité d'entreprise : TVA, IS, liasse fiscale",
        ],
        "competences": [
            "Enregistrer les opérations courantes en comptabilité",
            "Lire et analyser un bilan et compte de résultat",
            "Calculer les coûts et marges",
            "Gérer la TVA et les déclarations fiscales",
        ],
        "outils": ["Sage", "Ciel Compta", "QuickBooks", "EBP", "Excel"],
        "exercices_types": [
            "Saisie complète d'un mois d'opérations",
            "Établir un bilan et compte de résultat",
            "Calcul de coûts de revient",
            "Déclaration de TVA",
        ],
        "quiz_qa": [
            ("Principe de la partie double ?",
             "Toute opération est enregistrée simultanément au débit d'un compte et au crédit d'un autre. Total débit = Total crédit toujours."),
            ("Différence bilan et compte de résultat ?",
             "Bilan : photo du patrimoine à un instant T (actif/passif). Compte de résultat : film des opérations sur une période (produits - charges = résultat)."),
            ("Différence charge et immobilisation ?",
             "Charge : consommée dans l'exercice, impacte le résultat immédiatement. Immobilisation : utilisée sur plusieurs exercices, amortie progressivement."),
            ("Qu'est-ce que l'amortissement ?",
             "Constatation comptable de la perte de valeur d'une immobilisation dans le temps. Diminue l'actif et constitue une charge (dotation aux amortissements)."),
            ("Fonctionnement de la TVA ?",
             "TVA collectée (sur ventes) - TVA déductible (sur achats) = TVA à payer à l'État. L'entreprise est collecteur pour l'État."),
            ("Différence résultat net et cash flow ?",
             "Résultat : produits - charges (inclut charges non décaissées comme amortissements). Cash flow : entrées - sorties réelles de trésorerie."),
            ("Qu'est-ce que le FDR ?",
             "Fonds de Roulement = Capitaux permanents - Actif immobilisé. Mesure si les ressources stables financent les emplois stables. Doit être positif."),
            ("Qu'est-ce que le BFR ?",
             "Besoin en Fonds de Roulement = Actif circulant - Dettes circulantes. Financement du cycle d'exploitation. Plus le BFR est élevé, plus le besoin de trésorerie est important."),
            ("Qu'est-ce que l'EBE ?",
             "Excédent Brut d'Exploitation = performance opérationnelle brute avant amortissements, intérêts et impôts. Indicateur clé de la rentabilité opérationnelle."),
            ("Différence IS et IR pour une entreprise ?",
             "IS (Impôt sur les Sociétés) : SA, SAS, SARL. Taux 15% ou 25%. IR (Impôt sur le Revenu) : entreprises individuelles, SNC. Bénéfice imposé chez le dirigeant."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Plan comptable général, débit/crédit, premières écritures"),
            ("Jour 2", "Opérations courantes : achats, ventes, banque, caisse"),
            ("Jour 3", "TVA : collectée, déductible, déclaration, régimes"),
            ("Jour 4", "Bilan et compte de résultat : construction et analyse"),
            ("Jour 5", "Amortissements, provisions, régularisations de fin d'exercice"),
            ("Jour 6", "Comptabilité analytique, coûts, marges, tableaux de bord"),
            ("Jour 7", "Révision complète : liasse fiscale et analyse financière"),
        ],
    },

    "ressources humaines": {
        "domaine": "Management & RH",
        "icone": "👥",
        "description": "Gestion complète des ressources humaines : recrutement, formation, paie, droit du travail, GPEC et marque employeur.",
        "prerequis": "Aucun prérequis technique",
        "debouches": ["RH Généraliste", "Responsable Recrutement", "Chargé de Formation", "DRH"],
        "chapitres_titres": [
            "Recrutement : sourcing, entretien, onboarding",
            "Droit du travail : contrats, licenciement, conventions collectives",
            "Formation et développement des compétences (GPEC)",
            "Paie, avantages sociaux et marque employeur",
        ],
        "competences": [
            "Mener un processus de recrutement complet",
            "Appliquer le droit du travail",
            "Construire un plan de formation",
            "Gérer la paie et les avantages",
        ],
        "outils": ["SIRH (SAP, Workday)", "LinkedIn Recruiter", "ATS", "Silae/Sage Paie"],
        "exercices_types": [
            "Fiche de poste et grille d'entretien",
            "Rédiger un contrat de travail CDI",
            "Plan de développement des compétences",
            "Tableau de bord RH avec KPIs",
        ],
        "quiz_qa": [
            ("Différence CDI, CDD et intérim ?",
             "CDI : sans terme fixe, rupture formalisée. CDD : durée limitée (max 18 mois renouvelable une fois), cas limitatifs. Intérim : via agence, tâche précise et temporaire."),
            ("Qu'est-ce que la période d'essai ?",
             "Durée : CDI 2 mois (ouvriers), 3 mois (AM), 4 mois (cadres), renouvelable une fois. Permet à l'employeur et l'employé de tester la relation."),
            ("Différence licenciement économique et personnel ?",
             "Économique : suppressions de postes, difficultés économiques, mutations technologiques. Personnel : faute ou insuffisance professionnelle. Procédures différentes."),
            ("Qu'est-ce que le CSE ?",
             "Comité Social et Économique : instance représentative obligatoire dès 11 salariés. Remplace les DP, CE et CHSCT. Consulté sur les décisions importantes."),
            ("Qu'est-ce que le CPF ?",
             "Compte Personnel de Formation : droits à la formation de chaque salarié (500€/an, max 5000€). Utilisable pour certifications reconnues. Géré sur moncompteformation.fr."),
            ("Différence entretien annuel et professionnel ?",
             "Entretien annuel : évaluation de la performance (non obligatoire légalement). Entretien professionnel : tous les 2 ans (obligatoire), parle perspectives et formation."),
            ("Qu'est-ce que la GPEC ?",
             "Gestion Prévisionnelle des Emplois et Compétences : anticiper les besoins en compétences, adapter les effectifs, développer les talents. Obligatoire > 300 salariés."),
            ("Qu'est-ce que le taux d'absentéisme ?",
             "(Nb jours absents / Nb jours travaillés théoriques) × 100. Indicateur clé de santé sociale. Benchmark : 3-5% en France. Alert au-delà de 6%."),
            ("Qu'est-ce que la marque employeur ?",
             "Réputation de l'entreprise comme employeur : culture, valeurs, conditions de travail. Attire et fidélise les talents. Construite sur la réalité vécue en interne."),
            ("Composantes du salaire brut ?",
             "Salaire de base + primes + avantages en nature - cotisations sociales salariales = salaire net. Charges patronales s'ajoutent au coût employeur total."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Rôle RH, organisation, SIRH, indicateurs RH essentiels"),
            ("Jour 2", "Recrutement : sourcing, sélection, entretien, décision"),
            ("Jour 3", "Intégration, gestion des contrats, droit du travail"),
            ("Jour 4", "Formation : plan, financement, évaluation (Kirkpatrick)"),
            ("Jour 5", "Paie : éléments, déclarations, avantages sociaux"),
            ("Jour 6", "Relations sociales, gestion des conflits, discipline"),
            ("Jour 7", "Projet final : plan RH annuel complet d'une entreprise"),
        ],
    },

    # ════════════════════════════════
    # LANGUES
    # ════════════════════════════════
    "anglais": {
        "domaine": "Langues",
        "icone": "🇬🇧",
        "description": "Anglais professionnel et des affaires : communication écrite, orale, réunions, présentations, emails et negociations.",
        "prerequis": "Niveau A2-B1 minimum",
        "debouches": ["Tout professionnel international", "Préparation TOEIC/TOEFL/IELTS", "Travail à l'étranger"],
        "chapitres_titres": [
            "Business Communication : emails, rapports et présentations",
            "Meetings & Negotiations : phraseologie, argumentation",
            "Small Talk, networking et entretiens d'embauche en anglais",
            "TOEIC/TOEFL : stratégies d'examen et vocabulaire",
        ],
        "competences": [
            "Écrire des emails professionnels efficaces",
            "Participer et animer des réunions en anglais",
            "Négocier et présenter en anglais",
            "Atteindre le score TOEIC 785+",
        ],
        "outils": ["Anki (flashcards)", "Grammarly", "BBC Learning English", "ELSA Speak"],
        "exercices_types": [
            "Rédiger 5 types d'emails professionnels",
            "Simulation de réunion et négociation",
            "Présentation de 5 minutes chronométrée",
            "Tests TOEIC blancs",
        ],
        "quiz_qa": [
            ("Différence Present Perfect et Simple Past ?",
             "Simple Past : action terminée à un moment précis passé ('I met him yesterday'). Present Perfect : lien avec le présent, résultat actuel ('I have finished the report')."),
            ("How to start a formal email ?",
             "Dear Mr/Ms [Name], (known person) or Dear Sir/Madam (unknown). Avoid 'To Whom It May Concern' — too formal and outdated."),
            ("Expression pour interrompre poliment en réunion ?",
             "'Sorry to interrupt, but...' / 'If I may add...' / 'That's a good point, and I'd like to add...' / 'Can I just jump in here?'"),
            ("Différence 'make' et 'do' ?",
             "Make : créer, produire (make a decision, make money, make a mistake). Do : activités, tâches (do business, do research, do your job). Apprenez-les par paires."),
            ("Comment exprimer le désaccord poliment ?",
             "'I see your point, however...' / 'I'm not entirely sure about that...' / 'With all due respect...' / 'That's an interesting perspective, but...'"),
            ("Différence 'advise' et 'advice' ?",
             "Advise (verbe) : donner des conseils. Advice (nom, indénombrable) : conseil. 'I advise you to follow this advice.' Attention : pas de 'an advice'."),
            ("Abréviations business essentielles ?",
             "ASAP (as soon as possible), FYI (for your information), EOD (end of day), OOO (out of office), TBD (to be determined), CC (carbon copy), BCC (blind carbon copy)."),
            ("Comment structurer une présentation ?",
             "Tell them what you'll tell them → Tell them → Tell them what you told them. Opening hook, agenda, content (3 points max), summary, Q&A."),
            ("Passive voice : quand l'utiliser ?",
             "Quand l'agent est inconnu, évident ou moins important. Business writing : 'The report was submitted' (focus sur le rapport, pas qui l'a soumis)."),
            ("Score TOEIC : niveaux professionnels ?",
             "785+ : C1 (professionnel avancé). 945+ : C2 (maîtrise). 550+ : B2 (courant). La plupart des multinationales exigent 750-800 minimum."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Grammaire clé : tenses, modal verbs, conditionals"),
            ("Jour 2", "Business writing : emails, memos, rapports"),
            ("Jour 3", "Meetings : langage, phrases, prendre la parole"),
            ("Jour 4", "Présentations : structure, slides, delivery"),
            ("Jour 5", "Négociation, small talk, networking"),
            ("Jour 6", "TOEIC/TOEFL : stratégies Listening + Reading"),
            ("Jour 7", "Simulation entretien + test blanc TOEIC complet"),
        ],
    },

    "espagnol": {
        "domaine": "Langues",
        "icone": "🇪🇸",
        "description": "Espagnol professionnel et de communication quotidienne. Grammaire, vocabulaire business, culture hispanique.",
        "prerequis": "Niveau A1-A2 ou débutant complet",
        "debouches": ["Commerce international", "Tourisme", "Relations latinoaméricaines", "DELE"],
        "chapitres_titres": [
            "Bases : alphabet, phonétique, présent, verbes réguliers/irréguliers",
            "Communication quotidienne : se présenter, lieux, temps, famille",
            "Espagnol professionnel : réunions, emails, négociations",
            "Subjonctif, passé composé, culture hispanique et DELE",
        ],
        "competences": [
            "Communiquer en espagnol dans la vie quotidienne",
            "Écrire des emails et documents professionnels",
            "Comprendre les variantes latinoaméricaines",
            "Préparer le DELE B1/B2",
        ],
        "outils": ["Duolingo", "Babbel", "Anki", "Real Academia Española (RAE)"],
        "exercices_types": [
            "Dialogue : réunion d'affaires simulée",
            "Rédiger un email formel en espagnol",
            "Écoute et transcription d'un podcast espagnol",
            "Test DELE blanc",
        ],
        "quiz_qa": [
            ("Ser vs Estar ?",
             "Ser : caractéristiques permanentes (identité, origine, profession). Estar : états temporaires (humeur, localisation, état physique). 'Soy médico' vs 'Estoy cansado'."),
            ("Por vs Para ?",
             "Por : cause, échange, durée, moyen ('Gracias por tu ayuda'). Para : but, destination, destinataire, délai ('Este regalo es para ti')."),
            ("Conjuguer au présent de l'indicatif ?",
             "Verbes en -ar : -o, -as, -a, -amos, -áis, -an. En -er : -o, -es, -e, -emos, -éis, -en. En -ir : -o, -es, -e, -imos, -ís, -en."),
            ("Différence Pretérito Perfecto et Indefinido ?",
             "Perfecto (he comido) : passé récent, lié au présent, Espagne surtout. Indefinido (comí) : passé révolu, Latinoamérique en général."),
            ("Le subjonctif : quand l'utiliser ?",
             "Après des verbes de volonté (quiero que vengas), doute (dudo que sea), émotion (me alegra que estés), expressions impersonnelles (es importante que estudies)."),
            ("Formule de politesse pour un email ?",
             "Estimado/a Sr./Sra. [Apellido] (formel). Me dirijo a usted para... / En espera de su respuesta. / Atentamente, [nombre]."),
            ("Différence tuteo et voseo ?",
             "Tú : utilisé en Espagne et la plupart de l'Amérique Latine. Vos : utilisé en Argentine, Uruguay, Costa Rica. Conjugaisons différentes (vos tenés vs tú tienes)."),
            ("Les faux amis espagnol-français ?",
             "Embarazada (enceinte, pas embarrassée), Sensible (sensible ET raisonnable), Actual (actuel = ahora), Éxito (succès, pas exit), Constipado (rhume, pas constipé)."),
            ("Accents et ponctuation espagnole ?",
             "Accent sur voyelle accentuée (canción, árbol). ¡ et ¿ au début des exclamations/questions. Tilde sur á, é, í, ó, ú. Ñ (eñe) est une lettre à part entière."),
            ("Niveaux MCER et certifications ?",
             "A1-A2 (débutant), B1 (DELE B1, seuil), B2 (autonomie), C1-C2 (maîtrise). DELE certifié par Instituto Cervantes, valable à vie."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Phonétique, alphabet, présentations, verbes être/avoir"),
            ("Jour 2", "Présent indicatif, articles, nombres, salutations"),
            ("Jour 3", "Famille, maison, ville, ser/estar, adjectifs"),
            ("Jour 4", "Passé (pretérito), futur, por/para, vacances"),
            ("Jour 5", "Espagnol professionnel : réunions, emails, vocabulaire business"),
            ("Jour 6", "Subjonctif, impératif, expressions idiomatiques"),
            ("Jour 7", "Simulation DELE B1 + culture hispanique"),
        ],
    },

    # ════════════════════════════════
    # DESIGN & CRÉATIVITÉ
    # ════════════════════════════════
    "ux/ui design": {
        "domaine": "Design & Créativité",
        "icone": "🎨",
        "description": "Concevoir des interfaces intuitives et esthétiques. UX Research, wireframes, prototypage Figma, design system, tests utilisateurs.",
        "prerequis": "Curiosité créative et empathie",
        "debouches": ["UX Designer", "UI Designer", "Product Designer", "UX Researcher"],
        "chapitres_titres": [
            "Fondamentaux UX : recherche utilisateur, personas, user journey",
            "UI Design : principes visuels, typographie, couleurs, grilles",
            "Prototypage Figma : wireframes, maquettes haute fidélité, composants",
            "Tests utilisateurs, design system et handoff développement",
        ],
        "competences": [
            "Mener une recherche utilisateur",
            "Créer des maquettes dans Figma",
            "Construire un design system",
            "Tester et itérer sur des designs",
        ],
        "outils": ["Figma", "FigJam", "Maze", "Hotjar", "UsabilityHub", "Notion"],
        "exercices_types": [
            "Audit UX d'une application existante",
            "Wireframes low-fi d'une app mobile",
            "Maquette haute fidélité Figma",
            "Test utilisateur de 5 personnes",
        ],
        "quiz_qa": [
            ("Différence UX et UI ?",
             "UX (User Experience) : l'expérience globale, fonctionnalité, utilisabilité, recherche. UI (User Interface) : l'apparence visuelle, couleurs, typographie, composants. L'UI sert l'UX."),
            ("Qu'est-ce que le Design Thinking ?",
             "Processus en 5 étapes : Empathize → Define → Ideate → Prototype → Test. Centré sur l'utilisateur, itératif, favorise l'innovation."),
            ("Qu'est-ce qu'un wireframe ?",
             "Maquette basse fidélité qui structure le contenu et la navigation sans design visuel. Rapide à créer, facile à modifier. Valide la structure avant le design."),
            ("Règles des 8px (grille 8pt) ?",
             "Tous les espaces, tailles, marges sont multiples de 8. Assure la cohérence visuelle et simplifie le handoff aux développeurs."),
            ("Loi de Fitts ?",
             "Plus une cible est grande et proche, plus elle est facile à atteindre. Implication : boutons importants = grands et accessibles. Coin haut-gauche naturel."),
            ("Qu'est-ce qu'un design system ?",
             "Bibliothèque de composants réutilisables (boutons, formulaires, couleurs, typographie) avec règles d'utilisation. Garantit la cohérence, accélère le design et le dev."),
            ("Différence prototype lo-fi et hi-fi ?",
             "Lo-fi : rapide, papier ou wireframe, teste la structure et flux. Hi-fi : ressemble au produit final, teste visuels et interactions. Lo-fi d'abord, hi-fi ensuite."),
            ("Qu'est-ce que le WCAG ?",
             "Web Content Accessibility Guidelines : standards d'accessibilité web (contraste, taille texte, alternatives textuelles). Niveau AA = minimum légal dans beaucoup de pays."),
            ("Score de contraste minimum WCAG AA ?",
             "4.5:1 pour le texte normal. 3:1 pour le texte large (18pt+) et les éléments d'interface. Vérifiable avec des outils comme Figma Contrast ou WebAIM."),
            ("Qu'est-ce que le user testing modéré vs non-modéré ?",
             "Modéré : facilitateur présent, questions en direct, qualitatif riche. Non-modéré : utilisateur seul (Maze, UsabilityHub), scalable, quantitatif. Combiner les deux."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "UX Research : interviews, personas, user journey, empathy map"),
            ("Jour 2", "Architecture de l'information, card sorting, sitemap, flux"),
            ("Jour 3", "UI Design : couleurs, typographie, espacement, grilles"),
            ("Jour 4", "Figma : composants, auto-layout, variants, design system"),
            ("Jour 5", "Prototypage interactif Figma, micro-interactions, animations"),
            ("Jour 6", "Tests utilisateurs : planning, sessions, analyse, itération"),
            ("Jour 7", "Projet final : app mobile complète de A à Z"),
        ],
    },

    "graphic design": {
        "domaine": "Design & Créativité",
        "icone": "✏️",
        "description": "Design graphique : identité visuelle, typographie, mise en page, Adobe Creative Suite (Illustrator, Photoshop, InDesign).",
        "prerequis": "Sens esthétique, aucun prérequis logiciel",
        "debouches": ["Graphiste", "Directeur Artistique", "Motion Designer", "Illustrateur"],
        "chapitres_titres": [
            "Fondamentaux : théorie des couleurs, typographie, composition",
            "Adobe Illustrator : logo, vectoriel, identité visuelle",
            "Adobe Photoshop : retouche, montage, effets",
            "InDesign : mise en page, print, portfolio",
        ],
        "competences": [
            "Créer une identité visuelle complète",
            "Maîtriser Illustrator pour le vectoriel",
            "Retoucher des photos avec Photoshop",
            "Préparer des fichiers pour l'impression",
        ],
        "outils": ["Adobe Illustrator", "Adobe Photoshop", "Adobe InDesign", "Canva", "Figma"],
        "exercices_types": [
            "Créer un logo professionnel",
            "Charte graphique complète d'une marque",
            "Affiche événementielle",
            "Portfolio PDF InDesign",
        ],
        "quiz_qa": [
            ("Différence RGB et CMJN ?",
             "RGB : lumière (écrans), additif. CMJN (CMYK) : impression, soustractif. Toujours créer en CMJN pour l'impression. RGB pour le web/digital."),
            ("Qu'est-ce que le vectoriel ?",
             "Image mathématique (points, courbes, formes) infiniment redimensionnable sans perte de qualité. Format .ai, .svg, .eps. Illustrator = logiciel vectoriel."),
            ("Différence raster et vectoriel ?",
             "Raster (Photoshop) : pixels, haute résolution requise (300dpi print), agrandissement = flou. Vectoriel (Illustrator) : mathématique, scalable infini."),
            ("Règle des tiers ?",
             "Diviser l'image en grille 3×3. Placer les éléments clés aux intersections ou sur les lignes. Crée un équilibre visuel naturel et guide le regard."),
            ("Résolution minimum pour l'impression ?",
             "300 DPI (dots per inch) pour qualité professionnelle. 72-96 DPI pour l'écran. Toujours créer à la taille finale en 300 DPI pour l'impression."),
            ("Qu'est-ce que le kerning ?",
             "Ajustement de l'espace entre deux caractères spécifiques. Différent du tracking (espace uniforme sur tout le texte). Essentiel pour les logos et titres."),
            ("Formats d'export selon l'usage ?",
             "Web : .png (transparence), .jpg (photos), .svg (icônes vectorielles), .webp. Print : .pdf (impression), .eps, .ai. Social : spécifications selon plateforme."),
            ("Qu'est-ce que la règle de proximité Gestalt ?",
             "Les éléments proches sont perçus comme liés. Utiliser l'espace pour regrouper visuellement des informations liées et séparer les non-liées."),
            ("Qu'est-ce qu'un pantone ?",
             "Système de couleurs standardisé pour l'impression. Chaque couleur a un numéro unique (Pantone 186 C = rouge Coca-Cola). Garantit la fidélité des couleurs à l'impression."),
            ("Qu'est-ce que la typographie variable ?",
             "Police avec axes réglables (grasse, largeur, inclinaison) en un seul fichier. Plus flexible, réduit le nombre de fichiers, excellent pour le web responsive."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Théorie couleurs, typographie, composition, briefing client"),
            ("Jour 2", "Illustrator : interface, pen tool, formes, pathfinder"),
            ("Jour 3", "Illustrator avancé : logo design, identité visuelle, export"),
            ("Jour 4", "Photoshop : sélections, calques, retouche, masques"),
            ("Jour 5", "Photoshop : montage, effets spéciaux, maquettes"),
            ("Jour 6", "InDesign : mise en page, styles, préparation impression"),
            ("Jour 7", "Projet final : identité visuelle complète d'une marque"),
        ],
    },

    # ════════════════════════════════
    # SCIENCES & MATHÉMATIQUES
    # ════════════════════════════════
    "mathématiques": {
        "domaine": "Sciences",
        "icone": "🔢",
        "description": "Mathématiques appliquées : algèbre linéaire, analyse, statistiques, probabilités et mathématiques pour l'informatique.",
        "prerequis": "Lycée ou équivalent",
        "debouches": ["Data Scientist", "Ingénieur", "Enseignant", "Chercheur", "Analyste Quantitatif"],
        "chapitres_titres": [
            "Algèbre linéaire : vecteurs, matrices, déterminants, espaces vectoriels",
            "Analyse : fonctions, dérivées, intégrales, séries",
            "Statistiques et probabilités : distributions, tests, inférence",
            "Mathématiques pour l'IA : optimisation, calcul matriciel, Python",
        ],
        "competences": [
            "Manipuler les matrices et vecteurs",
            "Calculer des dérivées et intégrales",
            "Interpréter des statistiques et probabilités",
            "Appliquer les maths à l'apprentissage automatique",
        ],
        "outils": ["Python (NumPy, SciPy)", "Wolfram Alpha", "GeoGebra", "Jupyter Notebook"],
        "exercices_types": [
            "Résoudre un système d'équations linéaires",
            "Calculer gradient et optimisation d'une fonction",
            "Test d'hypothèse statistique",
            "Régression linéaire from scratch",
        ],
        "quiz_qa": [
            ("Qu'est-ce qu'une matrice transposée ?",
             "Matrice obtenue en échangeant lignes et colonnes. Si A est (m×n), A^T est (n×m). Propriété : (AB)^T = B^T × A^T."),
            ("Différence dérivée et intégrale ?",
             "Dérivée : taux de variation instantané (pente de la tangente). Intégrale : accumulation (aire sous la courbe). L'une est l'inverse de l'autre (théorème fondamental)."),
            ("Qu'est-ce qu'un vecteur propre ?",
             "Vecteur non nul v tel que Av = λv. λ est la valeur propre associée. Fondamental pour PCA, SVD, analyse spectrale des graphes."),
            ("Différence probabilité et statistique ?",
             "Probabilité : théorie du hasard, déductive (du modèle vers les données). Statistique : inférence, inductive (des données vers le modèle)."),
            ("Qu'est-ce que la loi normale ?",
             "Distribution en cloche, symétrique. Définie par μ (moyenne) et σ (écart-type). 68% dans ±1σ, 95% dans ±2σ. Fondamentale en statistiques."),
            ("Qu'est-ce que le gradient ?",
             "Vecteur des dérivées partielles d'une fonction multivariable. Pointe vers la direction de montée maximale. La descente de gradient minimise en allant dans -∇f."),
            ("Qu'est-ce que la décomposition SVD ?",
             "Singular Value Decomposition : A = UΣV^T. Décompose toute matrice. Utilisée pour PCA, réduction de dimension, systèmes de recommandation, compression d'image."),
            ("Différence corrélation et causalité ?",
             "Corrélation : deux variables varient ensemble (r entre -1 et 1). Causalité : l'une provoque l'autre. La corrélation n'implique pas la causalité."),
            ("Qu'est-ce que la p-value ?",
             "Probabilité d'observer un résultat au moins aussi extrême si H0 est vraie. Si p < 0.05, on rejette H0. Ne prouve pas H1, seulement que H0 est improbable."),
            ("Qu'est-ce que le produit scalaire ?",
             "a·b = |a||b|cos(θ). Mesure la similitude directionnelle. Si = 0 : vecteurs orthogonaux. Fondamental pour les réseaux de neurones et le calcul de similarité cosinus."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Algèbre linéaire : vecteurs, matrices, opérations, systèmes"),
            ("Jour 2", "Valeurs propres, décompositions (SVD, LU, QR)"),
            ("Jour 3", "Analyse : limites, dérivées, règles de différentiation"),
            ("Jour 4", "Intégrales, équations différentielles, séries"),
            ("Jour 5", "Probabilités : variables aléatoires, distributions, espérance"),
            ("Jour 6", "Statistiques : estimation, tests d'hypothèse, régression"),
            ("Jour 7", "Maths pour l'IA : optimisation, calcul matriciel avec NumPy"),
        ],
    },

    "statistiques": {
        "domaine": "Sciences & Data",
        "icone": "📉",
        "description": "Statistiques descriptives et inférentielles, probabilités, tests d'hypothèse, régression et analyse de données avec Python/R.",
        "prerequis": "Mathématiques lycée",
        "debouches": ["Data Analyst", "Biostatisticien", "Actuaire", "Chercheur", "Data Scientist"],
        "chapitres_titres": [
            "Statistiques descriptives : tendance centrale, dispersion, distributions",
            "Probabilités : lois, espérance, variance, théorèmes fondamentaux",
            "Inférence statistique : estimation, intervalles de confiance",
            "Tests d'hypothèse, ANOVA, régression et corrélation",
        ],
        "competences": [
            "Décrire et visualiser des données",
            "Calculer des probabilités et distributions",
            "Tester des hypothèses statistiques",
            "Implémenter des régressions",
        ],
        "outils": ["Python (NumPy, SciPy, Statsmodels)", "R", "SPSS", "Jupyter Notebook", "Matplotlib/Seaborn"],
        "exercices_types": [
            "Analyse exploratoire complète d'un dataset",
            "Tests t, chi-², ANOVA sur données réelles",
            "Régression linéaire multiple avec validation",
            "Dashboard statistique interactif",
        ],
        "quiz_qa": [
            ("Différence moyenne, médiane, mode ?",
             "Moyenne : somme/n (sensible aux outliers). Médiane : valeur centrale (robuste). Mode : valeur la plus fréquente. Choisir selon la distribution des données."),
            ("Qu'est-ce que l'écart-type ?",
             "Mesure de dispersion : racine carrée de la variance. Indique à quel point les valeurs s'écartent de la moyenne. σ² = variance, σ = écart-type."),
            ("Différence population et échantillon ?",
             "Population : ensemble complet. Échantillon : sous-ensemble représentatif. μ et σ pour la population, x̄ et s pour l'échantillon. Inférence : de l'échantillon → population."),
            ("Théorème central limite ?",
             "La distribution des moyennes d'échantillons tend vers une loi normale quand n est grand (≥30), quelle que soit la distribution de la population. Fondamental en statistique."),
            ("Qu'est-ce qu'un intervalle de confiance à 95% ?",
             "Intervalle construit de façon à contenir le paramètre vrai dans 95% des cas si on répétait l'échantillonnage. Pas la probabilité que μ soit dans cet intervalle spécifique."),
            ("Erreur de type I vs type II ?",
             "Type I (α) : rejeter H0 vraie (faux positif). Type II (β) : accepter H0 fausse (faux négatif). Puissance = 1-β. On choisit α (souvent 0.05) avant le test."),
            ("Qu'est-ce que le coefficient de corrélation de Pearson ?",
             "Mesure la relation linéaire entre deux variables. r entre -1 et +1. r=0 : pas de relation linéaire. r=1 : relation linéaire parfaite positive."),
            ("Différence paramétrique et non-paramétrique ?",
             "Paramétrique : suppose une distribution (normale). Test t, ANOVA. Non-paramétrique : sans hypothèse de distribution. Mann-Whitney, Kruskal-Wallis. Utiliser si hypothèses non vérifiées."),
            ("Qu'est-ce que le coefficient R² ?",
             "Proportion de variance de Y expliquée par le modèle. R²=0.8 : le modèle explique 80% de la variabilité. R²=1 : ajustement parfait. Jamais suffisant seul pour valider."),
            ("Qu'est-ce que la loi des grands nombres ?",
             "Quand n → ∞, la moyenne de l'échantillon converge vers la moyenne de la population. Justifie l'utilisation des moyennes comme estimateurs et la simulation Monte Carlo."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Statistiques descriptives, visualisation, distributions empiriques"),
            ("Jour 2", "Probabilités : lois discrètes et continues, espérance, variance"),
            ("Jour 3", "Loi normale, TCL, intervalles de confiance"),
            ("Jour 4", "Tests paramétriques : z-test, t-test, chi-², ANOVA"),
            ("Jour 5", "Tests non-paramétriques, taille d'effet, puissance statistique"),
            ("Jour 6", "Régression linéaire simple et multiple, validation du modèle"),
            ("Jour 7", "Projet final : analyse complète d'un dataset réel avec Python/R"),
        ],
    },

    "finance": {
        "domaine": "Finance & Économie",
        "icone": "💹",
        "description": "Finance d'entreprise et marchés financiers : évaluation, investissement, gestion de portefeuille, instruments financiers.",
        "prerequis": "Notions de comptabilité et mathématiques",
        "debouches": ["Analyste Financier", "Gestionnaire de Portefeuille", "Contrôleur Financier", "Banquier"],
        "chapitres_titres": [
            "Finance d'entreprise : bilan, ratios, diagnostic financier",
            "Valeur du temps et évaluation : VAN, TRI, payback",
            "Marchés financiers : actions, obligations, options, risque",
            "Gestion de portefeuille : CAPM, diversification, allocation",
        ],
        "competences": [
            "Analyser les états financiers d'une entreprise",
            "Évaluer des projets d'investissement",
            "Comprendre les marchés financiers",
            "Construire et gérer un portefeuille",
        ],
        "outils": ["Excel (fonctions financières)", "Bloomberg", "Python (yfinance)", "Reuters"],
        "exercices_types": [
            "Diagnostic financier complet d'une entreprise",
            "Business plan avec prévisions 3 ans",
            "Calcul VAN/TRI d'un projet d'investissement",
            "Construction et optimisation d'un portefeuille",
        ],
        "quiz_qa": [
            ("Qu'est-ce que la VAN ?",
             "Valeur Actuelle Nette : somme des flux de trésorerie actualisés - investissement initial. VAN > 0 : projet créateur de valeur. VAN = 0 : projet neutre."),
            ("Qu'est-ce que le TRI ?",
             "Taux de Rendement Interne : taux d'actualisation qui rend la VAN = 0. Comparer au coût du capital. Si TRI > WACC, projet rentable."),
            ("Différence actions et obligations ?",
             "Action : part de propriété, dividendes variables, risque élevé, potentiel illimité. Obligation : dette, coupon fixe, remboursement à terme, risque moindre."),
            ("Qu'est-ce que le WACC ?",
             "Weighted Average Cost of Capital : coût moyen pondéré du capital. Taux d'actualisation pour évaluer une entreprise. WACC = coût CP × % CP + coût dette × (1-IS) × % dette."),
            ("Qu'est-ce que le P/E ratio ?",
             "Price-to-Earnings : cours de l'action / bénéfice par action. Mesure combien le marché paye pour 1€ de bénéfice. Comparer au secteur. Élevé = croissance attendue."),
            ("Différence risque systématique et spécifique ?",
             "Systématique (marché) : non-diversifiable, mesuré par le bêta. Spécifique (idiosyncratique) : propre à l'entreprise, éliminable par diversification."),
            ("Qu'est-ce que le bêta ?",
             "Mesure la sensibilité d'un actif aux mouvements du marché. Bêta=1 : suit le marché. Bêta>1 : plus volatile. Bêta<1 : moins volatile. Bêta<0 : corrélation inverse."),
            ("Qu'est-ce que le ROE ?",
             "Return on Equity : résultat net / capitaux propres. Mesure la rentabilité pour les actionnaires. Décomposé par Dupont en : marge × rotation actifs × levier financier."),
            ("Différence value at risk et expected shortfall ?",
             "VaR : perte maximale avec probabilité donnée (95% ou 99%). Expected Shortfall : moyenne des pertes au-delà de la VaR. ES capture mieux les queues de distribution."),
            ("Qu'est-ce que la frontière efficiente ?",
             "Ensemble de portefeuilles offrant le rendement maximum pour un risque donné (Markowitz). Aucun portefeuille hors frontière n'est optimal. Base de la théorie moderne du portefeuille."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Analyse des états financiers, ratios, diagnostic"),
            ("Jour 2", "Valeur temps de l'argent, actualisation, capitalisation"),
            ("Jour 3", "Évaluation de projets : VAN, TRI, payback, analyse sensibilité"),
            ("Jour 4", "Marchés financiers : actions, obligations, dérivés"),
            ("Jour 5", "Risque et rentabilité : CAPM, bêta, coût du capital"),
            ("Jour 6", "Gestion de portefeuille : diversification, allocation, MPT"),
            ("Jour 7", "Projet final : valorisation complète d'une entreprise"),
        ],
    },

    "économie": {
        "domaine": "Sciences Sociales",
        "icone": "🌐",
        "description": "Économie micro et macroéconomique : marchés, offre/demande, politique monétaire et budgétaire, commerce international.",
        "prerequis": "Lycée ou culture générale",
        "debouches": ["Économiste", "Analyste Politique", "Consultant", "Journaliste Économique"],
        "chapitres_titres": [
            "Microéconomie : offre, demande, prix d'équilibre, élasticité",
            "Théorie des marchés : concurrence, monopole, oligopole",
            "Macroéconomie : PIB, inflation, chômage, cycles économiques",
            "Politique économique : monétaire, budgétaire, commerce international",
        ],
        "competences": [
            "Analyser les mécanismes de marché",
            "Comprendre les indicateurs macroéconomiques",
            "Interpréter les politiques économiques",
            "Lire et analyser les données économiques",
        ],
        "outils": ["FRED (Federal Reserve)", "Eurostat", "Banque Mondiale", "FMI", "Python pour économétrie"],
        "exercices_types": [
            "Analyse d'un marché (offre/demande/élasticité)",
            "Calcul et interprétation du PIB",
            "Analyse d'une politique monétaire",
            "Étude de cas : crise économique historique",
        ],
        "quiz_qa": [
            ("Loi de l'offre et de la demande ?",
             "Demande : quand prix ↑, quantité demandée ↓ (relation inverse). Offre : quand prix ↑, quantité offerte ↑. L'équilibre est l'intersection offre-demande."),
            ("Qu'est-ce que l'élasticité-prix ?",
             "Sensibilité de la demande aux variations de prix. E = %ΔQ / %ΔP. |E|>1 : élastique (luxe). |E|<1 : inélastique (nécessités, santé). |E|=1 : unitaire."),
            ("Différence PIB nominal et réel ?",
             "Nominal : valeur en prix courants. Réel : corrigé de l'inflation (prix constants). Comparer le PIB réel pour mesurer la vraie croissance économique."),
            ("Qu'est-ce que l'inflation ?",
             "Hausse généralisée et durable des prix. Mesurée par IPC. Causes : demande excess, coûts, monétaire. Cible BCE : ~2%. Hyperinflation : > 50%/mois."),
            ("Types de chômage ?",
             "Frictionnel : entre deux emplois (normal). Structurel : inadéquation compétences/emplois. Cyclique : dépression économique. Chômage naturel = frictionnel + structurel."),
            ("Qu'est-ce que la politique monétaire ?",
             "Action de la banque centrale sur la masse monétaire et les taux d'intérêt. Expansive (taux bas, QE) : stimule la croissance. Restrictive : combat l'inflation."),
            ("Différence politique budgétaire expansive et restrictive ?",
             "Expansive : hausse des dépenses publiques ou baisse impôts (creuse le déficit). Restrictive : austérité, réduction déficit. Multiplicateur de Keynes : impact amplifié sur le PIB."),
            ("Qu'est-ce que la parité de pouvoir d'achat ?",
             "Taux de change théorique qui égalise les prix d'un même panier de biens dans deux pays. Utile pour comparer le niveau de vie réel entre pays."),
            ("Qu'est-ce que l'avantage comparatif ?",
             "Théorie de Ricardo : chaque pays se spécialise dans ce qu'il produit relativement moins cher. Même sans avantage absolu, le libre-échange bénéficie à tous."),
            ("Différence Keynes et Friedman ?",
             "Keynes : intervention de l'État pour réguler les cycles, stimulus budgétaire. Friedman (monétariste) : rôle minimal de l'État, maîtrise de la masse monétaire prime."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Microéconomie : agents, marchés, offre, demande, équilibre"),
            ("Jour 2", "Élasticité, externalités, biens publics, défaillances de marché"),
            ("Jour 3", "Structures de marché : CPP, monopole, oligopole, concurrence monopolistique"),
            ("Jour 4", "Macroéconomie : PIB, inflation, chômage, croissance"),
            ("Jour 5", "Politique monétaire : banques centrales, taux, QE"),
            ("Jour 6", "Politique budgétaire, dette, commerce international"),
            ("Jour 7", "Projet final : analyse macroéconomique d'un pays ou d'une crise"),
        ],
    },

    "deep learning": {
        "domaine": "Intelligence Artificielle",
        "icone": "🧠",
        "description": "Réseaux de neurones profonds : CNN, RNN, Transformers, LLM. PyTorch, TensorFlow, vision artificielle et NLP.",
        "prerequis": "Machine Learning, Python, algèbre linéaire",
        "debouches": ["ML Engineer", "Research Scientist", "NLP Engineer", "Computer Vision Engineer"],
        "chapitres_titres": [
            "Réseaux de neurones : perceptron, rétropropagation, optimiseurs",
            "CNN pour la vision artificielle : convolutions, pooling, architectures",
            "RNN, LSTM et Transformers pour le NLP",
            "LLM, Fine-tuning, déploiement et MLOps",
        ],
        "competences": [
            "Implémenter des réseaux de neurones avec PyTorch",
            "Construire des modèles de vision et NLP",
            "Fine-tuner des LLM pré-entraînés",
            "Déployer des modèles en production",
        ],
        "outils": ["PyTorch", "TensorFlow/Keras", "Hugging Face", "CUDA", "MLflow", "FastAPI"],
        "exercices_types": [
            "Classification d'images avec CNN (CIFAR-10)",
            "Analyse de sentiment avec BERT fine-tuné",
            "Génération de texte avec GPT-2",
            "Pipeline MLOps complet",
        ],
        "quiz_qa": [
            ("Qu'est-ce que la rétropropagation ?",
             "Algorithme de calcul des gradients par la règle de la chaîne, de la sortie vers l'entrée. Permet d'ajuster les poids pour minimiser la loss."),
            ("Différence batch, mini-batch et stochastic gradient descent ?",
             "Batch GD : tous les exemples avant update (stable, lent). SGD : 1 exemple (bruité, rapide). Mini-batch : compromis (16-512 exemples). Mini-batch standard en pratique."),
            ("Qu'est-ce que le dropout ?",
             "Régularisation : désactiver aléatoirement p% de neurones pendant l'entraînement. Force le réseau à être robuste. Désactivé à l'inférence."),
            ("Différence CNN et RNN ?",
             "CNN : traite des grilles spatiales (images), convolutions locales, translation invariant. RNN : séquences temporelles, état caché, mémoire des étapes précédentes."),
            ("Qu'est-ce que l'attention (Transformer) ?",
             "Mécanisme qui pondère l'importance de chaque token par rapport aux autres. Attention(Q,K,V) = softmax(QK^T/√d)V. Permet de capturer les dépendances longue portée."),
            ("Différence LSTM et GRU ?",
             "LSTM : 3 portes (input, forget, output), état de cellule. GRU : 2 portes (reset, update), plus léger. Performance similaire, GRU plus rapide à entraîner."),
            ("Qu'est-ce que le transfer learning ?",
             "Réutiliser un modèle pré-entraîné sur une grande tâche. Fine-tuner sur une tâche spécifique avec peu de données. ImageNet pour la vision, BERT pour le texte."),
            ("Qu'est-ce que le batch normalization ?",
             "Normalise les activations dans chaque mini-batch. Accélère l'entraînement, permet des taux d'apprentissage plus élevés, réduit la sensibilité à l'initialisation."),
            ("Différence GPT et BERT ?",
             "GPT : auto-regressif, génère du texte de gauche à droite, non-bidirectionnel. BERT : bidirectionnel, masked language model, meilleur pour la compréhension/classification."),
            ("Qu'est-ce que la quantization ?",
             "Réduire la précision des poids (float32 → int8 ou 4-bit). Réduit la mémoire et accélère l'inférence avec peu de perte de qualité. Essentiel pour déployer des LLM localement."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Perceptron, réseau fully connected, fonctions d'activation, backprop"),
            ("Jour 2", "PyTorch : tenseurs, autograd, DataLoader, training loop"),
            ("Jour 3", "CNN : convolutions, pooling, ResNet, transfer learning vision"),
            ("Jour 4", "NLP : tokenization, embeddings, RNN, LSTM"),
            ("Jour 5", "Transformers, BERT, GPT, Hugging Face pipeline"),
            ("Jour 6", "Fine-tuning LLM, LoRA/QLoRA, évaluation, MLflow"),
            ("Jour 7", "Projet final : fine-tuner un modèle + API FastAPI + Docker"),
        ],
    },

    "data visualization": {
        "domaine": "Data & Analytics",
        "icone": "📊",
        "description": "Visualiser les données pour raconter des histoires et prendre de meilleures décisions. Power BI, Tableau, Python (Plotly, Seaborn).",
        "prerequis": "Excel ou SQL de base",
        "debouches": ["Data Analyst", "BI Analyst", "Business Analyst", "Data Journalist"],
        "chapitres_titres": [
            "Principes de visualisation : choix du bon graphique, storytelling",
            "Power BI : import, modélisation, DAX, tableaux de bord",
            "Python Plotly & Seaborn : graphiques interactifs et analytiques",
            "Tableau, Google Looker Studio et dashboards avancés",
        ],
        "competences": [
            "Choisir le bon type de visualisation",
            "Créer des tableaux de bord Power BI interactifs",
            "Coder des graphiques avec Plotly/Seaborn",
            "Raconter une histoire avec les données (data storytelling)",
        ],
        "outils": ["Power BI", "Tableau", "Plotly", "Seaborn", "Matplotlib", "Google Looker Studio"],
        "exercices_types": [
            "Dashboard ventes interactif Power BI",
            "Analyse exploratoire visuelle avec Seaborn",
            "Infographie de données avec Plotly",
            "Rapport analytique complet avec récit",
        ],
        "quiz_qa": [
            ("Quand utiliser un graphique en barres vs circulaire ?",
             "Barres : comparer des catégories (toujours préféré). Circulaire (pie/donut) : uniquement pour les proportions d'un tout, max 5-6 catégories. Jamais de 3D."),
            ("Différence graphique en barres groupées et empilées ?",
             "Groupées : comparer les sous-groupes entre catégories. Empilées : voir la composition ET comparer les totaux. Empilées 100% : proportions seulement."),
            ("Qu'est-ce que le data storytelling ?",
             "Combiner données, visualisations et récit pour communiquer des insights. Structure : contexte → tension → résolution. Le graphique illustre le message, pas l'inverse."),
            ("Quand utiliser un heatmap ?",
             "Visualiser une matrice de valeurs (corrélations, activité par heure/jour, performances). Couleurs encodent l'intensité. Excellent pour détecter des patterns."),
            ("Qu'est-ce que DAX dans Power BI ?",
             "Data Analysis Expressions : langage de formules Power BI. CALCULATE, SUM, FILTER, RELATED... Similaire à Excel mais pour les modèles de données tabulaires."),
            ("Différence graphique linéaire et barres pour les séries temporelles ?",
             "Ligne : tendance continue dans le temps (idéal). Barres : comparaison de volumes discrets à des périodes. Barres si quelques périodes, ligne si beaucoup."),
            ("Qu'est-ce qu'un scatter plot ?",
             "Nuage de points : visualise la relation entre deux variables quantitatives. Révèle corrélations, clusters, outliers. Ajouter une droite de régression si pertinent."),
            ("Règles du bon ratio données/encre (Tufte) ?",
             "Maximiser l'information, minimiser l'encre inutile. Supprimer les grilles inutiles, backgrounds colorés, effets 3D, légendes redondantes. Chaque pixel doit servir."),
            ("Qu'est-ce qu'un sparkline ?",
             "Mini-graphique inline dans un tableau ou dashboard. Montre la tendance sans axe. Idéal pour des tableaux avec beaucoup de KPIs. Popularisé par Tufte."),
            ("Différence tableau de bord opérationnel et stratégique ?",
             "Opérationnel : temps réel, granularité fine, pour les équipes terrain. Stratégique : agrégé, tendances, pour les décideurs. Fréquences de mise à jour différentes."),
        ],
        "plan_jours_texte": [
            ("Jour 1", "Principes de dataviz, choix du bon graphique, Tufte, biais visuels"),
            ("Jour 2", "Power BI : import, nettoyage, modélisation, relations"),
            ("Jour 3", "Power BI : DAX, mesures, KPIs, tableaux de bord interactifs"),
            ("Jour 4", "Python Matplotlib & Seaborn : graphiques analytiques"),
            ("Jour 5", "Python Plotly & Dash : graphiques interactifs, tableaux de bord web"),
            ("Jour 6", "Tableau / Looker Studio, data storytelling, présentation"),
            ("Jour 7", "Projet final : rapport analytique complet avec histoire de données"),
        ],
    },
}


def _resoudre_sujet(sl: str) -> str:
    """Résout le sujet vers une clé dans SUJETS_DATA ou DOMAINES_ETENDUS."""
    # 1. Chercher dans SUJETS_DATA (données complètes)
    if sl in SUJETS_DATA:
        return ("sujets", sl)
    # 2. Chercher dans DOMAINES_ETENDUS
    if sl in DOMAINES_ETENDUS:
        return ("domaines", sl)
    # 3. Alias
    for alias, cle in ALIAS.items():
        if alias in sl:
            if cle in SUJETS_DATA:
                return ("sujets", cle)
            if cle in DOMAINES_ETENDUS:
                return ("domaines", cle)
    # 4. Sous-chaîne
    for cle in SUJETS_DATA:
        if cle in sl:
            return ("sujets", cle)
    for cle in DOMAINES_ETENDUS:
        if cle in sl:
            return ("domaines", cle)
    return (None, None)


# ==============================================================================
# RESSOURCES
# ==============================================================================

def get_ressources(sujet: str) -> dict:
    try:
        from awesome_parser import get_resources_for
        r = get_resources_for(sujet)
        result = {cat: items[0]['url'] for cat, items in r.items() if items}
        if result:
            return result
    except Exception:
        pass
    return {k: v.format(sujet=sujet.replace(" ", "+")) for k, v in RESSOURCES_GENERIQUES.items()}


# ==============================================================================
# UTILITAIRES
# ==============================================================================

def lister_fichiers() -> list:
    if not DOSSIER_MODELE.exists():
        return []
    return [(f.name, f.stat().st_size / 1024 / 1024)
            for f in sorted(DOSSIER_MODELE.glob("*")) if f.is_file()]


@st.cache_data(show_spinner=False)
def charger_donnees_reelles() -> dict:
    index = {}
    for nom in ["training_data_new.json", "training_data.json"]:
        chemin = DOSSIER_PROCESSED / nom
        if not chemin.exists():
            continue
        try:
            with open(chemin, "r", encoding="utf-8") as f:
                data = json.load(f)
            exemples = data.get("train", data) if isinstance(data, dict) else data
            if not isinstance(exemples, list):
                continue
            for ex in exemples:
                source = ex.get("source", "")
                type_ex = ex.get("type", "")
                sujet = re.sub(r"^(formation_|exercices_|qcm_)", "", source)
                sujet = sujet.replace("_", " ").strip() or "general"
                index.setdefault(sujet, {}).setdefault(type_ex, []).append(ex)
            return index
        except Exception:
            continue
    return index


@st.cache_resource(show_spinner=False)
def charger_modele():
    """
    Charge le modèle checkpoint-5 - Version simplifiée et robuste
    """
    print("\n" + "="*60)
    print("🔄 CHARGEMENT DU MODÈLE")
    print("="*60)
    
    # Vérification basique du dossier
    if not DOSSIER_MODELE.exists():
        print(f"❌ Dossier introuvable: {DOSSIER_MODELE}")
        st.error(f"❌ Dossier modèle introuvable: {DOSSIER_MODELE}")
        return None, None
    
    print(f"📁 Dossier trouvé: {DOSSIER_MODELE}")
    
    try:
        # =====================================================================
        # 1. CHARGEMENT DU TOKENIZER (SIMPLIFIÉ)
        # =====================================================================
        print("\n🔄 Chargement du tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(str(DOSSIER_MODELE))
        
        # Configuration du pad_token
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            print("✅ pad_token configuré (utilise eos_token)")
        
        print(f"✅ Tokenizer chargé: {type(tokenizer).__name__}")
        
        # =====================================================================
        # 2. CHARGEMENT DU MODÈLE (SIMPLIFIÉ)
        # =====================================================================
        print("\n🔄 Chargement du modèle (peut prendre 2-3 minutes)...")
        
        # Chargement direct sans options complexes
        modele = AutoModelForCausalLM.from_pretrained(
            str(DOSSIER_MODELE)
        )
        
        # Mode évaluation
        modele.eval()
        
        print(f"\n✅ Modèle chargé avec succès!")
        print(f"   - Type: {type(modele).__name__}")
        print(f"   - Paramètres: {modele.num_parameters() / 1e6:.2f}M")
        
        return tokenizer, modele
        
    except Exception as e:
        print(f"\n❌ ERREUR: {type(e).__name__}")
        print(f"Message: {str(e)}")
        st.error(f"❌ Erreur: {type(e).__name__} - {str(e)[:100]}")
        return None, None

def generer_formation_ia(tokenizer, modele, sujet: str, niveau: str, temperature: float) -> str:
    prompt = (
        f"Génère un contenu de formation avancé sur {sujet} pour niveau {niveau}. "
        f"Inclus des concepts clés, exemples de code et conseils d'expert.\n\n"
        f"CONTENU {sujet.upper()} :\n"
    )
    try:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            outputs = modele.generate(
                **inputs, max_new_tokens=1024, temperature=temperature,
                do_sample=True, top_p=0.9, repetition_penalty=1.1,
                pad_token_id=tokenizer.pad_token_id, eos_token_id=tokenizer.eos_token_id,
            )
        full_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        return full_text[len(prompt):].strip() if full_text.startswith(prompt) else full_text
    except Exception:
        return ""


# ==============================================================================
# STYLES PDF COMMUNS
# ==============================================================================

def get_pdf_styles():
    styles = getSampleStyleSheet()
    s = {}
    s['titre_page'] = ParagraphStyle('TitrePage', parent=styles['Heading1'],
        fontSize=26, textColor=colors.HexColor('#1a1a2e'), alignment=TA_CENTER, spaceAfter=8)
    s['sous_titre'] = ParagraphStyle('SousTitre', parent=styles['Normal'],
        fontSize=13, textColor=colors.HexColor('#4a4a8a'), alignment=TA_CENTER, spaceAfter=4)
    s['badge'] = ParagraphStyle('Badge', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#666'), alignment=TA_CENTER, spaceAfter=20)
    s['chapitre'] = ParagraphStyle('Chapitre', parent=styles['Heading2'],
        fontSize=18, textColor=colors.HexColor('#1a1a2e'), spaceBefore=18, spaceAfter=8,
        backColor=colors.HexColor('#e8eaf6'), borderPadding=(8, 12, 8, 12))
    s['section'] = ParagraphStyle('Section', parent=styles['Heading3'],
        fontSize=13, textColor=colors.HexColor('#3949ab'), spaceBefore=12, spaceAfter=4)
    s['corps'] = ParagraphStyle('Corps', parent=styles['Normal'],
        fontSize=10, leading=16, spaceAfter=6)
    s['code'] = ParagraphStyle('Code', parent=styles['Code'],
        fontSize=8, fontName='Courier', leading=13,
        backColor=colors.HexColor('#1e1e2e'), textColor=colors.HexColor('#cdd6f4'),
        borderPadding=(8, 10, 8, 10), spaceAfter=8,
        borderWidth=0, leftIndent=0, rightIndent=0)
    s['exercice_titre'] = ParagraphStyle('ExerciceTitre', parent=styles['Normal'],
        fontSize=12, textColor=colors.HexColor('#e65100'), fontName='Helvetica-Bold',
        spaceBefore=10, spaceAfter=4)
    s['solution_titre'] = ParagraphStyle('SolutionTitre', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#2e7d32'), fontName='Helvetica-Bold', spaceAfter=4)
    s['erreur'] = ParagraphStyle('Erreur', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor('#b71c1c'),
        leftIndent=10, spaceAfter=3)
    s['quiz_q'] = ParagraphStyle('QuizQ', parent=styles['Normal'],
        fontSize=11, textColor=colors.HexColor('#1a237e'), fontName='Helvetica-Bold',
        spaceBefore=10, spaceAfter=3)
    s['quiz_r'] = ParagraphStyle('QuizR', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#37474f'),
        leftIndent=20, spaceAfter=6)
    s['plan_jour'] = ParagraphStyle('PlanJour', parent=styles['Normal'],
        fontSize=10, leading=16, spaceAfter=4)
    s['objectif'] = ParagraphStyle('Objectif', parent=styles['Normal'],
        fontSize=10, textColor=colors.HexColor('#1b5e20'),
        leftIndent=10, spaceAfter=3)
    s['footer'] = ParagraphStyle('Footer', parent=styles['Normal'],
        fontSize=8, textColor=colors.gray, alignment=TA_CENTER)
    return s


def ajouter_page_garde(story, sujet, niveau, duree, mode_label, s):
    story.append(Spacer(1, 3 * cm))
    story.append(Paragraph("SKILLFLOW FORMATION IA", s['sous_titre']))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(sujet.upper(), s['titre_page']))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(mode_label, s['sous_titre']))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(
        f"Niveau {niveau.capitalize()}  •  {duree} jours  •  {datetime.now().strftime('%d/%m/%Y')}",
        s['badge']))
    story.append(Spacer(1, 1 * cm))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#3949ab')))
    story.append(PageBreak())


def ajouter_footer(story, sujet, s):
    story.append(Spacer(1, 0.5 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.gray))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        f"Formation {sujet} — SkillFlow Formation IA — {datetime.now().strftime('%d/%m/%Y')}",
        s['footer']))


def code_to_pdf(code_text, s):
    """Convertit un bloc de code en paragraphe PDF."""
    safe = code_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    safe = safe.replace('\n', '<br/>').replace('    ', '&nbsp;&nbsp;&nbsp;&nbsp;')
    return Paragraph(safe, s['code'])


# ==============================================================================
# MODE 1 : COURS COMPLET
# ==============================================================================

def generer_pdf_cours_complet(sujet: str, niveau: str, duree: int, data: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    ajouter_page_garde(story, sujet, niveau, duree, "📖 COURS COMPLET", s)

    # Table des matières
    story.append(Paragraph("TABLE DES MATIÈRES", s['chapitre']))
    story.append(Spacer(1, 0.3 * cm))
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"Chapitre {i} — {ch['titre']}", s['plan_jour']))
        for j, (titre_sec, _, _) in enumerate(ch['sections'], 1):
            story.append(Paragraph(f"  {i}.{j}. {titre_sec}", s['corps']))
    story.append(PageBreak())

    # Chapitres
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"CHAPITRE {i} — {ch['titre']}", s['chapitre']))

        # Objectifs du chapitre
        story.append(Paragraph("🎯 Objectifs", s['section']))
        for obj in ch.get('objectifs', []):
            story.append(Paragraph(f"✓ {obj}", s['objectif']))
        story.append(Spacer(1, 0.3 * cm))

        # Concepts clés
        if ch.get('concepts_cles'):
            concepts = " • ".join(ch['concepts_cles'])
            story.append(Paragraph(f"🔑 Concepts clés : {concepts}", s['corps']))
            story.append(Spacer(1, 0.2 * cm))

        # Sections
        for j, (titre_sec, explication, code) in enumerate(ch['sections'], 1):
            story.append(Paragraph(f"{i}.{j} — {titre_sec}", s['section']))
            story.append(Paragraph(explication, s['corps']))
            story.append(Spacer(1, 0.2 * cm))
            story.append(code_to_pdf(code, s))
            story.append(Spacer(1, 0.3 * cm))

        # Erreurs fréquentes
        story.append(Paragraph("⚠️ Erreurs fréquentes à éviter", s['section']))
        for err in ch.get('erreurs', []):
            story.append(Paragraph(f"⚠ {err}", s['erreur']))
        story.append(Spacer(1, 0.3 * cm))
        story.append(PageBreak())

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_cours_complet(sujet: str, niveau: str, duree: int, data: dict) -> None:
    st.markdown(f"## 📖 Cours Complet — {sujet.upper()}")
    st.markdown(f"**Niveau :** {niveau} | **Durée :** {duree} jours | **{len(data['chapitres'])} chapitres**")
    st.markdown("---")

    for i, ch in enumerate(data['chapitres'], 1):
        with st.expander(f"📚 Chapitre {i} — {ch['titre']}", expanded=(i == 1)):
            # Objectifs
            st.markdown("**🎯 Objectifs du chapitre :**")
            for obj in ch.get('objectifs', []):
                st.markdown(f"  ✅ {obj}")

            if ch.get('concepts_cles'):
                st.markdown("**🔑 Concepts clés :** " + " · ".join(ch['concepts_cles']))

            st.markdown("---")
            for j, (titre_sec, explication, code) in enumerate(ch['sections'], 1):
                st.markdown(f"### {i}.{j} — {titre_sec}")
                st.markdown(explication)
                st.code(code, language="python")
                st.markdown("")

            st.markdown("**⚠️ Erreurs fréquentes :**")
            for err in ch.get('erreurs', []):
                st.warning(f"⚠ {err}")

    st.markdown("---")
    pdf = generer_pdf_cours_complet(sujet, niveau, duree, data)
    st.download_button(
        "📥 Télécharger le cours complet (PDF)",
        data=pdf,
        file_name=f"cours_{sujet.lower().replace(' ', '_')}.pdf",
        mime="application/pdf",
        type="primary",
    )


# ==============================================================================
# MODE 2 : EXERCICES SEULEMENT
# ==============================================================================

def generer_pdf_exercices(sujet: str, niveau: str, data: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    ajouter_page_garde(story, sujet, niveau, 0, "🏋️ CAHIER D'EXERCICES", s)

    # Compteur global
    num_ex = 0
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"CHAPITRE {i} — {ch['titre']}", s['chapitre']))
        story.append(Spacer(1, 0.3 * cm))

        for ex in ch.get('exercices', []):
            num_ex += 1
            # En-tête exercice
            diff_color = {
                'Débutant': '#2e7d32', 'Intermédiaire': '#e65100', 'Avancé': '#b71c1c', 'Expert': '#4a148c'
            }.get(ex.get('difficulte', ''), '#1a237e')

            data_header = [[
                f"Exercice {num_ex} — {ex['titre']}",
                ex.get('difficulte', ''),
                f"⏱ {ex.get('duree', '?')}"
            ]]
            tbl = Table(data_header, colWidths=[11*cm, 3*cm, 3*cm])
            tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#e8eaf6')),
                ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#3949ab')),
                ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.HexColor('#e8eaf6')]),
                ('TEXTCOLOR', (1, 0), (1, 0), colors.HexColor(diff_color)),
            ]))
            story.append(tbl)
            story.append(Spacer(1, 0.3 * cm))

            # Énoncé
            story.append(Paragraph("📋 Énoncé :", s['exercice_titre']))
            for ligne in ex['enonce'].split('\n'):
                if ligne.strip():
                    story.append(Paragraph(ligne.strip(), s['corps']))
            story.append(Spacer(1, 0.3 * cm))

            # Espace réponse (en-tête)
            story.append(Paragraph("📝 Votre solution :", s['solution_titre']))
            story.append(Spacer(1, 0.2 * cm))
            # Lignes vides pour écrire
            for _ in range(8):
                story.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor('#cccccc')))
                story.append(Spacer(1, 0.4 * cm))

            story.append(Spacer(1, 0.5 * cm))

        story.append(PageBreak())

    # Section corrigés (page séparée)
    story.append(Paragraph("CORRIGÉS DÉTAILLÉS", s['chapitre']))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#2e7d32')))
    story.append(Spacer(1, 0.5 * cm))

    num_ex = 0
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"Chapitre {i} — {ch['titre']}", s['section']))
        for ex in ch.get('exercices', []):
            num_ex += 1
            story.append(Paragraph(f"✅ Corrigé Exercice {num_ex} — {ex['titre']}", s['solution_titre']))
            story.append(code_to_pdf(ex['solution'], s))
            story.append(Spacer(1, 0.4 * cm))

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_exercices(sujet: str, niveau: str, data: dict) -> None:
    st.markdown(f"## 🏋️ Exercices — {sujet.upper()}")
    st.markdown(f"**Niveau :** {niveau} | **{sum(len(ch.get('exercices', [])) for ch in data['chapitres'])} exercices au total**")

    couleur_diff = {'Débutant': 'green', 'Intermédiaire': 'orange', 'Avancé': 'red', 'Expert': 'violet'}
    afficher_solutions = st.toggle("👁️ Afficher les solutions", value=False)

    num_ex = 0
    for i, ch in enumerate(data['chapitres'], 1):
        st.markdown(f"### 📚 Chapitre {i} — {ch['titre']}")
        for ex in ch.get('exercices', []):
            num_ex += 1
            diff = ex.get('difficulte', 'Débutant')
            couleur = couleur_diff.get(diff, 'blue')

            with st.container():
                col1, col2, col3 = st.columns([5, 1, 1])
                with col1:
                    st.markdown(f"**Exercice {num_ex} — {ex['titre']}**")
                with col2:
                    st.markdown(f":{couleur}[{diff}]")
                with col3:
                    st.markdown(f"⏱ {ex.get('duree', '?')}")

                st.markdown("**📋 Énoncé :**")
                for ligne in ex['enonce'].split('\n'):
                    if ligne.strip():
                        st.markdown(f"  {ligne}")

                if afficher_solutions:
                    with st.expander("✅ Voir la solution"):
                        st.code(ex['solution'], language="python")

                st.markdown("---")

    pdf = generer_pdf_exercices(sujet, niveau, data)
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "📥 Télécharger cahier d'exercices (PDF)",
            data=pdf,
            file_name=f"exercices_{sujet.lower().replace(' ', '_')}.pdf",
            mime="application/pdf",
            type="primary",
        )
    with col2:
        st.info(f"💡 Le PDF inclut les énoncés ET les corrigés dans des sections séparées")


# ==============================================================================
# MODE 3 : QUIZ
# ==============================================================================

def generer_pdf_quiz(sujet: str, niveau: str, data: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    ajouter_page_garde(story, sujet, niveau, 0, f"❓ QUIZ D'ÉVALUATION — {len(data['quiz'])} QUESTIONS", s)

    # Questions (sans réponses)
    story.append(Paragraph("QUESTIONS", s['chapitre']))
    story.append(Paragraph(
        f"Répondez à toutes les questions sans regarder le corrigé. Score minimum : 8/{len(data['quiz'])}",
        s['corps']))
    story.append(Spacer(1, 0.3 * cm))

    for k, (question, _) in enumerate(data['quiz'], 1):
        story.append(Paragraph(f"Q{k}. {question}", s['quiz_q']))
        for _ in range(3):
            story.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 0.35 * cm))
        story.append(Spacer(1, 0.2 * cm))

    story.append(PageBreak())

    # Corrigé
    story.append(Paragraph("CORRIGÉ DÉTAILLÉ", s['chapitre']))
    story.append(Spacer(1, 0.3 * cm))

    for k, (question, reponse) in enumerate(data['quiz'], 1):
        story.append(Paragraph(f"Q{k}. {question}", s['quiz_q']))
        story.append(Paragraph(f"✅ {reponse}", s['quiz_r']))
        story.append(HRFlowable(width="60%", thickness=0.3, color=colors.HexColor('#e0e0e0')))
        story.append(Spacer(1, 0.2 * cm))

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_quiz(sujet: str, niveau: str, data: dict) -> None:
    st.markdown(f"## ❓ Quiz — {sujet.upper()}")
    st.markdown(f"**{len(data['quiz'])} questions** | Score minimum requis : **8/{len(data['quiz'])}**")

    mode_quiz = st.radio("Mode :", ["📝 Révision (questions + réponses)", "🎯 Évaluation (questions seulement)"],
                          horizontal=True)

    score = 0
    if mode_quiz.startswith("🎯"):
        st.info("Répondez à chaque question mentalement, puis révélez la réponse.")

    for k, (question, reponse) in enumerate(data['quiz'], 1):
        with st.container():
            st.markdown(f"**Q{k}. {question}**")
            if mode_quiz.startswith("📝"):
                st.success(f"✅ {reponse}")
            else:
                if st.button(f"Révéler réponse Q{k}", key=f"quiz_{k}"):
                    st.success(f"✅ {reponse}")
            st.markdown("---")

    pdf = generer_pdf_quiz(sujet, niveau, data)
    st.download_button(
        "📥 Télécharger le quiz (PDF)",
        data=pdf,
        file_name=f"quiz_{sujet.lower().replace(' ', '_')}.pdf",
        mime="application/pdf",
        type="primary",
    )


# ==============================================================================
# MODE 4 : PLAN DÉTAILLÉ
# ==============================================================================

def generer_pdf_plan(sujet: str, niveau: str, duree: int, data: dict, ressources: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    ajouter_page_garde(story, sujet, niveau, duree, "🗓️ PLAN DE FORMATION DÉTAILLÉ", s)

    # Vue d'ensemble
    story.append(Paragraph("VUE D'ENSEMBLE", s['chapitre']))
    story.append(Paragraph(data.get('description', ''), s['corps']))
    story.append(Spacer(1, 0.3 * cm))

    # Stats
    nb_exercices = sum(len(ch.get('exercices', [])) for ch in data['chapitres'])
    data_stats = [
        ["📚 Chapitres", "🏋️ Exercices", "❓ Quiz", "📅 Durée"],
        [str(len(data['chapitres'])), str(nb_exercices), str(len(data.get('quiz', []))), f"{duree} jours"]
    ]
    tbl = Table(data_stats, colWidths=[4*cm, 4*cm, 4*cm, 4*cm])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#e8eaf6')),
        ('BOX', (0, 0), (-1, -1), 2, colors.HexColor('#3949ab')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#9fa8da')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.5 * cm))

    # Planning jour par jour
    story.append(Paragraph("PLANNING JOUR PAR JOUR", s['chapitre']))
    plan = data.get('plan_jours', [])
    data_plan = [["Jour", "Thème principal", "Compétences acquises"]]
    for jour_data in plan:
        if isinstance(jour_data, tuple) and len(jour_data) >= 3:
            jour, theme, competences = jour_data[0], jour_data[1], " | ".join(jour_data[2])
        elif isinstance(jour_data, tuple) and len(jour_data) == 2:
            jour, theme, competences = jour_data[0], jour_data[1], ""
        else:
            jour, theme, competences = str(jour_data), "", ""
        data_plan.append([jour, theme, competences])

    tbl_plan = Table(data_plan, colWidths=[2.5*cm, 7*cm, 6*cm])
    tbl_plan.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3949ab')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4ff')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#9fa8da')),
        ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#3949ab')),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('WORDWRAP', (1, 1), (-1, -1), True),
    ]))
    story.append(tbl_plan)
    story.append(Spacer(1, 0.5 * cm))
    story.append(PageBreak())

    # Plan détaillé par chapitre
    story.append(Paragraph("CONTENU DÉTAILLÉ PAR CHAPITRE", s['chapitre']))
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"Chapitre {i} — {ch['titre']}", s['section']))

        # Objectifs
        for obj in ch.get('objectifs', []):
            story.append(Paragraph(f"→ {obj}", s['objectif']))

        # Sections couvertes
        story.append(Paragraph("Sections couvertes :", s['corps']))
        for j, (titre_sec, _, _) in enumerate(ch['sections'], 1):
            story.append(Paragraph(f"  {i}.{j}. {titre_sec}", s['corps']))

        # Exercices listés
        nb_ex_ch = len(ch.get('exercices', []))
        if nb_ex_ch:
            story.append(Paragraph(f"Exercices ({nb_ex_ch}) :", s['corps']))
            for ex in ch['exercices']:
                story.append(Paragraph(
                    f"  • [{ex.get('difficulte', '')} — {ex.get('duree', '')}] {ex['titre']}",
                    s['corps']))

        story.append(Spacer(1, 0.3 * cm))

    # Ressources
    story.append(PageBreak())
    story.append(Paragraph("RESSOURCES RECOMMANDÉES", s['chapitre']))
    data_res = [["Type", "Lien"]]
    for k, v in ressources.items():
        data_res.append([k.capitalize(), v])

    tbl_res = Table(data_res, colWidths=[4*cm, 12*cm])
    tbl_res.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4ff')]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
        ('BOX', (0, 0), (-1, -1), 1.5, colors.HexColor('#3949ab')),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('WORDWRAP', (1, 1), (1, -1), True),
    ]))
    story.append(tbl_res)

    # Checklist
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph("CHECKLIST DE PROGRESSION", s['chapitre']))
    for i, ch in enumerate(data['chapitres'], 1):
        story.append(Paragraph(f"☐ Chapitre {i} : {ch['titre']}", s['plan_jour']))
    story.append(Paragraph("☐ Tous les exercices complétés", s['plan_jour']))
    story.append(Paragraph(f"☐ Quiz réussi (8/{len(data.get('quiz', []))} minimum)", s['plan_jour']))
    story.append(Paragraph("☐ Projet final terminé et documenté", s['plan_jour']))

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_plan(sujet: str, niveau: str, duree: int, data: dict, ressources: dict) -> None:
    st.markdown(f"## 🗓️ Plan Détaillé — {sujet.upper()}")
    st.markdown(f"**Niveau :** {niveau} | **Durée :** {duree} jours")

    # Stats
    nb_exercices = sum(len(ch.get('exercices', [])) for ch in data['chapitres'])
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📚 Chapitres", len(data['chapitres']))
    col2.metric("🏋️ Exercices", nb_exercices)
    col3.metric("❓ Quiz", len(data.get('quiz', [])))
    col4.metric("📅 Durée", f"{duree} j")

    st.markdown("---")
    st.markdown("### 📅 Planning Jour par Jour")
    for jour_data in data.get('plan_jours', []):
        if isinstance(jour_data, tuple) and len(jour_data) >= 3:
            jour, theme, competences = jour_data[0], jour_data[1], jour_data[2]
        elif isinstance(jour_data, tuple) and len(jour_data) == 2:
            jour, theme, competences = jour_data[0], jour_data[1], []
        else:
            continue
        with st.container():
            col1, col2 = st.columns([1, 4])
            with col1:
                st.markdown(f"**{jour}**")
            with col2:
                st.markdown(f"**{theme}**")
                if competences:
                    st.markdown(" · ".join([f"`{c}`" for c in competences]))
        st.markdown("---")

    st.markdown("### 📚 Contenu par Chapitre")
    for i, ch in enumerate(data['chapitres'], 1):
        with st.expander(f"Chapitre {i} — {ch['titre']}"):
            st.markdown("**Objectifs :**")
            for obj in ch.get('objectifs', []):
                st.markdown(f"  ✅ {obj}")
            st.markdown("**Sections :**")
            for j, (titre_sec, _, _) in enumerate(ch['sections'], 1):
                st.markdown(f"  {i}.{j}. {titre_sec}")
            st.markdown(f"**Exercices ({len(ch.get('exercices', []))}) :**")
            for ex in ch.get('exercices', []):
                st.markdown(f"  • [{ex.get('difficulte', '')} — {ex.get('duree', '')}] {ex['titre']}")

    st.markdown("---")
    st.markdown("### 🔗 Ressources Recommandées")
    cols = st.columns(3)
    for idx, (k, v) in enumerate(ressources.items()):
        with cols[idx % 3]:
            st.markdown(f"**{k.capitalize()}**")
            st.markdown(f"[🔗 Accéder]({v})")

    st.markdown("---")
    pdf = generer_pdf_plan(sujet, niveau, duree, data, ressources)
    st.download_button(
        "📥 Télécharger le plan (PDF)",
        data=pdf,
        file_name=f"plan_{sujet.lower().replace(' ', '_')}.pdf",
        mime="application/pdf",
        type="primary",
    )


# ==============================================================================
# MODE 5 : PDFs PAR CHAPITRE
# ==============================================================================

def generer_pdf_chapitre(sujet: str, niveau: str, num: int, ch: dict) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    s = get_pdf_styles()
    story = []

    # Page de garde du chapitre
    story.append(Spacer(1, 2 * cm))
    story.append(Paragraph(sujet.upper(), s['sous_titre']))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(f"CHAPITRE {num}", s['titre_page']))
    story.append(Paragraph(ch['titre'], s['sous_titre']))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(f"Niveau {niveau.capitalize()}  •  {datetime.now().strftime('%d/%m/%Y')}", s['badge']))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#3949ab')))
    story.append(Spacer(1, 0.5 * cm))

    # Objectifs
    if ch.get('objectifs'):
        story.append(Paragraph("🎯 Objectifs du chapitre", s['section']))
        for obj in ch['objectifs']:
            story.append(Paragraph(f"✓ {obj}", s['objectif']))
        story.append(Spacer(1, 0.3 * cm))

    # Concepts clés
    if ch.get('concepts_cles'):
        story.append(Paragraph("🔑 Concepts clés : " + " • ".join(ch['concepts_cles']), s['corps']))
        story.append(Spacer(1, 0.2 * cm))

    story.append(PageBreak())

    # Contenu du cours
    story.append(Paragraph("COURS", s['chapitre']))
    for j, (titre_sec, explication, code) in enumerate(ch['sections'], 1):
        story.append(Paragraph(f"{num}.{j} — {titre_sec}", s['section']))
        story.append(Paragraph(explication, s['corps']))
        story.append(Spacer(1, 0.2 * cm))
        story.append(code_to_pdf(code, s))
        story.append(Spacer(1, 0.3 * cm))

    story.append(PageBreak())

    # Exercices du chapitre
    story.append(Paragraph("EXERCICES", s['chapitre']))
    for idx, ex in enumerate(ch.get('exercices', []), 1):
        story.append(Paragraph(f"Exercice {idx} — {ex['titre']}", s['exercice_titre']))
        story.append(Paragraph(f"Difficulté : {ex.get('difficulte', '')} | Durée : {ex.get('duree', '')}", s['corps']))
        story.append(Spacer(1, 0.2 * cm))
        story.append(Paragraph("📋 Énoncé :", s['corps']))
        for ligne in ex['enonce'].split('\n'):
            if ligne.strip():
                story.append(Paragraph(ligne, s['corps']))
        story.append(Spacer(1, 0.3 * cm))
        # Espace réponse
        for _ in range(6):
            story.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor('#cccccc')))
            story.append(Spacer(1, 0.35 * cm))
        story.append(Spacer(1, 0.3 * cm))

    # Corrigés
    story.append(PageBreak())
    story.append(Paragraph("CORRIGÉS", s['chapitre']))
    for idx, ex in enumerate(ch.get('exercices', []), 1):
        story.append(Paragraph(f"✅ Corrigé {idx} — {ex['titre']}", s['solution_titre']))
        story.append(code_to_pdf(ex['solution'], s))
        story.append(Spacer(1, 0.3 * cm))

    # Erreurs fréquentes
    story.append(PageBreak())
    story.append(Paragraph("⚠️ ERREURS FRÉQUENTES", s['chapitre']))
    for err in ch.get('erreurs', []):
        story.append(Paragraph(f"• {err}", s['erreur']))

    ajouter_footer(story, sujet, s)
    doc.build(story)
    buffer.seek(0)
    return buffer


def afficher_chapitres_pdf(sujet: str, niveau: str, duree: int, data: dict) -> None:
    st.markdown(f"## 📚 PDFs par Chapitre — {sujet.upper()}")
    st.markdown(f"**{len(data['chapitres'])} chapitres** — Un PDF complet par chapitre avec cours, exercices et corrigés")
    st.markdown("---")

    st.info(
        f"💡 Cette formation est décomposée en **{len(data['chapitres'])} modules indépendants**. "
        f"Chaque PDF contient : le cours complet, les exercices pratiques et les corrigés détaillés."
    )

    # Aperçu de tous les chapitres
    st.markdown("### 📋 Aperçu des chapitres")
    for i, ch in enumerate(data['chapitres'], 1):
        nb_ex = len(ch.get('exercices', []))
        nb_sec = len(ch['sections'])
        with st.expander(f"Chapitre {i} — {ch['titre']}  |  {nb_sec} sections  |  {nb_ex} exercices"):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**🎯 Objectifs :**")
                for obj in ch.get('objectifs', []):
                    st.markdown(f"  ✅ {obj}")
            with col2:
                st.markdown("**🔑 Concepts couverts :**")
                for c in ch.get('concepts_cles', []):
                    st.markdown(f"  • `{c}`")

    st.markdown("---")

    # Téléchargements individuels
    st.markdown("### 📥 Télécharger chaque chapitre")
    cols = st.columns(min(len(data['chapitres']), 2))
    for i, ch in enumerate(data['chapitres'], 1):
        with cols[(i-1) % 2]:
            nb_ex = len(ch.get('exercices', []))
            st.markdown(f"**Chapitre {i}** — {ch['titre']}")
            st.markdown(f"*{len(ch['sections'])} sections · {nb_ex} exercices*")

            if st.button(f"🔄 Générer Chapitre {i}", key=f"gen_ch_{i}"):
                with st.spinner(f"Génération du chapitre {i}..."):
                    pdf_ch = generer_pdf_chapitre(sujet, niveau, i, ch)
                st.download_button(
                    f"📥 Télécharger Chapitre {i} (PDF)",
                    data=pdf_ch,
                    file_name=f"{sujet.lower().replace(' ', '_')}_chapitre{i}.pdf",
                    mime="application/pdf",
                    key=f"dl_ch_{i}",
                )
            st.markdown("---")

    # Générer tous les chapitres
    st.markdown("### 📦 Générer tous les chapitres")
    if st.button("🚀 Générer tous les PDFs en une fois", type="primary"):
        progress = st.progress(0)
        pdfs = []
        for i, ch in enumerate(data['chapitres'], 1):
            progress.progress(i / len(data['chapitres']))
            pdf_ch = generer_pdf_chapitre(sujet, niveau, i, ch)
            pdfs.append((f"{sujet.lower().replace(' ', '_')}_chapitre{i}_{ch['titre'][:20].replace(' ', '_')}.pdf",
                         pdf_ch.getvalue()))
        progress.empty()

        # Créer un ZIP
        import zipfile
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            for nom, contenu in pdfs:
                zf.writestr(nom, contenu)
        zip_buffer.seek(0)

        st.success(f"✅ {len(data['chapitres'])} PDFs générés !")
        st.download_button(
            f"📦 Télécharger tous les chapitres ({len(data['chapitres'])} PDFs zippés)",
            data=zip_buffer,
            file_name=f"formation_{sujet.lower().replace(' ', '_')}_chapitres.zip",
            mime="application/zip",
            type="primary",
        )


# ==============================================================================
# CONTENU GÉNÉRIQUE (pour sujets non répertoriés)
# ==============================================================================

def construire_data_depuis_domaine(sujet: str, niveau: str, duree: int, d: dict) -> dict:
    """
    Convertit une entrée DOMAINES_ETENDUS en structure identique à SUJETS_DATA.
    Génère 4 chapitres complets avec exercices, erreurs, objectifs, quiz et plan.
    """
    chapitres = []
    for idx_ch, titre_ch in enumerate(d["chapitres_titres"]):
        competence_ch = d["competences"][idx_ch] if idx_ch < len(d["competences"]) else ""
        outil_ch = d["outils"][idx_ch] if idx_ch < len(d["outils"]) else d["outils"][0] if d["outils"] else sujet
        exercice_ch = d["exercices_types"][idx_ch] if idx_ch < len(d["exercices_types"]) else f"Exercice pratique {idx_ch+1}"

        ch = {
            "titre": titre_ch,
            "sections": [
                (f"Introduction : {titre_ch}",
                 f"Ce chapitre couvre : {titre_ch}. Compétence visée : {competence_ch}. "
                 f"Domaine : {d['domaine']}. Prérequis : {d['prerequis']}. "
                 f"Débouchés : {', '.join(d['debouches'][:2])}.",
                 f"# {sujet} — {titre_ch}\n"
                 f"# Outil principal : {outil_ch}\n"
                 f"# Objectif : {competence_ch}\n\n"
                 f"# Installation\n# pip install {outil_ch.lower().replace(' ', '-').replace('/', '-')}\n\n"
                 f"# Exemple de base\nprint('Démarrage : {titre_ch}')"),
                (f"Concepts clés et bonnes pratiques",
                 f"Les concepts essentiels de ce chapitre incluent les fondamentaux de {titre_ch.lower()}, "
                 f"les patterns recommandés et les erreurs à éviter dans le domaine {d['domaine']}.",
                 f"# Concepts clés — {titre_ch}\n"
                 f"# 1. Comprendre la théorie fondamentale\n"
                 f"# 2. Appliquer les bonnes pratiques du domaine\n"
                 f"# 3. Éviter les pièges classiques\n"
                 f"# 4. Pratiquer avec des exemples réels\n\n"
                 f"# Ressources : {', '.join(d['outils'][:3])}"),
            ],
            "exercices": [
                {
                    "titre": exercice_ch,
                    "difficulte": "Débutant" if idx_ch == 0 else ("Intermédiaire" if idx_ch == 1 else "Avancé"),
                    "duree": "45 min" if idx_ch == 0 else ("90 min" if idx_ch == 1 else "2h"),
                    "enonce": (
                        f"Réalisez l'exercice suivant sur {titre_ch} :\n"
                        f"1. Préparer votre environnement ({outil_ch})\n"
                        f"2. Implémenter la fonctionnalité principale\n"
                        f"3. Tester avec différents cas d'usage\n"
                        f"4. Documenter votre code\n"
                        f"Objectif : {competence_ch}"
                    ),
                    "solution": (
                        f"# Solution — {exercice_ch}\n"
                        f"# Étape 1 : Setup {outil_ch}\n"
                        f"# Étape 2 : Implémentation\n"
                        f"# Voir la documentation officielle de {outil_ch} pour les détails\n\n"
                        f"# Concepts appliqués :\n"
                        f"# - {competence_ch}\n"
                        f"# - Bonnes pratiques {d['domaine']}\n"
                        f"# - Tests et validation"
                    ),
                },
            ],
            "erreurs": [
                f"Ne pas lire la documentation de {outil_ch} avant de commencer → perte de temps",
                f"Sauter les fondamentaux de {titre_ch.lower()} → bases fragiles",
                f"Ne pas pratiquer régulièrement → oubli rapide des concepts",
            ],
            "objectifs": [
                competence_ch,
                f"Maîtriser les outils : {outil_ch}",
                f"Appliquer les bonnes pratiques de {d['domaine']}",
            ],
            "concepts_cles": [outil_ch] + [o for o in d["outils"][1:4] if o != outil_ch],
        }
        chapitres.append(ch)

    plan_jours = []
    for j_data in d.get("plan_jours_texte", []):
        if isinstance(j_data, tuple) and len(j_data) >= 2:
            plan_jours.append((j_data[0], j_data[1], []))
        else:
            plan_jours.append(("Jour", str(j_data), []))

    quiz_raw = d.get("quiz_qa", [])
    quiz = [(q, r) for q, r in quiz_raw]

    return {
        "titre": f"{sujet.upper()} — {d['titre' if 'titre' in d else 'domaine']}",
        "description": d["description"],
        "chapitres": chapitres,
        "quiz": quiz,
        "plan_jours": plan_jours[:min(len(plan_jours), duree)],
    }


def generer_data_generique(sujet: str, niveau: str, duree: int) -> dict:
    """Génère une structure de données pour tout sujet non répertorié."""
    chapitres = [
        {
            "titre": f"Installation et Fondamentaux de {sujet}",
            "sections": [
                (f"Introduction à {sujet}",
                 f"{sujet} est un outil/langage/framework largement utilisé dans l'industrie. "
                 f"Cette formation niveau {niveau} vous guide de l'installation jusqu'aux projets professionnels.",
                 f"# Installation de {sujet}\n# Vérifier l'installation\n# Créer votre premier projet\n# Hello World !"),
                ("Structure et architecture",
                 f"Comprendre la structure d'un projet {sujet} est essentiel avant d'écrire du code.",
                 f"# Structure recommandée\n# projet/\n#   src/       ← code source\n#   tests/     ← tests\n#   docs/      ← documentation\n#   README.md"),
            ],
            "exercices": [
                {"titre": f"Premier programme {sujet}", "difficulte": "Débutant", "duree": "30 min",
                 "enonce": f"Installer {sujet}, configurer l'environnement et créer un programme 'Hello World' fonctionnel.",
                 "solution": f"# Solution : suivre la documentation officielle de {sujet}\n# Étape 1 : Installation\n# Étape 2 : Configuration\n# Étape 3 : Premier programme"},
            ],
            "erreurs": [f"Ne pas vérifier l'installation → erreurs en cascade",
                        f"Ignorer les messages d'erreur → problèmes difficiles à déboguer"],
            "objectifs": [f"Installer et configurer {sujet}", f"Comprendre l'architecture de base"],
            "concepts_cles": ["installation", "configuration", "structure", "premier projet"],
        },
        {
            "titre": f"Concepts Fondamentaux de {sujet}",
            "sections": [
                ("Syntaxe et types de base",
                 f"Les bases de {sujet} : syntaxe, types de données, structures de contrôle.",
                 f"# Types de base en {sujet}\n# Structures de contrôle\n# Fonctions et modules"),
                ("Structures de données",
                 f"Les structures de données natives de {sujet} et leurs opérations principales.",
                 f"# Collections : listes, maps, sets\n# Opérations : ajout, suppression, recherche, tri"),
            ],
            "exercices": [
                {"titre": "Manipulation des structures de données", "difficulte": "Débutant", "duree": "45 min",
                 "enonce": f"Créer un programme qui utilise les principales structures de données de {sujet}.",
                 "solution": f"# Utiliser les structures natives de {sujet}\n# Pratiquer les opérations CRUD"},
            ],
            "erreurs": ["Confondre types mutables et immuables", "Choisir la mauvaise structure de données"],
            "objectifs": [f"Maîtriser la syntaxe de {sujet}", "Utiliser les structures de données efficacement"],
            "concepts_cles": ["syntaxe", "types", "boucles", "fonctions", "modules"],
        },
        {
            "titre": f"Fonctionnalités Avancées de {sujet}",
            "sections": [
                ("Patterns et bonnes pratiques",
                 f"Les patterns avancés de {sujet} pour écrire du code maintenable et performant.",
                 f"# Pattern 1 : gestion des erreurs\n# Pattern 2 : modularité\n# Pattern 3 : tests\n# Pattern 4 : documentation"),
                ("Bibliothèques et écosystème",
                 f"L'écosystème de {sujet} : bibliothèques incontournables et outils de productivité.",
                 f"# Bibliothèques essentielles de {sujet}\n# Gestionnaire de paquets\n# Outils de test\n# Linter et formateur de code"),
            ],
            "exercices": [
                {"titre": f"Application intermédiaire avec {sujet}", "difficulte": "Intermédiaire", "duree": "90 min",
                 "enonce": f"Construire une application qui utilise les fonctionnalités avancées de {sujet} et intègre des bibliothèques tierces.",
                 "solution": f"# Architecture modulaire\n# Gestion des erreurs robuste\n# Tests unitaires\n# Documentation"},
            ],
            "erreurs": ["Ne pas gérer les exceptions → crashes inattendus", "Réinventer la roue au lieu des bibliothèques existantes"],
            "objectifs": ["Appliquer les bonnes pratiques de développement", f"Intégrer l'écosystème de {sujet}"],
            "concepts_cles": ["patterns", "bibliothèques", "tests", "documentation", "qualité"],
        },
        {
            "titre": f"Projet Final — Application Complète {sujet}",
            "sections": [
                ("Cahier des charges et architecture",
                 f"Concevoir et implémenter une application complète avec {sujet} en appliquant toutes les notions vues.",
                 f"# Architecture du projet final\n# src/\n#   models/    ← données\n#   services/  ← logique\n#   api/       ← interface\n# tests/      ← tests complets"),
                ("Tests, documentation et déploiement",
                 "Tester, documenter et déployer votre application de manière professionnelle.",
                 f"# Tests unitaires et d'intégration\n# Documentation API\n# Déploiement\n# Monitoring et logs"),
            ],
            "exercices": [
                {"titre": "Projet final complet", "difficulte": "Avancé", "duree": "4-8h",
                 "enonce": f"Développer une application {sujet} complète avec :\n- CRUD complet\n- Gestion des erreurs\n- Tests unitaires\n- Documentation\n- Déploiement",
                 "solution": f"# Solution complète\n# Voir le dépôt GitHub du projet\n# Toutes les fonctionnalités documentées\n# Tests avec couverture > 80%"},
            ],
            "erreurs": ["Négliger les tests → bugs découverts trop tard", "Ne pas documenter → code impossible à maintenir"],
            "objectifs": [f"Réaliser un projet {sujet} de bout en bout", "Maîtriser le cycle de développement complet"],
            "concepts_cles": ["architecture", "CRUD", "tests", "documentation", "déploiement", "CI/CD"],
        },
    ]

    quiz = [
        (f"Qu'est-ce que {sujet} et dans quel contexte est-il utilisé ?",
         f"{sujet} est un outil professionnel utilisé pour développer des applications robustes. Très demandé sur le marché de l'emploi."),
        ("Comment installer et configurer l'environnement de développement ?",
         "Télécharger depuis le site officiel, installer en ajoutant au PATH, vérifier avec la commande version, configurer l'éditeur."),
        ("Quelle est la différence entre les structures de données mutables et immuables ?",
         "Mutables : peuvent être modifiées après création. Immuables : ne peuvent pas changer, garantissent l'intégrité des données."),
        (f"Comment gérer les erreurs de manière robuste dans {sujet} ?",
         "Utiliser les mécanismes de gestion d'exceptions, valider les entrées, prévoir les cas limites, logger les erreurs."),
        ("Qu'est-ce que le principe DRY et pourquoi est-il important ?",
         "Don't Repeat Yourself — factoriser le code dupliqué. Réduit les bugs, facilite la maintenance et l'évolution."),
        (f"Comment organiser un projet {sujet} de manière professionnelle ?",
         "Séparer le code en modules par responsabilité, écrire des tests, documenter, utiliser git pour le versioning."),
        ("Qu'est-ce qu'un test unitaire et pourquoi en écrire ?",
         "Test qui vérifie le comportement d'une seule fonction de manière isolée. Détecte les régressions, permet de refactoriser en confiance."),
        ("Comment optimiser les performances ?",
         "Profiler pour identifier les goulots d'étranglement, mettre en cache les calculs coûteux, optimiser les accès aux données."),
        ("Quelles sont les bonnes pratiques de nommage ?",
         "Noms expressifs qui décrivent le rôle. Éviter les abréviations cryptiques. Cohérence dans tout le projet."),
        (f"Comment rester à jour avec les évolutions de {sujet} ?",
         "Suivre la documentation officielle, les changelogs, la communauté GitHub/forums, pratiquer régulièrement."),
    ]

    plan_jours = [
        ("Jour 1", f"Introduction & Installation de {sujet}", [f"install", "hello world", "config"]),
        ("Jour 2", "Fondamentaux et syntaxe de base", ["variables", "types", "fonctions"]),
        ("Jour 3", "Structures de données et collections", ["lists", "maps", "sets"]),
        ("Jour 4", "Fonctionnalités avancées et patterns", ["patterns", "erreurs", "modules"]),
        ("Jour 5", "Bibliothèques et écosystème", ["libs", "packages", "outils"]),
        ("Jour 6", "Tests, qualité et bonnes pratiques", ["tests", "lint", "doc"]),
        ("Jour 7", "Projet final : application complète", ["CRUD", "déploiement", "CI/CD"]),
    ]

    return {
        "titre": f"{sujet.upper()} — Formation Complète",
        "description": f"{sujet} est un outil/langage/framework professionnel. Cette formation couvre les fondamentaux jusqu'aux sujets avancés.",
        "chapitres": chapitres[:min(len(chapitres), max(3, duree // 2))],
        "quiz": quiz,
        "plan_jours": plan_jours[:min(len(plan_jours), duree)],
    }


# ==============================================================================
# INTERFACE PRINCIPALE
# ==============================================================================

def afficher_sidebar(tokenizer=None, modele=None) -> tuple:
    with st.sidebar:
        st.markdown("### 🎯 SkillFlow Formation IA")
        st.markdown("---")

        # ==========================================================================
        # ASSISTANT VOCAL + IA LOCALE (CODE EXISTANT AMÉLIORÉ)
        # ==========================================================================
        st.header("🎤 Assistant IA Vocal")

        # Utiliser les variables de session (maintenant initialisées)
        vocal_ok = st.session_state.get("vocal_ok", False)
        
        # Afficher le statut vocal
        col_v, col_t = st.columns(2)
        with col_v:
            if vocal_ok:
                st.success("🎤 OK")
            else:
                st.error("🎤 ✗")
        with col_t:
            # Vérifier TTS
            tts_ok = TTS_DISPONIBLE or _GTTS_OK
            if tts_ok:
                st.success("🔊 OK")
            else:
                st.warning("🔊 ✗")

        # Instructions d'installation si nécessaire
        if not vocal_ok:
            st.caption("📦 Pour activer le micro: pip install speechrecognition pyaudio")
            st.caption("📦 Modèle Vosk: téléchargez depuis https://alphacephei.com/vosk/models")

        st.markdown("")

        # ==========================================================================
        # BOUTON MICRO (CODE EXISTANT AVEC GESTION D'ERREURS AMÉLIORÉE)
        # ==========================================================================
        if vocal_ok and st.button("🎙️ Écouter (micro)", use_container_width=True):
            with st.spinner("🎤 Écoute… parlez maintenant"):
                try:
                    texte_entendu = ecouter(timeout=7)
                    
                    if texte_entendu:
                        st.session_state["derniere_commande"] = texte_entendu
                        st.success(f"📝 Entendu : **{texte_entendu}**")
                        
                        if tokenizer and modele:
                            # Traiter la commande vocale
                            result = traiter_commande_vocale(texte_entendu, tokenizer, modele)
                            
                            if result.get("reponse"):
                                # Lire la réponse
                                parler(result["reponse"])
                                
                                # Ajouter à l'historique du chat
                                st.session_state.setdefault("chat_historique", []).append(
                                    {"role": "user", "content": texte_entendu}
                                )
                                st.session_state["chat_historique"].append(
                                    {"role": "assistant", "content": result["reponse"]}
                                )
                                
                                # Pré-remplir le sujet si c'est une formation
                                if result.get("action") == "formation" and result.get("sujet"):
                                    st.session_state["sujet_prefill"] = result["sujet"]
                                
                                st.rerun()
                    else:
                        st.warning("😕 Rien compris. Réessayez.")
                        st.session_state.setdefault("logs_vocaux", []).append("⚠️ Silence détecté")
                
                except Exception as e:
                    st.error(f"❌ Erreur micro: {e}")
                    st.session_state.setdefault("logs_vocaux", []).append(f"❌ Erreur: {e}")

        # ==========================================================================
        # BOUTON TEST VOCAL (NOUVEAU)
        # ==========================================================================
        col_test1, col_test2 = st.columns(2)
        
        with col_test1:
            if st.button("🔊 TEST VOIX", use_container_width=True):
                with st.spinner("Test vocal en cours..."):
                    try:
                        test_message = "Ceci est un test vocal. SkillFlow est opérationnel."
                        parler(test_message)
                        st.success("✅ Test vocal effectué")
                        st.session_state.setdefault("logs_vocaux", []).append("✅ Test vocal OK")
                    except Exception as e:
                        st.error(f"❌ Erreur: {e}")
        
        with col_test2:
            if st.button("🔧 DIAG", use_container_width=True):
                # Afficher les logs vocaux
                if st.session_state.get("logs_vocaux"):
                    for log in st.session_state.logs_vocaux[-5:]:
                        st.caption(log)
                else:
                    st.info("Aucun log vocal disponible")

        st.markdown("---")
        st.caption("**Commandes vocales :**")
        st.caption("🗣 « Formation Python »")
        st.caption("📰 « Actualités »")
        st.caption("🌤 « Météo à Paris »")
        st.caption("💡 « Fait aléatoire »")
        st.caption("🤖 Toute question → IA locale")

        # ==========================================================================
        # PARAMÈTRES DE GÉNÉRATION (CODE EXISTANT)
        # ==========================================================================
        st.markdown("---")
        st.header("⚙️ Paramètres")
        niveau      = st.selectbox("Niveau", ["débutant", "intermédiaire", "avancé"])
        duree       = st.slider("Durée (jours)", 3, 14, 7)
        temperature = st.slider("Température IA", 0.1, 1.5, 0.7, 0.1)

        # ==========================================================================
        # MODÈLE LOCAL (CODE EXISTANT)
        # ==========================================================================
        st.markdown("---")
        st.header("📁 Modèle local")
        st.code(str(DOSSIER_MODELE), language=None)
        
        fichiers = lister_fichiers()
        if fichiers:
            for nom, taille in fichiers[:5]:  # Limiter à 5 fichiers pour éviter l'encombrement
                st.text(f"• {nom[:20]}... ({taille:.1f} Mo)")
            if len(fichiers) > 5:
                st.caption(f"... et {len(fichiers)-5} autres fichiers")
        else:
            st.warning("Dossier modèle vide.")

        # ==========================================================================
        # PDF GÉNÉRÉS (CODE EXISTANT)
        # ==========================================================================
        st.markdown("---")
        st.header("📂 PDF générés")
        pdfs = list(DOSSIER_SORTIE.glob("*.pdf"))
        if pdfs:
            st.success(f"✅ {len(pdfs)} PDF")
            for p in sorted(pdfs)[-3:]:
                st.text(f"• {p.name[:30]}...")
        else:
            st.info("Aucun PDF encore.")

        # ==========================================================================
        # STATISTIQUES (CODE EXISTANT)
        # ==========================================================================
        if "count" in st.session_state:
            st.markdown("---")
            st.metric("Formations générées", st.session_state.get("count", 0))
            
        # ==========================================================================
        # STATUT VOCAL DÉTAILLÉ (NOUVEAU)
        # ==========================================================================
        with st.expander("📋 Statut vocal détaillé", expanded=False):
            st.write(f"**vocal_ok:** {st.session_state.get('vocal_ok', False)}")
            st.write(f"**TTS disponible:** {TTS_DISPONIBLE}")
            st.write(f"**gTTS disponible:** {_GTTS_OK}")
            st.write(f"**Vosk models:**")
            
            # Vérifier les modèles Vosk
            vosk_paths = [
                Path("models/vosk-model-small-fr-0.22"),
                Path("models/vosk-model-fr-0.22"),
                Path("models/vosk-model-small-en-us-0.15"),
                Path("models/vosk-model-en-us-0.22"),
            ]
            
            for path in vosk_paths:
                if path.exists():
                    st.write(f"  ✅ {path.name}")
                else:
                    st.write(f"  ❌ {path.name}")
            
            # Afficher les logs récents
            if st.session_state.get("logs_vocaux"):
                st.write("**Derniers logs:**")
                for log in st.session_state.logs_vocaux[-3:]:
                    st.caption(log)

    return niveau, duree, temperature
# ==============================================================================
# SECTION CHAT IA LOCALE — Version avec micro ACTIF
# ==============================================================================
def afficher_chat_ia(tokenizer, modele) -> None:
    """
    Interface de chat avec IA locale - AVEC RÉPONSES VOCALES
    """
    
    # ==========================================================================
    # 1. INITIALISATION DE TOUTES LES VARIABLES DE SESSION
    # ==========================================================================
    if "chat_historique" not in st.session_state:
        st.session_state.chat_historique = []
        st.session_state.logs_vocaux = []
        st.session_state.vocal_reponse = True
        st.session_state.vocal_initialized = False
    
    if "vocal_ok" not in st.session_state:
        st.session_state.vocal_ok = False
        st.session_state.assistant_vocal = None
    
    # ==========================================================================
    # 2. IMPORT ET INITIALISATION DE L'ASSISTANT VOCAL
    # ==========================================================================
    if not st.session_state.vocal_initialized:
        try:
            from modules.assistant_vocal import AssistantVocal
            VOCAL_MODULE_OK = True
            print("✅ Module assistant_vocal importé")
        except ImportError as e:
            VOCAL_MODULE_OK = False
            print(f"❌ Erreur import assistant_vocal: {e}")
            AssistantVocal = None
        
        # Chercher le modèle Vosk
        if VOCAL_MODULE_OK and AssistantVocal:
            possible_paths = [
                Path("models/vosk-model-small-fr-0.22"),
                Path("models/vosk-model-fr-0.22"),
                Path("models/vosk-model-small-en-us-0.15"),
                Path("models/vosk-model-en-us-0.22"),
            ]
            
            model_path = None
            st.session_state.logs_vocaux.append("🔍 Recherche du modèle Vosk...")
            
            for path in possible_paths:
                if path.exists():
                    model_path = str(path)
                    st.session_state.logs_vocaux.append(f"✅ Modèle trouvé: {path}")
                    break
            
            if model_path:
                try:
                    st.session_state.assistant_vocal = AssistantVocal(model_path)
                    if st.session_state.assistant_vocal.est_disponible():
                        st.session_state.vocal_ok = True
                        st.session_state.logs_vocaux.append("✅ Assistant vocal prêt !")
                    else:
                        st.session_state.logs_vocaux.append("⚠️ Assistant vocal partiellement initialisé")
                except Exception as e:
                    st.session_state.logs_vocaux.append(f"❌ Erreur initialisation: {e}")
            else:
                st.session_state.logs_vocaux.append("❌ Modèle Vosk non trouvé")
        
        st.session_state.vocal_initialized = True
    
    # ==========================================================================
    # 3. CSS POUR L'INTERFACE
    # ==========================================================================
    st.markdown("""
    <style>
        .vocal-status-active {
            background: #d4edda;
            color: #155724;
            padding: 15px;
            border-radius: 10px;
            border-left: 5px solid #28a745;
            margin: 10px 0;
            font-weight: bold;
        }
        .vocal-status-inactive {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 10px;
            border-left: 5px solid #dc3545;
            margin: 10px 0;
        }
        .user-message {
            background: #e3f2fd;
            border-left: 4px solid #2196f3;
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
        }
        .assistant-message {
            background: #f5f5f5;
            border-left: 4px solid #4caf50;
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # ==========================================================================
    # 4. EN-TÊTE AVEC STATUT VOCAL
    # ==========================================================================
    st.markdown("## 🤖 Chat avec l'IA Locale")
    
    # AFFICHAGE DYNAMIQUE DU STATUT
    if st.session_state.vocal_ok:
        st.markdown("""
        <div class="vocal-status-active">
            🎤 MICRO ACTIF - Vous pouvez parler ! Cliquez sur PARLER
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="vocal-status-inactive">
            🔇 MICRO DÉSACTIVÉ - Mode texte uniquement
        </div>
        """, unsafe_allow_html=True)
        
        # Afficher les logs pour debug
        if st.session_state.logs_vocaux:
            with st.expander("🔧 Diagnostic vocal", expanded=True):
                for log in st.session_state.logs_vocaux[-5:]:
                    st.caption(log)
    
    st.markdown("---")
    
    # ==========================================================================
    # 5. HISTORIQUE DE LA CONVERSATION
    # ==========================================================================
    for msg in st.session_state.chat_historique:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class="user-message">
                <b>👤 Vous :</b> {msg['content']}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="assistant-message">
                <b>🤖 Assistant :</b> {msg['content']}
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ==========================================================================
    # 6. ZONE DE SAISIE AVEC BOUTON MICRO
    # ==========================================================================
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        question = st.text_input(
            "Votre question :",
            placeholder="Posez votre question ici...",
            key="chat_input",
            label_visibility="collapsed"
        )
    
    with col2:
        # BOUTON MICRO
        micro_disabled = not st.session_state.vocal_ok
        if st.button(
            "🎤 PARLER", 
            disabled=micro_disabled,
            use_container_width=True,
            type="primary" if st.session_state.vocal_ok else "secondary"
        ):
            if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                with st.spinner("🎤 Écoute en cours... (5 secondes)"):
                    try:
                        texte = st.session_state.assistant_vocal.ecouter(timeout=5)
                        
                        if texte:
                            st.success(f"📝 J'ai entendu : {texte}")
                            question = texte
                            st.session_state.logs_vocaux.append(f"✅ OK: {texte}")
                        else:
                            st.warning("😕 Rien entendu. Réessayez.")
                            st.session_state.logs_vocaux.append("⚠️ Silence détecté")
                    except Exception as e:
                        st.error(f"❌ Erreur micro: {e}")
                        st.session_state.logs_vocaux.append(f"❌ Erreur: {e}")
    
    with col3:
        if st.button("🗑️ EFFACER", use_container_width=True):
            st.session_state.chat_historique = []
            st.rerun()
    
    # ==========================================================================
    # 7. TRAITEMENT DE LA QUESTION
    # ==========================================================================
    if question and question.strip():
        st.session_state.chat_historique.append({"role": "user", "content": question})
        
        with st.spinner("🧠 L'IA réfléchit..."):
            reponse = repondre_ia_locale(tokenizer, modele, question)
            st.session_state.chat_historique.append({"role": "assistant", "content": reponse})
            
            # ✅ SUPPRIMER le [:400] pour lire TOUTE la réponse
            if st.session_state.get("vocal_reponse", True):
                lire_reponse_vocalement(reponse, async_mode=False)  # ← PLUS DE TRONCATURE !
        
        st.rerun()                
                # =================================================================
                # 8. LECTURE VOCALE DE LA RÉPONSE (AJOUT CRUCIAL)
                # =================================================================
        if st.session_state.get("vocal_reponse", True):
                    try:
                        # Méthode 1: Utiliser l'assistant vocal
                        if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                            st.session_state.assistant_vocal.parler(reponse[:300])
                        else:
                            # Méthode 2: pyttsx3 direct
                            try:
                                import pyttsx3
                                engine = pyttsx3.init()
                                engine.setProperty('rate', 155)
                                engine.say(reponse[:300])
                                engine.runAndWait()
                            except:
                                pass
                    except Exception as e:
                        st.session_state.logs_vocaux.append(f"⚠️ Erreur lecture: {e}")
                
                    except Exception as e:
                        st.session_state.chat_historique.append({
                    "role": "assistant",
                    "content": f"❌ Erreur: {str(e)}"
                })
        
        st.rerun()
    
    # ==========================================================================
    # 9. OPTIONS VOCALES
    # ==========================================================================
    with st.expander("⚙️ Options vocales", expanded=False):
        col_a, col_b, col_c = st.columns(3)
        
        with col_a:
            st.checkbox(
                "🔊 Réponses vocales",
                key="vocal_reponse",
                value=True,
                help="L'assistant lit ses réponses à voix haute"
            )
        
        with col_b:
            if st.button("🔊 Tester la voix", use_container_width=True):
                try:
                    if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                        st.session_state.assistant_vocal.parler("Ceci est un test vocal. SkillFlow est opérationnel.")
                    else:
                        import pyttsx3
                        engine = pyttsx3.init()
                        engine.say("Test vocal")
                        engine.runAndWait()
                    st.success("✅ Test vocal effectué")
                except Exception as e:
                    st.error(f"❌ Erreur: {e}")
        
        with col_c:
            if st.button("🎤 TESTER MICRO", use_container_width=True):
                if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                    with st.spinner("Test... Dites quelque chose"):
                        texte = st.session_state.assistant_vocal.ecouter(timeout=3)
                        if texte:
                            st.success(f"✅ OK: {texte}")
                        else:
                            st.warning("⚠️ Rien entendu")
                else:
                    st.error("❌ Micro non disponible")
        
        # Statut
        if st.session_state.vocal_ok:
            st.success("✅ Micro actif | 🔊 TTS prêt")
        else:
            st.info("ℹ️ Mode texte uniquement")
    
    # ==========================================================================
    # 10. SUGGESTIONS
    # ==========================================================================
    if not st.session_state.chat_historique:
        st.markdown("### 💡 Suggestions")
        suggestions = [
            "Explique les décorateurs Python",
            "Comment créer une classe ?",
            "Différence liste et tuple",
            "Qu'est-ce que le Machine Learning ?",
            "Comment fonctionne une API REST ?",
            "Explique la programmation orientée objet"
        ]
        
        cols = st.columns(2)
        for i, sugg in enumerate(suggestions):
            with cols[i % 2]:
                if st.button(f"💭 {sugg}", use_container_width=True, key=f"sugg_{i}"):
                    # Traiter la suggestion
                    st.session_state.chat_historique.append({"role": "user", "content": sugg})
                    
                    with st.spinner("🧠 Réflexion..."):
                        reponse = repondre_ia_locale(tokenizer, modele, sugg, "")
                        st.session_state.chat_historique.append({"role": "assistant", "content": reponse})
                        
                        # Lecture vocale de la suggestion
                        if st.session_state.get("vocal_reponse", True):
                            try:
                                if st.session_state.vocal_ok and st.session_state.assistant_vocal:
                                    st.session_state.assistant_vocal.parler(reponse[:300])
                                else:
                                    import pyttsx3
                                    engine = pyttsx3.init()
                                    engine.say(reponse[:300])
                                    engine.runAndWait()
                            except:
                                pass
                    
                    st.rerun()

# À AJOUTER dans afficher_chat_ia() - nouveau mode "temps réel"

def afficher_mode_temps_reel(tokenizer, modele):
    """Interface pour le mode temps réel (version sans import externe)"""
    
    st.markdown("## ⚡ Mode Temps Réel")
    st.markdown("Parlez naturellement, l'agent vous répond en temps réel")
    
    # ==========================================================================
    # INITIALISATION DE L'ASSISTANT RÉEL
    # ==========================================================================
    if st.session_state.assistant_reel is None:
        # Vérifier que l'assistant vocal est disponible
        if st.session_state.assistant_vocal is None or not st.session_state.vocal_ok:
            st.warning("⚠️ Assistant vocal non disponible. Vérifiez votre micro.")
            
            with st.expander("🔧 Diagnostic"):
                st.write(f"assistant_vocal: {st.session_state.assistant_vocal}")
                st.write(f"vocal_ok: {st.session_state.vocal_ok}")
                if st.session_state.logs_vocaux:
                    for log in st.session_state.logs_vocaux[-3:]:
                        st.caption(log)
            return
        
        # Créer l'agent vocal (utilisation de la classe locale)
        try:
            st.session_state.assistant_reel = AgentVocal(
                tokenizer=tokenizer,
                modele=modele,
                assistant_vocal=st.session_state.assistant_vocal
            )
            st.success("✅ Assistant temps réel initialisé avec succès!")
            print("✅ Assistant temps réel créé")
        except Exception as e:
            st.error(f"❌ Erreur lors de l'initialisation: {e}")
            print(f"❌ Erreur création AgentVocal: {e}")
            return
    
    agent = st.session_state.assistant_reel
    
    # ==========================================================================
    # INTERFACE DE CONTRÔLE
    # ==========================================================================
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎤 DÉMARRER", type="primary", use_container_width=True):
            if not st.session_state.mode_reel_actif:
                try:
                    agent.start()
                    st.session_state.mode_reel_actif = True
                    st.success("✅ Agent temps réel démarré")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Erreur au démarrage: {e}")
    
    with col2:
        if st.button("⏹ ARRÊTER", use_container_width=True):
            if st.session_state.mode_reel_actif:
                try:
                    agent.stop()
                    st.session_state.mode_reel_actif = False
                    st.info("⏹ Agent arrêté")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Erreur à l'arrêt: {e}")
    
    with col3:
        st.checkbox("🔊 Réponses", key="agent_vocal_reponse", value=True)
    
    # ==========================================================================
    # STATUT EN DIRECT
    # ==========================================================================
    if st.session_state.get("mode_reel_actif", False):
        status_col1, status_col2, status_col3 = st.columns(3)
        
        with status_col1:
            if agent.is_listening:
                st.info("🎤 Écoute en cours...")
            else:
                st.warning("⏸ En pause")
        
        with status_col2:
            if agent.is_processing:
                st.warning("🧠 Traitement...")
            else:
                st.info("⏳ En attente")
        
        with status_col3:
            if agent.is_speaking:
                st.success("🔊 Réponse en cours...")
            else:
                st.info("🤐 Silencieux")
    
    # ==========================================================================
    # CONVERSATION EN DIRECT
    # ==========================================================================
    st.markdown("---")
    st.markdown("### 💬 Conversation en direct")
    
    if agent.conversation:
        for msg in agent.conversation[-6:]:
            if msg["role"] == "user":
                st.markdown(f"👤 **Vous:** {msg['content']}")
            else:
                st.markdown(f"🤖 **Agent:** {msg['content']}")
    else:
        st.info("💬 La conversation apparaîtra ici après avoir démarré l'agent")
    
    # ==========================================================================
    # TEST RAPIDE
    # ==========================================================================
    with st.expander("🧪 Test rapide"):
        if st.button("🔊 Tester la synthèse vocale"):
            test_msg = "Ceci est un test de la synthèse vocale"
            if st.session_state.assistant_vocal:
                st.session_state.assistant_vocal.parler(test_msg)
                st.success("✅ Test vocal effectué")
            else:
                st.error("❌ Assistant vocal non disponible")
def section_aide():
    with st.expander("📖 Aide & Modes disponibles"):
        st.markdown("""
| Mode | Description |
|------|-------------|
| 📖 Cours Complet | Tout le contenu théorique avec code, organisé par chapitres |
| 🏋️ Exercices | Cahier d'exercices avec énoncés, espace réponse et corrigés |
| ❓ Quiz | Questions d'évaluation avec mode révision ou évaluation |
| 🗓️ Plan Détaillé | Planning jour par jour, objectifs, ressources |
| 📚 PDFs par Chapitre | Un PDF complet par chapitre (ZIP téléchargeable) |
| 🤖 Chat IA | Conversation libre avec votre modèle local |

**Installation vocale :**
```bash
pip install speechrecognition pyttsx3 gtts pyaudio requests randfacts
# Windows : pipwin install pyaudio
# Linux   : sudo apt-get install portaudio19-dev && pip install pyaudio
```

**Clés API (optionnelles) :**
```bash
# Météo : openweathermap.org/api (gratuit)
set WEATHER_API_KEY=votre_cle
# News : newsapi.org (gratuit)
set NEWS_API_KEY=votre_cle
```
        """)


def main():
    
    # Vérifier si le service audio tourne
    try:
        from ctypes import wintypes
        winmm = ctypes.WinDLL('winmm')
        result = winmm.waveOutGetNumDevs()
        print(f"🎧 Périphériques audio disponibles: {result}")
        return result > 0
    except:
        return False

def main():
    # ==========================================================================
    # 1. CSS D'ABORD (pas de session_state nécessaire)
    # ==========================================================================
    st.markdown("""
    <style>
    .stButton > button { border-radius: 8px; font-weight: 600; }
    .main-header {
        background: linear-gradient(135deg, #0d1117 0%, #161b22 50%, #1f2937 100%);
        padding: 1.5rem 2rem; border-radius: 12px; margin-bottom: 1.5rem;
        color: white; text-align: center;
        border: 1px solid #30363d;
    }
    .vocal-badge {
        display: inline-block; background: #1f6feb; color: white;
        border-radius: 20px; padding: 2px 12px; font-size: 0.8em;
        margin: 0 4px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="main-header">
        <h1>🎯 SkillFlow Formation IA</h1>
        <p>
          <span class="vocal-badge">🎤 Vocal</span>
          <span class="vocal-badge">🤖 IA Locale</span>
          <span class="vocal-badge">📚 5 Modes</span>
          <span class="vocal-badge">🆓 Gratuit & Offline</span>
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ==========================================================================
    # 2. VÉRIFICATION MODÈLE (pas de session_state)
    # ==========================================================================
    if not DOSSIER_MODELE.exists() or not (DOSSIER_MODELE / "config.json").exists():
        st.error(f"❌ Modèle introuvable dans `{DOSSIER_MODELE}`.")
        section_aide()
        return

    # ==========================================================================
    # 3. CHARGEMENT DU MODÈLE (AVANT toute initialisation session_state)
    # ==========================================================================
    # ICI on vérifie si le modèle est DÉJÀ chargé dans session_state
    if "modele_charge" not in st.session_state:
        # PREMIÈRE EXÉCUTION - on charge le modèle
        with st.spinner("🔄 Chargement du modèle local (3–5 min)…"):
            progress = st.progress(0)
            try:
                progress.progress(30)
                tokenizer, modele = charger_modele()
                progress.progress(100)
                progress.empty()
                
                # Stocker dans session_state
                st.session_state.tokenizer = tokenizer
                st.session_state.modele = modele
                st.session_state.modele_charge = True
                st.session_state.count = 0
                
                st.success("✅ Modèle local chargé !")
                parler("Bonjour ! SkillFlow est prêt. Comment puis-je vous aider ?")
            except Exception as exc:
                progress.empty()
                st.error(f"❌ Erreur : {exc}")
                section_aide()
                return
    else:
        # EXÉCUTIONS SUIVANTES - modèle déjà chargé
        print("🔄 Modèle déjà chargé, réutilisation...")

    # ==========================================================================
    # 4. MAINTENANT on peut initialiser les AUTRES variables de session
    # ==========================================================================
    # Variables vocales
    if "vocal_ok" not in st.session_state:
        st.session_state.vocal_ok = False
        print("✅ session_state.vocal_ok initialisé à False")
    
    if "assistant_vocal" not in st.session_state:
        st.session_state.assistant_vocal = None
        print("✅ session_state.assistant_vocal initialisé")
    
    if "logs_vocaux" not in st.session_state:
        st.session_state.logs_vocaux = []
        print("✅ session_state.logs_vocaux initialisé")
    
    if "vocal_reponse" not in st.session_state:
        st.session_state.vocal_reponse = True
        print("✅ session_state.vocal_reponse initialisé à True")
    
    if "vocal_initialized" not in st.session_state:
        st.session_state.vocal_initialized = False
        print("✅ session_state.vocal_initialized initialisé")
    
    # Variables du chat
    if "chat_historique" not in st.session_state:
        st.session_state.chat_historique = []
        print("✅ session_state.chat_historique initialisé")
    
    # Variables pour le mode temps réel
    if "mode_reel_actif" not in st.session_state:
        st.session_state.mode_reel_actif = False
        print("✅ session_state.mode_reel_actif initialisé")
    
    if "assistant_reel" not in st.session_state:
        st.session_state.assistant_reel = None
        print("✅ session_state.assistant_reel initialisé")
    
    # Pour les suggestions et pré-remplissage
    if "sujet_prefill" not in st.session_state:
        st.session_state.sujet_prefill = ""
        print("✅ session_state.sujet_prefill initialisé")
    
    if "derniere_commande" not in st.session_state:
        st.session_state.derniere_commande = ""
        print("✅ session_state.derniere_commande initialisé")

    # ==========================================================================
    # 5. ACCÈS SÉCURISÉ AUX VARIABLES
    # ==========================================================================
    # Vérification que le modèle est bien chargé
    if not st.session_state.get("modele_charge", False):
        st.error("❌ Le modèle n'a pas pu être chargé.")
        section_aide()
        return
    
    # Récupération des variables
    tokenizer = st.session_state.tokenizer
    modele = st.session_state.modele

    # ==========================================================================
    # 6. SUITE DU CODE (sidebar, onglets, etc.)
    # ==========================================================================
    niveau, duree, temperature = afficher_sidebar(tokenizer, modele)

    # Navigation par onglets
    tab_formation, tab_chat, tab_reel = st.tabs([
        "📚 Générer une Formation",
        "💬 Chat IA",
        "⚡ Temps Réel"
    ])
    # ==========================================================================
    # ONGLET 1 : GÉNÉRATION DE FORMATION
    # ==========================================================================
    with tab_formation:
        col_sujet, col_mode = st.columns([2, 2])
        with col_sujet:
            st.markdown("### 📝 Sujet de la formation")
            sujet_defaut = st.session_state.pop("sujet_prefill", "")
            sujet = st.text_input(
                "Sujet",
                value=sujet_defaut,
                placeholder="Ex : Python, Django, React, Machine Learning, SQL…",
                label_visibility="collapsed",
            )
        with col_mode:
            st.markdown("### 🎛️ Mode de génération")
            mode_label = st.selectbox("Mode", list(MODES.keys()), label_visibility="collapsed")
        mode = MODES[mode_label]

        _, col_btn, _ = st.columns([2, 1, 2])
        with col_btn:
            generer = st.button("🚀 GÉNÉRER", type="primary", use_container_width=True)

        if generer:
            if not sujet.strip():
                st.warning("⚠️ Veuillez saisir un sujet.")
            else:
                sujet_clean = sujet.strip().lower()
                parler(f"Génération d'une formation sur {sujet} en cours.")

                with st.spinner(f"📚 Mode **{mode_label}** — Sujet **{sujet}**…"):
                    bar = st.progress(0)
                    for pct in range(0, 80, 15):
                        bar.progress(pct)
                        time.sleep(0.1)

                    source, cle = _resoudre_sujet(sujet_clean)
                    if source == "sujets":
                        data = SUJETS_DATA[cle]
                    elif source == "domaines":
                        data = construire_data_depuis_domaine(sujet.strip(), niveau, duree, DOMAINES_ETENDUS[cle])
                    else:
                        data = generer_data_generique(sujet.strip(), niveau, duree)
                        contenu_ia = generer_formation_ia(tokenizer, modele, sujet, niveau, temperature)
                        if contenu_ia:
                            data["description"] += f"\n\n{contenu_ia[:500]}"

                    ressources = get_ressources(sujet)
                    bar.progress(100)
                    bar.empty()

                st.session_state.count = st.session_state.get("count", 0) + 1
                st.markdown("---")
                parler("Formation générée avec succès !")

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

    # ==========================================================================
    # ONGLET 2 : CHAT IA LOCALE
    # ==========================================================================
    with tab_chat:
        afficher_chat_ia(tokenizer, modele)

    # ==========================================================================
    # ONGLET 3 : TEMPS RÉEL
    # ==========================================================================
    with tab_reel:
        if st.session_state.vocal_ok:
            if 'afficher_mode_temps_reel' in globals():
                afficher_mode_temps_reel(tokenizer, modele)
            else:
                st.warning("⚠️ La fonction 'afficher_mode_temps_reel' n'est pas encore définie")
                st.info("Ajoutez la fonction pour activer le mode temps réel")
        else:
            st.warning("⚠️ Le mode temps réel nécessite un micro fonctionnel")
            st.info("Installez les dépendances vocales et vérifiez votre micro")
            
            if st.session_state.logs_vocaux:
                with st.expander("🔧 Diagnostic vocal"):
                    for log in st.session_state.logs_vocaux:
                        st.caption(log)

    # ==========================================================================
    # SECTION AIDE
    # ==========================================================================
    section_aide()

    # ==========================================================================
    # FOOTER
    # ==========================================================================
    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:gray;'>"
        "🎯 <b>SkillFlow Formation IA</b> — Vocal + IA Locale + 5 Modes | 100% Gratuit & Offline"
        "</div>",
        unsafe_allow_html=True,
    )
    
if __name__ == "__main__":
    main()