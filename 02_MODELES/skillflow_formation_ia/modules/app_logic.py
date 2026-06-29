import streamlit as st
import requests
import time
import re
import json
import random
from difflib import SequenceMatcher
from modules.voice import parler, ecouter

# ============================================================================
# DONNÉES ET CONSTANTES
# ============================================================================

SUJETS_DATA = {
    "django": {
        "titre": "Django", "domaine": "Web",
        "description": "Framework web Python haute productivité.",
        "competences": ["ORM", "Auth", "Migrations"]
    },
    "python": {
        "titre": "Python", "domaine": "Programmation",
        "description": "Langage polyvalent et puissant."
    },
    "finance": {
        "titre": "Finance", "domaine": "Gestion",
        "description": "Analyse financière et marchés."
    }
}

# ============================================================================
# UTILITAIRES LOGIQUES
# ============================================================================

def similarity(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def trouver_domaine_proche(texte, threshold=0.5):
    t_norm = texte.lower().strip()
    variations = {
        "django": ["django", "diango", "jango"],
        "python": ["python", "pithon", "pyth"],
        "finance": ["finance", "financier", "bourse"],
        "ecommerce": ["ecommerce", "e-commerce", "boutique"]
    }
    best_domaine, best_score = None, threshold
    for domaine, aliases in variations.items():
        for alias in aliases:
            score = similarity(t_norm, alias)
            if score > best_score:
                best_score = score
                best_domaine = domaine
    return best_domaine, best_score

def get_news_fr():
    return ["📰 SkillFlow v2.0 est prêt !", "📰 IA locale ultra-rapide."]

def get_meteo(ville="Paris"):
    return f"🌤️ 22°C à {ville}."

def get_fait():
    return "💡 Python a été créé en 1991."

def traiter_commande_vocale(texte):
    t = texte.lower().strip()
    if any(w in t for w in ["météo", "température"]): return {"action": "meteo", "reponse": get_meteo()}
    if any(w in t for w in ["actualité", "news"]): return {"action": "news", "reponse": "\n".join(get_news_fr())}
    if "fait" in t: return {"action": "fait", "reponse": get_fait()}
    
    domaine, score = trouver_domaine_proche(t)
    if domaine and score >= 0.6:
        info = SUJETS_DATA.get(domaine, {})
        res = f"📚 **{info.get('titre', domaine)}**\n\n{info.get('description', '')}\n\n💡 Générer la formation ?"
        return {"action": "formation", "domaine": domaine, "reponse": res}

    reponse = call_ai_api(texte, contexte=str(st.session_state.get("last_data", ""))[:500])
    return {"action": "ia", "reponse": reponse or "Désolé, je n'ai pas pu traiter cela."}

# ============================================================================
# INTERFACE STREAMLIT
# ============================================================================

def apply_custom_css():
    st.markdown("""
        <style>
        .main { background: #0e1117; color: white; }
        .stButton>button { width: 100%; border-radius: 10px; height: 3em; background: #262730; color: white; border: 1px solid #444; }
        .stButton>button:hover { border-color: #ff4b4b; color: #ff4b4b; }
        .card { padding: 20px; border-radius: 15px; background: #1e1e1e; border: 1px solid #333; margin-bottom: 20px; }
        </style>
    """, unsafe_allow_html=True)

def display_formation_complete(data):
    st.markdown(f"<div class='card'><h2>📚 {data.get('titre', 'Formation')}</h2></div>", unsafe_allow_html=True)
    if "chapitres" in data:
        for ch in data["chapitres"]:
            with st.expander(f"📖 {ch['titre']}"):
                for sec in ch.get("sections", []):
                    # FIX KEYERROR: On gère les dicts et les listes/tuples
                    if isinstance(sec, dict):
                        st.subheader(sec.get("titre", "Section"))
                        st.write(sec.get("contenu", ""))
                        if "code" in sec: st.code(sec["code"])
                    elif isinstance(sec, (list, tuple)):
                        st.subheader(sec[0])
                        st.write(sec[1])
                        if len(sec) > 2 and sec[2]: st.code(sec[2])
    elif "contenu_brut" in data:
        st.markdown(data["contenu_brut"])

def call_ai_api(prompt, contexte=""):
    for host in ["127.0.0.1", "localhost"]:
        try:
            url = f"http://{host}:8001/api/v1/chat"
            resp = requests.post(url, json={"message": prompt, "contexte": contexte}, timeout=120)
            if resp.status_code == 200: return resp.json().get("reponse", "")
        except: continue
    return None

def call_formation_agent(sujet, niveau):
    for host in ["127.0.0.1", "localhost"]:
        try:
            url = f"http://{host}:8001/api/v1/agent/formation"
            resp = requests.post(url, json={"sujet": sujet, "niveau": niveau}, timeout=400)
            if resp.status_code == 200:
                # Dans l'API, le résultat est sous la clé "contenu"
                return resp.json().get("contenu", "")
        except: continue
    return None

def handle_generate_tab(loader, niveau):
    st.info("💡 **Conseil** : Pour une génération ultra-rapide, assurez-vous qu'Ollama est lancé.")
    sujet = st.text_input("Sujet ?", placeholder="ex: Python, ECommerce...")
    if st.button("🚀 Générer", use_container_width=True):
        if sujet:
            with st.spinner(f"🧠 Analyse de '{sujet}'..."):
                contenu = call_formation_agent(sujet, niveau)
                if contenu:
                    if isinstance(contenu, dict):
                        st.session_state.last_data = contenu
                        display_formation_complete(contenu)
                    else:
                        st.markdown(contenu)
                        st.session_state.last_data = {"titre": sujet, "contenu_brut": contenu}
                else: st.error("L'API IA ne répond pas.")

def handle_vocal_logic():
    st.markdown("### 🎤 Assistant Vocal")
    if st.button("🎤 ÉCOUTER", use_container_width=True):
        t = ecouter()
        if t:
            st.session_state.last_vocal = t
            res = traiter_commande_vocale(t)
            st.session_state.vocal_res = res
            parler(res["reponse"])
    if "last_vocal" in st.session_state:
        st.info(f"👂 entendu : {st.session_state.last_vocal}")
        if "vocal_res" in st.session_state:
            with st.chat_message("assistant"): st.markdown(st.session_state.vocal_res["reponse"])

def handle_catalogue_tab(loader):
    st.markdown("### 📚 Catalogue")
    domaines = loader.lister_domaines()
    if domaines:
        selected_display = st.selectbox("Domaine:", list(domaines.keys()))
        formations = domaines[selected_display]
        selected_form_name = st.selectbox("Formation:", [f["name"] for f in formations])
        for f in formations:
            if f["name"] == selected_form_name:
                st.session_state.last_data = f["data"]
                display_formation_complete(f["data"])
                break

def handle_chat_tab():
    st.markdown("### 🤖 Chat IA")
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]): st.markdown(msg["content"])
    if prompt := st.chat_input("Question..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            reponse = call_ai_api(prompt, contexte=str(st.session_state.get("last_data", ""))[:500])
            if reponse:
                st.markdown(reponse)
                st.session_state.messages.append({"role": "assistant", "content": reponse})

def handle_education_tab(flashcards_sys):
    from modules.educational import GenerateurMultimodal
    gm = GenerateurMultimodal()
    st.markdown("### 🎓 Éducation")
    tab1, tab2, tab3 = st.tabs(["🃏 Flashcards", "🧠 Tuteur", "⬡ Multimodal"])
    with tab1:
        stats = flashcards_sys.stats()
        c1, c2, c3 = st.columns(3)
        c1.metric("Total", stats.get("total", 0))
        c2.metric("À réviser", stats.get("a_reviser", 0))
        if st.button("✨ Générer"):
            if st.session_state.get("last_data"):
                data = st.session_state.last_data
                reponse = call_ai_api(f"Crée 5 flashcards Q: | R: sur :\n{str(data)[:1000]}")
                if reponse: st.success("Flashcards ajoutées ! (Simulation)")
    with tab2:
        st.write("Tuteur Socratique actif.")
    with tab3:
        if st.session_state.get("last_data"):
            data = st.session_state.last_data
            if isinstance(data, dict) and "chapitres" in data:
                if st.button("🕸️ Carte Mentale"): st.markdown(gm.carte_mentale(data["chapitres"][0]))
