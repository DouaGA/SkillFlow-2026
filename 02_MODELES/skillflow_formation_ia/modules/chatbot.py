import streamlit as st
from skillflow_formation_ia.modules.assistant_vocal import ecouter


def generer_reponse(question):
    """
    Fonction IA simple.
    Ici tu brancheras ton modèle LLM (TinyLlama / Phi3).
    """

    return f"Voici une explication sur : {question}"


def afficher_chat_ia():

    st.title("🎤 SkillFlow — Assistant vocal pédagogique")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # afficher historique
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # interface
    col1, col2 = st.columns([4,1])

    with col1:
        texte = st.chat_input("Pose ta question...")

    with col2:
        micro = st.button("🎤")

    # input texte
    if texte:
        traiter_question(texte)

    # input vocal
    if micro:
        st.info("Parlez...")
        texte_vocal = ecouter()

        if texte_vocal:
            traiter_question(texte_vocal)


def traiter_question(question):

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    reponse = generer_reponse(question)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reponse
    })

    st.rerun()