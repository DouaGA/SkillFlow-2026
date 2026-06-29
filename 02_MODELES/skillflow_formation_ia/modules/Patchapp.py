"""
PATCH app.py — INTÉGRATION AUDIO + UNIVERSEL
══════════════════════════════════════════════════════════════════════════════

3 modifications dans app.py :

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MOD 1 — IMPORTS (en haut de app.py, remplacer les anciens imports vocaux)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# ── awesome_parser ──────────────────────────────────────────────────────────
try:
    import awesome_parser
    AWESOME_OK = awesome_parser.awesome_disponible()
    print(f"✅ awesome_parser — repos: {AWESOME_OK}")
except ImportError:
    AWESOME_OK = False
    class awesome_parser:
        @staticmethod
        def demande_reponse_courte(q): return False
        @staticmethod
        def construire_reponse(q, rep, sujet=""): return rep
        @staticmethod
        def awesome_disponible(): return False

# ── modules/vocal.py ────────────────────────────────────────────────────────
try:
    from modules.vocal import AssistantVocal, analyser_commande_formation, detecter_sujet
    VOCAL_MODULE_OK = True
    print("✅ modules/vocal importé")
except ImportError as e:
    VOCAL_MODULE_OK = False
    print(f"❌ modules/vocal : {e}")
    AssistantVocal = None
    def analyser_commande_formation(t): return {"action": "inconnu", "reponse": None}
    def detecter_sujet(t): return "general"


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MOD 2 — repondre_ia_locale() — REMPLACER ENTIÈREMENT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def repondre_ia_locale(tokenizer, modele, question: str, contexte: str = "") -> str:
    ""
    Réponse COMPLÈTE enrichie par les awesome-lists.
    - Court (2-3 phrases) si l'utilisateur dit : "en bref", "résume"...
    - Long  (20-30 lignes) sinon : définition + exemples + ressources fiables
    Fonctionne sur TOUS les sujets : tech, maths, sciences, langues, culture...
    ""
    short_mode = awesome_parser.demande_reponse_courte(question)

    if short_mode:
        instruction = (
            "Réponds en 2-3 phrases maximum, de façon directe et concise en français."
        )
        max_new_tokens = 120
    else:
        instruction = (
            "Réponds de façon COMPLÈTE et TRÈS DÉTAILLÉE en français. "
            "Structure ta réponse avec : définition claire, explication approfondie, "
            "exemples de code commentés si pertinent, cas d'usage réels, "
            "bonnes pratiques, erreurs fréquentes à éviter. "
            "Minimum 20 lignes bien structurées."
        )
        max_new_tokens = 700

    prompt = (
        f"Tu es SkillFlow, un expert pédagogique senior en développement logiciel "
        f"et formation professionnelle.\n"
        f"{instruction}\n\n"
        f"{contexte}"
        f"Question : {question}\n\n"
        f"Réponse :"
    )

    try:
        inputs = tokenizer(
            prompt, return_tensors="pt", truncation=True, max_length=512
        )
        with torch.no_grad():
            outputs = modele.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                repetition_penalty=1.15,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id,
            )
        full = tokenizer.decode(outputs[0], skip_special_tokens=True)
        rep  = full.split("Réponse :")[-1].strip() if "Réponse :" in full else full[len(prompt):].strip()
        if len(rep) > 1200:
            rep = rep[:1200].rsplit(".", 1)[0] + "."
        if not rep:
            rep = "Je n'ai pas pu générer une réponse. Reformulez votre question."
    except Exception as e:
        rep = f"Erreur modèle : {e}"

    # Enrichir avec les ressources awesome (tous domaines)
    return awesome_parser.construire_reponse(question, rep, sujet=question)


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MOD 3 — afficher_chat_ia() — AJOUTER LA RÉPONSE AUDIO
         Dans la section "7. TRAITEMENT DE LA QUESTION",
         après avoir ajouté la réponse au chat, ajouter ces lignes :
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        # ── LECTURE AUDIO DE LA RÉPONSE ─────────────────────────────────────
        # (après : st.session_state.chat_historique.append({"role": "assistant"...}))
        
        vocal_actif    = st.session_state.get("vocal_ok", False)
        lire_reponse   = st.session_state.get("vocal_reponse", False)
        assistant_vocal = st.session_state.get("assistant_vocal")

        if vocal_actif and lire_reponse and assistant_vocal:
            # Ne lire que les 400 premiers caractères pour ne pas être trop long
            texte_a_lire = reponse[:400]
            assistant_vocal.parler(texte_a_lire, async_mode=True)


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MOD 4 — afficher_chat_ia() — AMÉLIORER LES OPTIONS VOCALES
         Remplacer le bloc "with st.expander("⚙️ Options vocales"):" par :
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    with st.expander("⚙️ Options vocales", expanded=False):
        col1, col2, col3 = st.columns(3)

        with col1:
            st.checkbox(
                "🔊 Lire les réponses à voix haute",
                key="vocal_reponse",
                help="L'assistant lit sa réponse automatiquement après chaque question"
            )

        with col2:
            if st.button("🔊 Lire le dernier message", use_container_width=True):
                assistant_v = st.session_state.get("assistant_vocal")
                if assistant_v and st.session_state.chat_historique:
                    # Trouver le dernier message assistant
                    for msg in reversed(st.session_state.chat_historique):
                        if msg["role"] == "assistant":
                            assistant_v.parler(msg["content"][:500], async_mode=True)
                            st.success("▶ Lecture en cours...")
                            break
                else:
                    st.warning("Micro non disponible ou aucun message")

        with col3:
            if st.button("⏹ Arrêter la voix", use_container_width=True):
                assistant_v = st.session_state.get("assistant_vocal")
                if assistant_v:
                    assistant_v.arreter_parole()
                    st.info("⏹ Arrêté")

        # Info état
        vocal_ok = st.session_state.get("vocal_ok", False)
        if vocal_ok:
            st.success("🎤 Micro actif | 🔊 TTS prêt — Vous pouvez parler et écouter les réponses")
        else:
            st.info("ℹ️ Installez vosk + sounddevice + pyttsx3 pour activer le mode vocal complet")


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INSTALLATION DES REPOS AWESOME (une seule fois) :
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

cd skillflow_formation_ia

git clone --depth=1 https://github.com/sindresorhus/awesome.git
git clone --depth=1 https://github.com/wsvincent/awesome-django.git
git clone --depth=1 https://github.com/vinta/awesome-python.git
git clone --depth=1 https://github.com/josephmisiti/awesome-machine-learning.git
git clone --depth=1 https://github.com/enaqx/awesome-react.git
git clone --depth=1 https://github.com/veggiemonk/awesome-docker.git
git clone --depth=1 https://github.com/sindresorhus/awesome-nodejs.git
git clone --depth=1 https://github.com/ChristosChristofidis/awesome-deep-learning.git
git clone --depth=1 https://github.com/sorrycc/awesome-javascript.git
git clone --depth=1 https://github.com/akullpp/awesome-java.git
git clone --depth=1 https://github.com/avelino/awesome-go.git
git clone --depth=1 https://github.com/awesome-css-group/awesome-css.git
git clone --depth=1 https://github.com/donnemartin/awesome-aws.git
git clone --depth=1 https://github.com/rossant/awesome-math.git
git clone --depth=1 https://github.com/keon/awesome-nlp.git
git clone --depth=1 https://github.com/sbilly/awesome-security.git
git clone --depth=1 https://github.com/enaqx/awesome-pentest.git
git clone --depth=1 https://github.com/dastergon/awesome-sre.git
git clone --depth=1 https://github.com/awesome-lists/awesome-bash.git
git clone --depth=1 https://github.com/numetriclabz/awesome-db.git
git clone --depth=1 https://github.com/JStumpp/awesome-android.git
git clone --depth=1 https://github.com/vsouza/awesome-ios.git
git clone --depth=1 https://github.com/Solido/awesome-flutter.git
git clone --depth=1 https://github.com/MaximAbramchuck/awesome-interview-questions.git
git clone --depth=1 https://github.com/EbookFoundation/free-programming-books.git


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
INSTALLATION DÉPENDANCES (pip) :
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

pip install vosk sounddevice pyttsx3 gtts pygame

# Windows uniquement :
pip install pipwin
pipwin install pyaudio

# Linux uniquement :
sudo apt-get install portaudio19-dev python3-pyaudio
"""