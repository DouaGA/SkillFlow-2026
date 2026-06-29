#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SkillFlow Formation IA — v3.0 (Clean Architecture)
════════════════════════════════════════════════════════════════
Plateforme de formation propulsée par un modèle PyTorch/HuggingFace
local (checkpoint fine-tuné ou pré-entraîné).

Architecture :
  app.py              ← point d'entrée Streamlit + routing tabs
  core/llm_engine.py  ← moteur IA (PyTorch + HuggingFace)
  core/voice.py       ← STT Vosk + TTS pyttsx3/gTTS
  core/pdf_gen.py     ← génération PDF (ReportLab)
  core/learning_tools.py  ← Flashcards Leitner + Tuteur Socratique
  data/courses.py     ← données de formation + ressources

Dépendances requises :
  pip install streamlit torch transformers reportlab plotly
  pip install vosk sounddevice pyttsx3 gtts pygame speechrecognition

Variables d'environnement optionnelles :
  WEATHER_API_KEY   → météo OpenWeatherMap
  NEWS_API_KEY      → actualités NewsAPI
════════════════════════════════════════════════════════════════
"""

from __future__ import annotations

import io
import json
import os
import random
import threading
import time
import zipfile
from datetime import datetime
from pathlib import Path

import streamlit as st

# ── Modules internes ──────────────────────────────────────────────────────
from core.llm_engine    import LLMEngine
from core.voice         import VoiceAssistant, speak
from core.pdf_gen       import PDFGenerator
from core.pptx_gen      import PPTXGenerator
from core.learning_tools import FlashcardSystem, SocraticTutor, Notebook
from data.courses       import (
    COURSES, get_course, get_resources, list_subjects, fuzzy_match, ALIASES,
    _is_quality_content,
)

# ──────────────────────────────────────────────────────────────────────────
# Configuration de la page
# ──────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SkillFlow IA — Excellence Pédagogique",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Injection CSS Premium ──────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Fond principal avec dégradé subtil */
    .stApp {
        background: radial-gradient(circle at top right, #f8f9ff, #ffffff);
    }

    /* Style des cartes de cours (Glassmorphism) */
    .course-card {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.3);
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.07);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        margin-bottom: 20px;
    }
    
    .course-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.12);
        border: 1px solid rgba(100, 149, 237, 0.4);
    }

    /* Titres et accents */
    h1, h2, h3 {
        color: #1e293b;
        font-weight: 700 !important;
    }

    .stButton>button {
        border-radius: 10px;
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
        color: white;
        border: none;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s;
    }

    .stButton>button:hover {
        opacity: 0.9 !important;
        transform: scale(1.02);
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4);
        color: white !important;
    }

    /* Badge Premium */
    .premium-badge {
        background: linear-gradient(90deg, #FFD700, #FFA500);
        color: #000;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 700;
        display: inline-block;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ── Dossiers de travail ───────────────────────────────────────────────────
MODEL_PATH    = Path(__file__).parent / "models" / "checkpoint-5"
OUTPUT_DIR    = Path(__file__).parent / "data" / "formations"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ── Clés API optionnelles ─────────────────────────────────────────────────
NEWS_API_KEY    = os.environ.get("NEWS_API_KEY", "")
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "")


# ══════════════════════════════════════════════════════════════════════════
# RESSOURCES CACHÉES (Streamlit ne recharge qu'une fois)
# ══════════════════════════════════════════════════════════════════════════
@st.cache_resource(show_spinner=False)
def get_engine_v3() -> LLMEngine:
    # On passe None pour activer le scan Radar (cherche dans /data, /mnt, etc.)
    engine = LLMEngine(None)
    engine.load()
    return engine


@st.cache_resource(show_spinner=False)
def get_voice_v2() -> VoiceAssistant:
    return VoiceAssistant()


@st.cache_resource(show_spinner=False)
def get_pdf() -> PDFGenerator:
    return PDFGenerator()


@st.cache_resource(show_spinner=False)
def get_pptx() -> PPTXGenerator:
    return PPTXGenerator()


# ══════════════════════════════════════════════════════════════════════════
# CSS GLOBAL
# ══════════════════════════════════════════════════════════════════════════
def _inject_css() -> None:
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
    :root { --navy:#1B2559; --gold:#F5A623; --bg:#F4F7FE; --white:#FFFFFF; }
    * { font-family: 'Poppins', sans-serif; }

    /* Header principal */
    .sf-header {
        background: linear-gradient(135deg, #1B2559 0%, #2D3F78 60%, #1B2559 100%);
        padding: 2.5rem 2rem; border-radius: 16px; margin-bottom: 2rem;
        color: #fff; text-align: center;
        border: 2px solid var(--gold);
        box-shadow: 0 8px 24px rgba(27,37,89,.25);
    }
    .sf-header h1 { font-size: 2.4rem; font-weight: 700; margin: 0; }
    .sf-header p  { font-size: 1rem; color: #ddd; margin: .6rem 0 0; }

    /* Boutons */
    .stButton > button {
        background: var(--gold) !important; color: #fff !important;
        border-radius: 10px !important; font-weight: 600 !important;
        border: none !important; padding: .6rem 1.4rem !important;
        box-shadow: 0 4px 12px rgba(245,166,35,.3) !important;
        transition: all .25s ease !important;
    }
    .stButton > button:hover {
        background: #E68E0A !important; transform: translateY(-2px) !important;
        box-shadow: 0 6px 16px rgba(245,166,35,.4) !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] button { color: #fff !important; font-weight: 600 !important; }
    .stTabs [aria-selected="true"] {
        border-bottom: 3px solid var(--gold) !important;
        color: var(--gold) !important; font-weight: 700 !important;
    }

    /* Expandeur */
    .stExpander { background: #fff !important; border: 1px solid var(--gold) !important; border-radius: 8px !important; }
    .stExpander p, .stExpander td, .stExpander th { color: #1B2559 !important; }

    /* Labels */
    .stTextInput > label, .stTextArea > label, .stSelectbox > label,
    .stSlider > label, .stNumberInput > label, .stRadio > label,
    .stCheckbox > label { color: #fff !important; font-weight: 600 !important; }

    /* Code inline */
    code { background: var(--bg) !important; color: #1B2559 !important;
           border: 1px solid var(--gold) !important; border-radius: 5px !important; }

    hr { border-color: var(--gold); }
    </style>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════
def _sidebar(engine: LLMEngine, voice: VoiceAssistant) -> tuple[str, int, float]:
    """Affiche la sidebar et retourne (level, days, temperature)."""
    with st.sidebar:
        st.markdown("## ⚙️ Paramètres")

        level = st.selectbox("Niveau", ["Débutant", "Intermédiaire", "Avancé", "Expert"])
        days  = st.slider("Durée (jours)", 3, 30, 7)
        temp  = st.slider("Créativité IA", 0.1, 1.0, 0.7, 0.05,
                          help="Température : faible = précis, élevé = créatif")

        st.markdown("---")
        st.markdown("### 📊 Statut moteur IA")
        status = engine.status
        if status["loaded"]:
            st.success(f"✅ Modèle chargé ({status['device'].upper()})")
            if "params_M" in status:
                st.caption(f"📐 {status['params_M']}M paramètres")
        else:
            st.error("❌ Modèle non chargé")
            if hasattr(engine, "error") and engine.error:
                error_msg = str(engine.error).lower()
                st.caption(f"⚠️ Erreur détectée : `{engine.error}`")
                
                # Suggestions auto en fonction de l'erreur
                if "torch_python.dll" in error_msg or "dll" in error_msg:
                    st.info(
                        "**Solution rapide :** Votre PyTorch n'est pas correctement installé.\n\n"
                        "```bash\npip install --upgrade torch --index-url https://download.pytorch.org/whl/cpu\n```\n\n"
                        "Puis rechargez l'app."
                    )
                elif "no module named" in error_msg or "cannot import" in error_msg:
                    st.info(
                        "**Solution :** Une dépendance manque.\n\n"
                        "```bash\npip install -r requirements.txt\n```"
                    )
            if not status["path_exists"]:
                st.caption(f"Chemin attendu : `{status['path']}`")
                st.info("Téléchargez le modèle ou utilisez les APIs Cloud ci-dessous.")

        st.markdown("### 🎙️ Vocal")
        if voice.stt_ok:
            st.success("✅ STT Vosk offline actif")
        else:
            st.info("ℹ️ STT Google (online)")

        st.markdown("---")
        st.markdown("### 🤖 Moteur de Génération")
        provider = st.selectbox("Backend IA", ["Local (PyTorch)", "Anthropic (Claude)", "Groq (Llama 3)"], 
                               index=0, help="Choisissez entre le modèle local ou une API Cloud.")
        
        # Mapping provider string to engine code
        provider_map = {"Local (PyTorch)": "local", "Anthropic (Claude)": "anthropic", "Groq (Llama 3)": "groq"}
        engine.api_provider = provider_map[provider]

        if provider == "Anthropic (Claude)":
            ak = st.text_input("Clé API Anthropic", type="password", value=engine.anthropic_key or "")
            engine.anthropic_key = ak
        elif provider == "Groq (Llama 3)":
            gk = st.text_input("Clé API Groq", type="password", value=engine.groq_key or "")
            engine.groq_key = gk

        force_ai = st.checkbox("🤖 Forcer la génération IA", value=False, 
                                 help="Ignore les fichiers existants et génère une nouvelle version avec l'IA.")
        
        st.markdown("---")
        st.markdown("### 🆘 Installation")
        with st.expander("Voir les commandes"):
            st.code(
                "pip install streamlit torch transformers\n"
                "pip install reportlab plotly python-pptx\n"
                "pip install vosk sounddevice pyttsx3\n"
                "pip install gtts pygame speechrecognition",
                language="bash",
            )

    return level, days, temp, force_ai


# ══════════════════════════════════════════════════════════════════════════
# GÉNÉRATION DE FORMATION
# ══════════════════════════════════════════════════════════════════════════
import re

# ── API Bridge Sentinel (SharePoint Chatbot) ──────────────────────────────
import threading as _t, uvicorn as _uv
from fastapi import FastAPI as _FApi
from pydantic import BaseModel as _BM

_bridge = _FApi()

class _Req(_BM):
    prompt: str
    context: str = ''
    user_email: str = ''
    user_role: str = ''

@_bridge.post('/api/chat')
async def _chat(r: _Req):
    try:
        e = get_engine_v3()
        return {'success': True, 'ai_response': e.generate(r.prompt, context=r.context)}
    except Exception as ex:
        return {'success': False, 'error': str(ex)}

@_bridge.get('/api/health')
async def _hlt(): return {'status': 'up', 'service': 'SkillFlow IA'}

if not any(t.name == '_sb' for t in _t.enumerate()):
    _t.Thread(target=lambda: _uv.run(_bridge, host='0.0.0.0', port=7860, log_level='error'), name='_sb', daemon=True).start()
# ──────────────────────────────────────────────────────────────────────────

def _get_category(subject: str) -> str:
    """Détermine la catégorie la plus probable pour un sujet."""
    s = subject.lower()
    mapping = {
        "tech":     ["python", "js", "java", "code", "dev", "web", "api", "docker", "sql", "php", "html", "css", "logiciel", "informatique", "réseau"],
        "business": ["marketing", "vente", "management", "finance", "seo", "compta", "entrepre", "stratégie", "rh", "affaires", "business", "commerce"],
        "design":   ["ui", "ux", "figma", "adobe", "logo", "graphisme", "design", "photoshop", "illustrator", "création"],
        "ia_data":  ["ia", "machine learning", "data", "deep learning", "nlp", "vision", "intelligence artificielle", "science des données"],
        "langues":  ["anglais", "français", "espagnol", "english", "french", "langue", "allemand", "italien", "arabe", "arabic", "russe", "chinois"],
        "sciences": ["math", "physique", "chimie", "bio", "science", "statistique", "algèbre", "géologie"],
    }
    for cat, keywords in mapping.items():
        if any(k in s for k in keywords):
            return cat
    return "autres"

def _run_with_heartbeat(func, placeholder, label="Génération IA", poll_interval=2.0):
    """
    Exécute `func` dans un thread séparé tout en envoyant des mises à jour
    UI toutes les `poll_interval` secondes dans le thread principal Streamlit.
    Cela empêche le reverse proxy de HF Spaces (ou le navigateur) de couper
    la connexion WebSocket pour cause d'inactivité pendant les longues
    inférences CPU (~30-60s par chapitre).
    """
    result_holder = {"value": None, "error": None, "done": False}

    def _worker():
        try:
            result_holder["value"] = func()
        except Exception as e:
            result_holder["error"] = e
        finally:
            result_holder["done"] = True

    worker = threading.Thread(target=_worker, daemon=True)
    worker.start()

    elapsed = 0
    dots = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    while not result_holder["done"]:
        tick = int(elapsed / poll_interval) % len(dots)
        placeholder.markdown(
            f"{dots[tick]} **{label}** — {int(elapsed)}s écoulées…"
        )
        time.sleep(poll_interval)
        elapsed += poll_interval

    if result_holder["error"]:
        raise result_holder["error"]
    return result_holder["value"]


def _build_formation_data(subject: str, level: str, days: int, engine: LLMEngine, force: bool = False) -> dict:
    """
    Retourne les données de formation.
    Utilise une génération itérative (Plan puis Expansion) pour garantir la densité du contenu.

    ── Mécanisme anti-timeout (Heartbeat) ──
    Chaque appel d'inférence LLM (expand_topic, make_quiz, etc.) est exécuté
    dans un thread secondaire. Le thread principal Streamlit envoie des mises à
    jour UI toutes les 2 secondes, ce qui maintient le flux de données sur le
    WebSocket et empêche le reverse proxy HF Spaces de couper la connexion
    (timeout d'inactivité par défaut ≈ 60 secondes).
    """
    cache_key = f"{subject.lower().strip()}_{level}"

    # 1. Vérifier cache Streamlit
    if not force:
        cached = st.session_state.get(f"cache_{cache_key}")
        if cached:
            # Vérifier la qualité du cache aussi
            if _is_quality_content(cached):
                st.success("✅ Formation récupérée du cache (instant!)")
                return cached
            else:
                st.warning("⚠️ Cache de mauvaise qualité détecté, régénération...")
                del st.session_state[f"cache_{cache_key}"]

        # 2. Vérifier fichier JSON local
        course = get_course(subject)
        if course and _is_quality_content(course):
            st.success("✅ Formation récupérée des données locales (rapide!)")
            st.session_state[f"cache_{cache_key}"] = course
            return course
        elif course:
            st.warning("⚠️ Données locales de mauvaise qualité détectées (contenu répétitif). Régénération...")
            # Ne pas retourner le contenu poubelle

    # Domaine inconnu ou forcé → Génération Itérative (Multi-Step)
    st.warning(f"🚀 **⚠️ CPU-ONLY MODE** : Génération en cours... (~2-3 min)")
    st.info(f"💡 Conseil : Patientez, la connexion reste active grâce au heartbeat.")

    # ── Heartbeat placeholder (partagé pour toute la génération) ──
    heartbeat_ph = st.empty()

    # 1. Génération du plan (RÉDUIT à 3 chapitres pour CPU)
    full_plan = _run_with_heartbeat(
        lambda: engine.get_plan(subject),
        heartbeat_ph,
        label="📍 Élaboration du plan pédagogique"
    )
    # Limite à 3 chapitres sur CPU local pour éviter les timeouts, sinon 5 chapitres
    max_chaps = 3 if engine.device == "cpu" and engine.api_provider == "local" else 5
    plan = full_plan[:max_chaps] if len(full_plan) > max_chaps else full_plan
    heartbeat_ph.success(f"✅ Plan généré : {len(plan)} chapitres")

    # 2. Expansion de chaque chapitre (avec heartbeat par chapitre)
    chapters_data = []
    progress_bar = st.progress(0)
    status_container = st.empty()

    for i, title in enumerate(plan):
        remaining = len(plan) - i
        status_container.warning(f"⏱️ ~{remaining * 30}s restants | Chapitre {i+1}/{len(plan)}")

        category = _get_category(subject)

        # ── Heartbeat pour expand_topic (le plus long : 30-60s sur CPU) ──
        ch_heartbeat = st.empty()
        content = _run_with_heartbeat(
            lambda t=title, s=subject, l=level, c=category: engine.expand_topic(t, s, l, category=c),
            ch_heartbeat,
            label=f"✍️ Chapitre {i+1}/{len(plan)} : {title}"
        )
        ch_heartbeat.empty()

        # Extraction intelligente des concepts
        concepts = [w.strip() for w in re.findall(r"[*]([^*]+)[*]", content)[:5]]

        # ── Heartbeat pour make_exercises ──
        ex_heartbeat = st.empty()
        exercises = _run_with_heartbeat(
            lambda t=title, s=subject: engine.make_exercises(t, s, nb=1),
            ex_heartbeat,
            label=f"🏋️ Exercices chapitre {i+1}"
        )
        ex_heartbeat.empty()

        chapters_data.append({
            "title": title,
            "objectives": [f"Comprendre : {title}", f"Maîtriser les enjeux de {category}"],
            "key_concepts": concepts if concepts else [title, subject],
            "sections": [{"title": "Cours", "content": content, "code": ""}],
            "exercises": exercises,
            "common_errors": []
        })
        progress_bar.progress((i + 1) / len(plan))

    status_container.success(f"✅ {len(plan)} chapitres générés")

    # 3. Génération du Quiz Final (avec heartbeat)
    quiz_heartbeat = st.empty()
    generated_quiz = _run_with_heartbeat(
        lambda: engine.make_quiz(subject, nb=5),
        quiz_heartbeat,
        label="📝 Génération du quiz final"
    )
    quiz_heartbeat.empty()

    # 4. Génération des ressources par l'IA (avec heartbeat)
    generated_resources = {}
    try:
        res_heartbeat = st.empty()
        generated_resources = _run_with_heartbeat(
            lambda: engine.get_resources(subject),
            res_heartbeat,
            label="📚 Recherche de ressources"
        )
        res_heartbeat.empty()
    except:
        st.warning("⚠️ Ressources skippées (CPU limité)")

    data = {
        "title":       f"Formation {subject.title()}",
        "icon":        "🤖",
        "domain":      category.title(),
        "prereqs":     level,
        "description": f"Formation complète et riche sur {subject}, incluant cours, exercices et quiz.",
        "careers":     [f"Expert en {subject.title()}"],
        "chapters":    chapters_data,
        "resources":   generated_resources,
        "quiz":        generated_quiz,
        "schedule":    []
    }

    # ── Sauvegarde automatique ──
    try:
        category = _get_category(subject)
        json_dir = Path("data/formations_json") / category
        json_dir.mkdir(parents=True, exist_ok=True)

        file_name = f"{subject.lower().replace(' ', '_')}.json"
        save_path = json_dir / file_name

        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # ── Post-traitement (Enrichissement Bibliothèque) ──
        data = engine._post_process(data, subject)
        
        COURSES[subject.lower().strip()] = data
        st.success(f"✅ Formation sauvegardée et enrichie !")

    except Exception as e:
        print(f"[Warning] Sauvegarde échouée : {e}")

    # Cache dans session_state
    st.session_state[f"cache_{cache_key}"] = data
    return data


# ══════════════════════════════════════════════════════════════════════════
# TAB 1 — GÉNÉRER / COURS COMPLET
# ══════════════════════════════════════════════════════════════════════════
def tab_formation(engine: LLMEngine, pdf: PDFGenerator, level: str, days: int, temp: float, force_ai: bool) -> None:
    st.markdown("## 📚 Générer une Formation")
    st.caption("Entrez un sujet et choisissez votre mode de sortie.")

    col1, col2 = st.columns([3, 1])
    with col1:
        subject_raw = st.text_input(
            "Sujet de la formation",
            placeholder="Ex : Python, Machine Learning, Django, Marketing…",
            key="subject_input",
        )
    with col2:
        mode = st.selectbox(
            "Mode",
            ["📖 Cours Complet", "🏋️ Exercices", "❓ Quiz", "🗓️ Plan", "📚 PDFs par Chapitre"],
        )

    # 1. Gestion prioritaire du bouton "Régénérer" (haute densité)
    if st.session_state.get("force_regen"):
        st.session_state["force_regen"] = False
        subj_to_regen = st.session_state.get("last_subject")
        if subj_to_regen:
            with st.status(f"🛠️ Régénération de '{subj_to_regen}' en haute densité...", expanded=True) as status:
                data = _build_formation_data(subj_to_regen, level, days, engine, force=True)
                st.session_state["last_subject"] = subj_to_regen
                st.session_state["last_data"] = data
                status.update(label="✅ Régénération terminée !", state="complete")
            st.rerun()

    if not subject_raw.strip() and not st.session_state.get("last_data"):
        st.info("💡 Sujets disponibles : " + ", ".join(list_subjects()[:8]) + "…")
        return

    subject = subject_raw.strip().lower()
    # Résolution alias + fuzzy matching
    matched = fuzzy_match(subject)
    if matched and matched != subject:
        subject = matched
        st.caption(f"🔍 Domaine détecté : **{subject}**")



    if st.button("🚀 Générer", type="primary"):
        with st.spinner(f"Génération de la formation **{subject}**…"):
            data = _build_formation_data(subject, level, days, engine)
            st.session_state["last_subject"] = subject
            st.session_state["last_data"]    = data

    data = st.session_state.get("last_data")
    if not data:
        return

    subj = st.session_state.get("last_subject", subject_raw)

    # ── Affichage selon le mode ────────────────────────────────────────
    if "Cours" in mode:
        _display_course(subj, data)
        pdf_bytes = pdf.course(subj, level, days, data)
        st.download_button("📥 Télécharger le cours (PDF)", data=pdf_bytes,
                           file_name=f"cours_{subj.replace(' ','_')}.pdf",
                           mime="application/pdf", type="primary")

        # Export PPTX (PowerPoint)
        try:
            pptx_gen = get_pptx()
            pptx_bytes = pptx_gen.create_presentation(subj, level, data)
            st.download_button("📊 Télécharger les Slides (PPTX)", data=pptx_bytes,
                               file_name=f"presentation_{subj.replace(' ','_')}.pptx",
                               mime="application/vnd.openxmlformats-officedocument.presentationml.presentation")
        except Exception as e:
            st.error(f"Erreur export PPTX : {e}. Assurez-vous que 'python-pptx' est installé.")

    elif "Exercices" in mode:
        _display_exercises(subj, data)
        pdf_bytes = pdf.exercises(subj, level, data)
        st.download_button("📥 Télécharger les exercices (PDF)", data=pdf_bytes,
                           file_name=f"exercices_{subj.replace(' ','_')}.pdf",
                           mime="application/pdf", type="primary")

    elif "Quiz" in mode:
        _display_quiz(subj, data, engine)
        pdf_bytes = pdf.quiz(subj, level, data)
        st.download_button("📥 Télécharger le quiz (PDF)", data=pdf_bytes,
                           file_name=f"quiz_{subj.replace(' ','_')}.pdf",
                           mime="application/pdf")

    elif "Plan" in mode:
        _display_plan(subj, data)
        pdf_bytes = pdf.plan(subj, level, days, data)
        st.download_button("📥 Télécharger le plan (PDF)", data=pdf_bytes,
                           file_name=f"plan_{subj.replace(' ','_')}.pdf",
                           mime="application/pdf")

    elif "PDFs par Chapitre" in mode:
        _display_chapter_pdfs(subj, level, data, pdf)


def _display_course(subject: str, data: dict) -> None:
    # Support bilingue pour les clés (compatibilité avec les 76 JSON)
    title = data.get("title") or data.get("titre") or subject
    chapters = data.get("chapters") or data.get("chapitres") or []
    quiz_items = data.get("quiz") or data.get("quiz_global") or []
    
    st.markdown(f"## 📖 {title}")
    
    c1, c2 = st.columns([4, 1])
    with c2:
        if st.button("♻️ Régénérer", help="Réécrire cette formation avec l'IA haute densité"):
            st.session_state["force_regen"] = True
            st.rerun()

    meta_cols = st.columns(3)
    meta_cols[0].metric("Chapitres",  len(chapters))
    
    # Calcul des exercices total
    total_ex = 0
    for ch in chapters:
        exs = ch.get("exercises") or ch.get("exercices") or ch.get("exercice") or []
        if isinstance(exs, dict): exs = [exs]
        total_ex += len(exs)
        
    meta_cols[1].metric("Exercices",  total_ex)
    meta_cols[2].metric("Quiz",       len(quiz_items))
    
    # ── Affichage des Ressources Premium ──
    ressources_raw = data.get("ressources") or data.get("resources") or []
    
    # Normalisation si c'est un dictionnaire (format IA)
    ressources = []
    if isinstance(ressources_raw, dict):
        for r_cat, items in ressources_raw.items():
            for item in items:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    ressources.append({"type": r_cat, "titre": item[0], "url": item[1]})
                elif isinstance(item, dict):
                    ressources.append(item)
    elif isinstance(ressources_raw, list):
        ressources = [r for r in ressources_raw if isinstance(r, dict)]

    if ressources:
        st.markdown("### 💎 Ressources de Qualité")
        res_cols = st.columns(len(ressources) if len(ressources) < 4 else 4)
        for idx, res in enumerate(ressources):
            col_idx = idx % 4
            with res_cols[col_idx]:
                r_type = str(res.get("type", "link")).lower()
                r_title = res.get("titre") or res.get("title") or "Ressource"
                r_url = res.get("url", "#")
                
                icon = "🔗"
                if "livre" in r_type: icon = "📚"
                elif "video" in r_type or "youtube" in r_type: icon = "🎬"
                elif "doc" in r_type: icon = "📄"
                
                st.markdown(f"{icon} **[{r_title}]({r_url})**")
                if res.get("description"):
                    st.caption(res["description"])
                    
    st.markdown("---")

    for i, ch in enumerate(chapters, 1):
        ch_title = ch.get("title") or ch.get("titre") or f"Chapitre {i}"
        with st.expander(f"Chapitre {i} — {ch_title}", expanded=(i == 1)):
            objs = ch.get("objectives") or ch.get("objectifs") or []
            if objs:
                st.markdown("**🎯 Objectifs :**")
                for obj in objs:
                    st.markdown(f"  ✅ {obj}")
            
            concepts = ch.get("key_concepts") or ch.get("points_cles") or []
            if concepts:
                st.markdown("**🔑 Concepts clés :** " + " · ".join(concepts))
            st.markdown("---")
            
            secs = ch.get("sections") or []
            for j, sec in enumerate(secs, 1):
                sec_title = sec.get("title") or sec.get("titre") or f"Section {j}"
                st.markdown(f"### {i}.{j} — {sec_title}")
                st.markdown(sec.get("content") or sec.get("contenu") or "")
                if sec.get("code"):
                    st.code(sec["code"], language="python")
            
            errs = ch.get("common_errors") or ch.get("erreurs_frequentes") or []
            for err in errs:
                st.warning(f"⚠️ {err}")


def _display_exercises(subject: str, data: dict) -> None:
    st.markdown(f"## 🏋️ Exercices — {subject.upper()}")
    show_sol = st.toggle("👁️ Afficher les solutions", value=False)
    diff_color = {"Débutant": "green", "Intermédiaire": "orange", "Avancé": "red", "Expert": "violet"}
    num = 0
    chapters = data.get("chapters") or data.get("chapitres") or []
    for i, ch in enumerate(chapters, 1):
        ch_title = ch.get("title") or ch.get("titre") or f"Chapitre {i}"
        st.markdown(f"### {ch_title}")
        exs = ch.get("exercises") or ch.get("exercices") or ch.get("exercice") or []
        if isinstance(exs, dict): exs = [exs]
        for ex in exs:
            num += 1
            diff = ex.get("difficulty", "Débutant")
            col1, col2, col3 = st.columns([5, 1, 1])
            col1.markdown(f"**Exercice {num} — {ex['title']}**")
            col2.markdown(f":{diff_color.get(diff, 'blue')}[{diff}]")
            col3.markdown(f"⏱ {ex.get('duration', '?')}")
            st.markdown(ex.get("statement", ""))
            if ex.get("hint"):
                st.info(f"💡 **Indice :** {ex['hint']}")
            if show_sol:
                st.code(ex.get("solution", ""), language="python")
            st.markdown("---")


def _display_quiz(subject: str, data: dict, engine: LLMEngine) -> None:
    st.markdown(f"## ❓ Quiz — {subject.upper()}")
    quiz_items = data.get("quiz", [])

    if not quiz_items:
        st.info("Génération du quiz par l'IA…")
        quiz_items = engine.make_quiz(subject, 5)

    key = f"quiz_show_{subject}"
    if key not in st.session_state:
        st.session_state[key] = [False] * len(quiz_items)

    for k, item in enumerate(quiz_items):
        q = item[0] if isinstance(item, tuple) else item.get("question", f"Question {k+1}")
        r = item[1] if isinstance(item, tuple) else item.get("answer", "")
        st.markdown(f"**Q{k+1}. {q}**")
        if st.button(f"Voir la réponse", key=f"qz_{k}_{subject}"):
            st.session_state[key][k] = True
        if st.session_state[key][k]:
            st.success(f"✅ {r}")
        st.markdown("---")


def _display_plan(subject: str, data: dict) -> None:
    st.markdown(f"## 🗓️ Plan de Formation — {subject.upper()}")
    st.info(data.get("description", ""))
    schedule = data.get("schedule", [])
    if schedule:
        for row in schedule:
            if isinstance(row, (list, tuple)):
                jour, theme = row[0], row[1] if len(row) > 1 else ""
                skills = ", ".join(row[2]) if len(row) > 2 else ""
                c1, c2, c3 = st.columns([1, 4, 3])
                c1.markdown(f"**{jour}**")
                c2.markdown(theme)
                c3.markdown(f"`{skills}`" if skills else "")


def _display_chapter_pdfs(subject: str, level: str, data: dict, pdf: PDFGenerator) -> None:
    st.markdown(f"## 📚 PDFs par Chapitre — {subject.upper()}")
    chapters = data.get("chapters", [])

    # Bouton ZIP global
    if st.button("📦 Télécharger tout en ZIP"):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for i, ch in enumerate(chapters, 1):
                ch_pdf = pdf.chapter(subject, level, i, ch)
                fname  = f"ch{i:02d}_{ch['title'][:30].replace(' ','_')}.pdf"
                zf.writestr(fname, ch_pdf)
        buf.seek(0)
        st.download_button("⬇️ Télécharger le ZIP", data=buf.getvalue(),
                           file_name=f"{subject}_chapitres.zip",
                           mime="application/zip", type="primary")

    st.markdown("---")
    for i, ch in enumerate(chapters, 1):
        col1, col2 = st.columns([4, 1])
        col1.markdown(f"**Chapitre {i} — {ch['title']}**")
        with col2:
            ch_pdf = pdf.chapter(subject, level, i, ch)
            st.download_button(f"📥 PDF Ch.{i}", data=ch_pdf,
                               file_name=f"ch{i}_{subject}.pdf",
                               mime="application/pdf",
                               key=f"ch_pdf_{i}_{subject}")


# ══════════════════════════════════════════════════════════════════════════
# TAB 2 — CHAT IA
# ══════════════════════════════════════════════════════════════════════════
def tab_chat(engine: LLMEngine, voice: VoiceAssistant) -> None:
    st.markdown("## 💬 Chat IA")

    col_role, col_clear = st.columns([3, 1])
    with col_role:
        role = st.selectbox("Rôle de l'IA",
                            ["expert", "tuteur", "debutant", "socratique"],
                            format_func=lambda r: {
                                "expert":     "🧠 Expert technique",
                                "tuteur":     "🎓 Tuteur pédagogique",
                                "debutant":   "👶 Très simplifié",
                                "socratique": "🤔 Méthode socratique",
                            }[r])
    with col_clear:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑️ Effacer"):
            st.session_state["chat_history"] = []
            st.rerun()

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    # Affichage historique
    _render_chat_history(st.session_state["chat_history"])

    # Suggestions initiales
    if not st.session_state["chat_history"]:
        _chat_suggestions(engine, voice)

    # Zone saisie
    col_input, col_send, col_mic = st.columns([7, 1, 1])
    with col_input:
        question = st.text_input("", placeholder="Posez votre question…",
                                 label_visibility="collapsed", key="chat_input")
    with col_send:
        send = st.button("📤", type="primary")
    with col_mic:
        mic_btn = st.button("🎤", disabled=not voice.stt_ok)

    if (send and question.strip()) or (question.strip() and question.endswith("\n")):
        _process_chat(question.strip(), role, engine, voice)

    if mic_btn:
        with st.status("🎤 Écoute…"):
            heard = voice.listen(6)
        if heard:
            st.caption(f"🎤 Reconnu : *{heard}*")
            _process_chat(heard, role, engine, voice)
        else:
            st.warning("😕 Rien entendu. Réessayez.")

    # Rendu de l'audio si présent (autoplay + visibilité)
    if st.session_state.get("last_audio"):
        with st.chat_message("assistant", avatar="🔊"):
            st.write("*(Lecture audio automatique...)*")
            st.audio(st.session_state["last_audio"], format="audio/mp3", autoplay=True)
        # On garde le fichier mais on réinitialise l'état pour ne pas le rejouer à chaque refresh
        st.session_state["last_audio"] = None


def _save_feedback(content: str, rating: str):
    """Enregistre le feedback pour le RLHF (Human in the loop)"""
    feedback_file = Path("data/rlhf_feedback.json")
    feedback_file.parent.mkdir(parents=True, exist_ok=True)
    
    data = []
    if feedback_file.exists():
        with open(feedback_file, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except:
                pass
    
    data.append({
        "timestamp": datetime.now().isoformat(),
        "content": content[:200],
        "rating": rating
    })
    
    with open(feedback_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _render_chat_history(history: list[dict]) -> None:
    for i, msg in enumerate(history[-12:]):
        is_user = msg["role"] == "user"
        bg      = "#1e3a5f" if is_user else "#1a2e1a"
        align   = "flex-end" if is_user else "flex-start"
        name    = "👤 Vous" if is_user else "🤖 SkillFlow IA"
        st.markdown(
            f"<div style='display:flex;justify-content:{align};margin:5px 0;'>"
            f"<div style='background:{bg};border-radius:14px;padding:12px 18px;max-width:85%;'>"
            f"<div style='color:#94a3b8;font-size:11px;margin-bottom:5px;font-weight:700;'>{name}</div>"
            f"<div style='color:#e2e8f0;font-size:14px;line-height:1.6;'>{msg['content']}</div>"
            f"</div></div>",
            unsafe_allow_html=True,
        )
        # --- HUMAN IN THE LOOP (RLHF) ---
        if not is_user:
            col1, col2, col3, col4 = st.columns([7, 1, 1, 1])
            with col2:
                st.caption("RLHF Feedback:")
            with col3:
                if st.button("👍", key=f"up_{i}", help="Entraîner l'IA : Bonne réponse"):
                    _save_feedback(msg["content"], "good")
                    st.toast("✅ Feedback positif (DPO) enregistré !")
            with col4:
                if st.button("👎", key=f"down_{i}", help="Entraîner l'IA : Mauvaise réponse"):
                    _save_feedback(msg["content"], "bad")
                    st.toast("❌ Feedback négatif (DPO) enregistré.")



def _chat_suggestions(engine: LLMEngine, voice: VoiceAssistant) -> None:
    suggestions = [
        "Explique le machine learning en 3 points",
        "Comment créer une API REST en Python ?",
        "Différence entre CNN et RNN ?",
        "Comment fonctionne Docker ?",
    ]
    st.markdown("**💡 Suggestions :**")
    cols = st.columns(2)
    for i, sugg in enumerate(suggestions):
        with cols[i % 2]:
            if st.button(f"💭 {sugg}", key=f"sugg_{i}", use_container_width=True):
                _process_chat(sugg, "expert", engine, voice)


def _process_chat(question: str, role: str, engine: LLMEngine, voice: VoiceAssistant) -> None:
    history = st.session_state.get("chat_history", [])
    context = "\n".join(
        f"{'U' if m['role']=='user' else 'A'}: {m['content']}"
        for m in history[-4:]
    )
    st.session_state["chat_history"].append({"role": "user", "content": question})
    with st.status("🧠 Réflexion…"):
        answer = engine.chat(question, context=context, role=role)
    st.session_state["chat_history"].append({"role": "assistant", "content": answer})
    # Génération audio pour le navigateur
    st.session_state["last_audio"] = voice.generate_audio_file(answer)
    st.rerun()


# ══════════════════════════════════════════════════════════════════════════
# TAB 3 — FLASHCARDS
# ══════════════════════════════════════════════════════════════════════════
def tab_flashcards() -> None:
    st.markdown("## 🃏 Flashcards — Algorithme de Leitner")

    data    = st.session_state.get("last_data")
    subject = st.session_state.get("last_subject", "general")
    key     = f"fc_{subject}"

    if key not in st.session_state:
        fc = FlashcardSystem()
        # Importer depuis les données du cours
        if data:
            for ch in data.get("chapters", []):
                for sec in ch.get("sections", []):
                    fc.add(
                        f"Qu'est-ce que {sec['title']} ?",
                        sec.get("content", "")[:200],
                        ch["title"],
                    )
                for ex in ch.get("exercises", []):
                    fc.add(ex["title"], ex.get("statement", "")[:150], ch["title"])
                for c in ch.get("key_concepts", []):
                    fc.add(f"Définissez le concept : {c}", f"Concept clé de {ch['title']}", ch["title"])
        st.session_state[key] = fc

    fc = st.session_state[key]
    tab_rev, tab_create, tab_stats = st.tabs(["🔄 Révision", "➕ Créer", "📊 Statistiques"])

    # ── Révision ──────────────────────────────────────────────────────────
    with tab_rev:
        due = fc.due_cards()
        stats = fc.stats

        if stats["total"] > 0:
            st.progress(stats["pct"] / 100,
                        text=f"🏆 {stats['mastered']}/{stats['total']} maîtrisées ({stats['pct']}%)")

        if not due:
            st.success("🎉 Toutes les cartes sont à jour !")
            if st.button("🔄 Réinitialiser les intervalles"):
                fc.reset()
                st.rerun()
        else:
            idx_k = f"fc_idx_{subject}"
            if idx_k not in st.session_state:
                st.session_state[idx_k] = 0
            idx = min(st.session_state[idx_k], len(due) - 1)
            card = due[idx]

            BOX_COLORS = {1: "#ef4444", 2: "#f97316", 3: "#eab308", 4: "#22c55e", 5: "#3b82f6"}
            bc = BOX_COLORS.get(card.box, "#6366f1")

            # Navigation
            n1, n2, n3 = st.columns([1, 6, 1])
            with n1:
                if st.button("⬅️", key=f"fc_prev_{idx}_{subject}"):
                    st.session_state[idx_k] = (idx - 1) % len(due)
                    st.session_state[f"fc_show_{subject}"] = False
                    st.rerun()
            with n2:
                # On s'assure que idx+1 est bien calculé et affiché
                current_num = idx + 1
                total_due = len(due)
                st.markdown(
                    f"<div style='text-align:center;color:#94a3b8;font-size:13px;'>"
                    f"Carte <b style='color:white'>{current_num}</b> / {total_due} · "
                    f"📦 Boîte <b style='color:{bc}'>{card.box}</b> / 5</div>",
                    unsafe_allow_html=True,
                )
            with n3:
                if st.button("➡️", key=f"fc_next_{idx}_{subject}"):
                    st.session_state[idx_k] = (idx + 1) % len(due)
                    st.session_state[f"fc_show_{subject}"] = False
                    st.rerun()

            # Carte question
            st.markdown(
                f"<div style='background:{bc}15;border:2px solid {bc};border-radius:14px;"
                f"padding:26px;margin:10px 0;min-height:110px;'>"
                f"<div style='color:{bc};font-size:10px;font-weight:700;"
                f"text-transform:uppercase;letter-spacing:2px;margin-bottom:10px;'>"
                f"❓ {card.chapter or 'Général'}</div>"
                f"<div style='color:white;font-size:18px;font-weight:600;line-height:1.5;'>"
                f"{card.question}</div></div>",
                unsafe_allow_html=True,
            )

            show_k = f"fc_show_{subject}"
            if show_k not in st.session_state:
                st.session_state[show_k] = False

            if not st.session_state[show_k]:
                if st.button("🔍 Voir la réponse", use_container_width=True, type="primary",
                             key=f"fc_reveal_{idx}"):
                    st.session_state[show_k] = True
                    st.rerun()
            else:
                st.markdown(
                    f"<div style='background:#1e293b;border:1px solid #334155;border-radius:10px;"
                    f"padding:18px;margin:8px 0;'>"
                    f"<div style='color:#94a3b8;font-size:10px;margin-bottom:6px;font-weight:700;'>"
                    f"✅ RÉPONSE</div>"
                    f"<div style='color:#e2e8f0;font-size:14px;line-height:1.6;'>{card.answer}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("✅ Je savais !", use_container_width=True,
                                 type="primary", key=f"fc_ok_{idx}"):
                        fc.answer(card.id, True)
                        st.session_state[show_k] = False
                        st.session_state[idx_k] = (idx + 1) % max(1, len(due))
                        st.balloons()
                        st.rerun()
                with c2:
                    if st.button("❌ Je ne savais pas", use_container_width=True,
                                 key=f"fc_no_{idx}"):
                        fc.answer(card.id, False)
                        st.session_state[show_k] = False
                        st.session_state[idx_k] = (idx + 1) % max(1, len(due))
                        st.rerun()

    # ── Créer ─────────────────────────────────────────────────────────────
    with tab_create:
        st.markdown("### ➕ Ajouter une carte")
        col1, col2 = st.columns(2)
        with col1:
            nq = st.text_area("❓ Question", height=100, key=f"fc_nq_{subject}",
                               placeholder="Ex : Quelle est la différence entre X et Y ?")
        with col2:
            na = st.text_area("✅ Réponse", height=100, key=f"fc_na_{subject}",
                               placeholder="Réponse complète et claire…")
        nc = st.text_input("📚 Chapitre (optionnel)", key=f"fc_nc_{subject}", value="")
        if st.button("➕ Ajouter", type="primary", key=f"fc_add_btn_{subject}"):
            if nq.strip() and na.strip():
                fc.add(nq.strip(), na.strip(), nc.strip())
                st.success(f"✅ Carte ajoutée ! ({fc.stats['total']} cartes au total)")
                st.rerun()
            else:
                st.warning("Remplissez la question ET la réponse.")

    # ── Stats ─────────────────────────────────────────────────────────────
    with tab_stats:
        s = fc.stats
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("📚 Total",       s["total"])
        c2.metric("📅 À réviser",   s["due"])
        c3.metric("🏆 Maîtrisées",  s["mastered"])
        c4.metric("📈 Taux",        f"{s['pct']}%")

        st.markdown("### 📦 Répartition par boîte (Leitner)")
        BOX_COLORS = {1: "#ef4444", 2: "#f97316", 3: "#eab308", 4: "#22c55e", 5: "#3b82f6"}
        for box_num, nb in s["by_box"].items():
            if nb > 0:
                pct = int(nb / max(1, s["total"]) * 100)
                c   = BOX_COLORS[box_num]
                lbl = fc.box_labels[box_num]
                st.markdown(
                    f"<div style='display:flex;align-items:center;gap:12px;margin:6px 0;'>"
                    f"<span style='color:{c};font-weight:700;width:110px;font-size:12px;'>"
                    f"📦 {lbl}</span>"
                    f"<div style='flex:1;background:#1e293b;border-radius:6px;height:18px;'>"
                    f"<div style='background:{c};width:{pct}%;height:18px;border-radius:6px;'></div>"
                    f"</div>"
                    f"<span style='color:white;font-size:12px;width:60px;'>{nb} ({pct}%)</span>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

        st.info(
            "💡 **Algorithme de Leitner** : réponse correcte → monte d'une boîte. "
            "Incorrecte → retourne en boîte 1. Boîte 5 = maîtrisé à vie (révision mensuelle)."
        )


# ══════════════════════════════════════════════════════════════════════════
# TAB 4 — TUTEUR SOCRATIQUE
# ══════════════════════════════════════════════════════════════════════════
def tab_tutor(engine: LLMEngine) -> None:
    st.markdown("## 🎓 Tuteur Socratique")
    st.info("🧠 Le tuteur vous guide par questions plutôt que réponses directes.")

    data    = st.session_state.get("last_data")
    subject = st.session_state.get("last_subject", "général")
    key     = f"tutor_{subject}"

    if key not in st.session_state:
        st.session_state[key] = SocraticTutor()
    tutor = st.session_state[key]

    # Récupérer les concepts disponibles
    concepts = []
    if data:
        concepts = [ch["title"] for ch in data.get("chapters", [])]
        concepts += [c for ch in data.get("chapters", []) for c in ch.get("key_concepts", [])]
    if not concepts:
        concepts = [subject, "Machine Learning", "Python", "Deep Learning"]

    concept = st.selectbox("📌 Concept à étudier :", list(dict.fromkeys(concepts)))

    hist_k = f"tutor_hist_{subject}"
    if hist_k not in st.session_state:
        q0 = tutor.next_question(concept)
        st.session_state[hist_k] = [{"role": "assistant", "content": q0}]

    _render_chat_history(st.session_state[hist_k])

    answer = st.text_area("Votre réponse :", height=100, key=f"tutor_ans_{concept}")
    if st.button("📤 Envoyer", type="primary") and answer.strip():
        st.session_state[hist_k].append({"role": "user", "content": answer})
        result = tutor.evaluate(concept, answer)
        feedback = result["feedback"] + f"\n\n❓ **Prochaine question :** {result['next_question']}"
        st.session_state[hist_k].append({"role": "assistant", "content": feedback})
        st.rerun()

    # Progression
    if tutor.mastered:
        st.markdown(f"**✅ Concepts maîtrisés :** {', '.join(tutor.mastered)}")
    if st.button("🔄 Réinitialiser le tuteur"):
        tutor.reset()
        del st.session_state[hist_k]
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════
# TAB 5 — NOTEBOOK
# ══════════════════════════════════════════════════════════════════════════
def tab_notebook() -> None:
    st.markdown("## 📓 Notebook Personnel")
    subject = st.session_state.get("last_subject", "général")
    data    = st.session_state.get("last_data")
    key     = f"notebook_{subject}"

    if key not in st.session_state:
        st.session_state[key] = Notebook(subject)
    nb = st.session_state[key]

    t1, t2, t3 = st.tabs(["📋 Résumé cours", "✏️ Mes notes", "🔑 Points clés"])

    with t1:
        if data:
            st.info(data.get("description") or data.get("introduction") or "")
            chapters = data.get("chapters") or data.get("chapitres") or []
            for i, ch in enumerate(chapters, 1):
                ch_title = ch.get("title") or ch.get("titre") or f"Chapitre {i}"
                with st.expander(f"{ch_title}", expanded=(i == 1)):
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.markdown("**🎯 Objectifs :**")
                        for obj in ch.get("objectives", []):
                            st.markdown(f"  ✅ {obj}")
                    with col2:
                        st.markdown("**🔑 Concepts :**")
                        for c in ch.get("key_concepts", []):
                            st.code(c, language=None)
        else:
            st.info("Générez d'abord une formation dans l'onglet 📚.")

    with t2:
        col1, col2 = st.columns([2, 1])
        with col1:
            title_n  = st.text_input("📌 Titre", key=f"nb_t_{subject}")
            content_n = st.text_area("📝 Note", height=130, key=f"nb_c_{subject}",
                                      placeholder="Résumés, questions, remarques…")
        with col2:
            chapters = (data.get("chapters") or data.get("chapitres") or []) if data else []
            ch_opts = ["Général"] + ([(ch.get("title") or ch.get("titre") or f"Ch {i}")[:30] for i, ch in enumerate(chapters, 1)] if data else [])
            ch_ref  = st.selectbox("📚 Chapitre", ch_opts, key=f"nb_ch_{subject}")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("💾 Sauvegarder", type="primary"):
                if title_n and content_n:
                    nb.add(title_n, content_n, ch_ref)
                    st.success("✅ Note sauvegardée !")
                    st.rerun()

        if nb.notes:
            st.markdown(f"**{len(nb.notes)} note(s) :**")
            for note in nb.notes:
                with st.expander(f"📝 {note.title}"):
                    st.markdown(note.content)
                    st.caption(note.created.strftime("%d/%m/%Y %H:%M"))
                    if st.button("🗑️ Supprimer", key=f"del_{note.id}"):
                        nb.delete(note.id)
                        st.rerun()

            md_export = nb.export_markdown()
            st.download_button("📥 Exporter en Markdown", data=md_export,
                               file_name=f"notes_{subject}.md", mime="text/markdown")

    with t3:
        if data:
            COLS = ["#4CAF50", "#2196F3", "#FF9800", "#E91E63", "#9C27B0", "#00BCD4"]
            chapters = data.get("chapters") or data.get("chapitres") or []
            for i, ch in enumerate(chapters, 1):
                ch_title = ch.get("title") or ch.get("titre") or f"Chapitre {i}"
                st.markdown(f"**Chapitre {i} — {ch_title}**")
                cles = ch.get("key_concepts", [])
                if cles:
                    n    = min(4, len(cles))
                    cols = st.columns(n)
                    for j, cle in enumerate(cles):
                        c = COLS[j % len(COLS)]
                        with cols[j % n]:
                            st.markdown(
                                f"<div style='background:{c}22;border:1px solid {c};"
                                f"border-radius:8px;padding:10px;text-align:center;"
                                f"color:{c};font-weight:bold;font-family:monospace;"
                                f"font-size:13px;'>{cle}</div>",
                                unsafe_allow_html=True,
                            )
                st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════
# TAB 6 — RESSOURCES
# ══════════════════════════════════════════════════════════════════════════
def tab_resources() -> None:
    st.markdown("## 📚 Ressources d'Apprentissage")
    subject  = st.session_state.get("last_subject", "")
    data     = st.session_state.get("last_data")
    
    # 1. On regarde si le JSON de la formation contient des ressources
    resources = data.get("resources") if data else {}
    
    # 2. Sinon on regarde dans la base de données statique
    if not resources:
        resources = get_resources(subject) if subject else {}

    if not resources and subject:
        st.info(f"💡 Pas de ressources spécifiques pour **{subject}**, mais voici des liens utiles pour commencer :")
        resources = {
            "youtube": [("Rechercher des tutoriels sur YouTube", f"https://www.youtube.com/results?search_query={subject}")],
            "docs":    [("Rechercher de la documentation", f"https://www.google.com/search?q={subject}+documentation")],
            "github":  [("Rechercher des projets sur GitHub", f"https://github.com/search?q={subject}")],
            "courses": [("Udemy (Plateforme)", "https://www.udemy.com/"), ("Coursera (Cours)", "https://www.coursera.org/")],
        }
    elif not resources:
        st.warning("Choisissez d'abord un sujet ou générez une formation pour voir les ressources.")
        return

    ICONS = {
        "youtube":  ("▶️ YouTube",       "#FF0000"),
        "docs":     ("📖 Documentation", "#2196F3"),
        "github":   ("🐙 GitHub",        "#6366F1"),
        "courses":  ("🎓 Cours",          "#4CAF50"),
        "books":    ("📚 Livres",         "#FF9800"),
        "practice": ("🏋️ Pratique",      "#9C27B0"),
    }

    for cat, (label, color) in ICONS.items():
        items = resources.get(cat, [])
        if not items:
            continue
        st.markdown(f"### {label}")
        for item in items:
            if isinstance(item, dict):
                name = item.get("titre") or item.get("title") or "Ressource"
                url = item.get("url") or "#"
            elif isinstance(item, (list, tuple)) and len(item) >= 2:
                name, url = item[0], item[1]
            else:
                name, url = str(item), "#"
                
            st.markdown(
                f"<a href='{url}' target='_blank' style='text-decoration:none;'>"
                f"<div style='background:#0f172a;border:1px solid {color}40;"
                f"border-left:4px solid {color};border-radius:8px;padding:12px 16px;margin:6px 0;"
                f"color:#e2e8f0;font-size:14px;transition:all .2s;'>"
                f"<span style='color:{color};font-weight:700;'>→</span> {name}"
                f"</div></a>",
                unsafe_allow_html=True,
            )
        st.markdown("")


# ══════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════
def main() -> None:
    _inject_css()

    # Header
    st.markdown("""
    <div class="sf-header">
        <h1>⬡ SkillFlow Formation IA</h1>
        <p>Moteur PyTorch · Vocal Offline · 5 Modes PDF · Flashcards Leitner · Tuteur Socratique</p>
    </div>
    """, unsafe_allow_html=True)

    # Chargement ressources
    with st.spinner("⏳ Chargement du moteur IA…"):
        engine = get_engine_v3()
        voice  = get_voice_v2()
        pdf    = get_pdf()
        pptx   = get_pptx()

    # Sidebar
    level, days, temp, force_ai = _sidebar(engine, voice)

    # Initialiser session_state
    if "chat_history"  not in st.session_state:
        st.session_state["chat_history"]  = []
    if "last_data"     not in st.session_state:
        st.session_state["last_data"]     = None
    if "last_subject"  not in st.session_state:
        st.session_state["last_subject"]  = ""

    # Tabs principaux
    tabs = st.tabs([
        "📚 Formation",
        "💬 Chat IA",
        "🃏 Flashcards",
        "🎓 Tuteur",
        "📓 Notebook",
        "📚 Ressources",
    ])

    with tabs[0]: tab_formation(engine, pdf, level, days, temp, force_ai)
    with tabs[1]: tab_chat(engine, voice)
    with tabs[2]: tab_flashcards()
    with tabs[3]: tab_tutor(engine)
    with tabs[4]: tab_notebook()
    with tabs[5]: tab_resources()

    # ── Gestion des Uploads Automatiques SharePoint (Iframe -> SPFx Parent Bridge) ──
    if st.session_state.get("pending_sharepoint_uploads"):
        uploads = st.session_state["pending_sharepoint_uploads"]
        # Réinitialisation immédiate pour éviter les doublons
        st.session_state["pending_sharepoint_uploads"] = []
        
        for upload in uploads:
            import json
            js_payload = json.dumps(upload)
            
            # Injection JS pour communiquer avec le parent SPFx qui a les tokens de l'utilisateur
            st.components.v1.html(
                f"""
                <script>
                    const payload = {js_payload};
                    console.log("🚀 [Iframe Bridge] Envoi du document vers le parent SharePoint :", payload.fileName);
                    
                    // Envoi au parent immédiat (Streamlit app context)
                    window.parent.postMessage(payload, '*');
                    
                    // Envoi au parent SPFx (Grand-parent si double iframe)
                    if (window.parent && window.parent.parent) {{
                        window.parent.parent.postMessage(payload, '*');
                    }}
                    
                    // Envoi au top level window
                    if (window.top) {{
                        window.top.postMessage(payload, '*');
                    }}
                </script>
                """,
                height=0,
                width=0
            )


if __name__ == "__main__":
    main()
