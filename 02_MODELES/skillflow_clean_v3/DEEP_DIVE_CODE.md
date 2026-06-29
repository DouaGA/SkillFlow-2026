# 🎯 GUIDE COMPLET: COMPRENDRE LE CODE & LES FONCTIONS

## 📚 TABLE DES MATIÈRES
1. **Architecture générale**
2. **Flux principal (de A à Z)**
3. **Fonctions importantes expliquées**
4. **Dépendances entre fichiers**
5. **Code pas à pas**

---

## 🏗️ **1. ARCHITECTURE GÉNÉRALE**

### Structure en couches:

```
┌─────────────────────────────────────────┐
│        APP.PY (Streamlit UI)            │  ← Interface utilisateur
│   6 Tabs: Formation, Chat, Flashcards   │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│   CORE/ (Modules métier)                │
├─ llm_engine.py     (Génération IA)     │  ← Cœur du projet
├─ pdf_gen.py        (Export PDF)        │
├─ voice.py          (STT/TTS)           │
├─ learning_tools.py (Flashcards, Tutor)│
├─ library_manager.py (Cache)            │
└─ sharepoint_service.py (Upload)        │
               │
┌──────────────▼──────────────────────────┐
│   DATA/ (Données & Formations)          │
├─ courses.py        (50+ formations)    │
├─ formations_json/  (76 JSON générés)   │
├─ library_index.json                    │
└─ generate_70_formations.py             │
               │
┌──────────────▼──────────────────────────┐
│   MODELS/ (Ressources IA)               │
├─ checkpoint-5/     (LLM TinyLlama)     │
└─ vosk.../          (STT français)      │
└─────────────────────────────────────────┘
```

---

## 🚀 **2. FLUX PRINCIPAL (DE A À Z)**

### **ÉTAPE 1: Démarrage (app.py, ligne 1320-1350)**

```python
def main() -> None:
    _inject_css()  # Charge les styles CSS
    
    # Header
    st.markdown("""
    <div class="sf-header">
        <h1>⬡ SkillFlow Formation IA</h1>
    </div>
    """, unsafe_allow_html=True)
    
    # Charge les ressources (cache)
    with st.spinner("⏳ Chargement du moteur IA…"):
        engine = get_engine_v3()  # ← Charge le modèle PyTorch (1 fois)
        voice = get_voice_v2()
        pdf = get_pdf()
```

**Explication:**
- `@st.cache_resource` → Streamlit **cache les objets** entre refreshes
- `get_engine_v3()` → charge le modèle IA (très lent, ~30-60s)
- Après le 1er refresh, Streamlit retourne l'objet du cache

---

### **ÉTAPE 2: Sidebar (app.py, ligne 238-325)**

```python
def _sidebar(engine: LLMEngine, voice: VoiceAssistant) -> tuple[str, int, float]:
    """Affiche la sidebar et retourne (level, days, temperature)."""
    
    with st.sidebar:
        # ← Affiche les contrôles dans la sidebar
        st.markdown("## ⚙️ Paramètres")
        
        # Selectbox: dropdown
        level = st.selectbox("Niveau", 
                            ["Débutant", "Intermédiaire", "Avancé", "Expert"])
        
        # Slider: curseur
        days = st.slider("Durée (jours)", 3, 30, 7)
        temp = st.slider("Créativité IA", 0.1, 1.0, 0.7, 0.05)
        
        # Affiche le statut du moteur
        st.markdown("### 📊 Statut moteur IA")
        status = engine.status  # ← Récupère {loaded, device, error, ...}
        
        if status["loaded"]:
            st.success(f"✅ Modèle chargé ({status['device'].upper()})")
        else:
            st.error(f"❌ Modèle non chargé: {engine.error}")
    
    return level, days, temp, force_ai
```

**Explication:**
- `st.selectbox()` → crée un dropdown
- `st.slider()` → crée un curseur (min, max, défaut, step)
- `engine.status` → dict avec état du moteur: `{"loaded": True, "device": "cpu", ...}`

---

### **ÉTAPE 3: Saisie du sujet (app.py, ligne 471-490)**

```python
def tab_formation(...):
    st.markdown("## 📚 Générer une Formation")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        subject_raw = st.text_input(
            "Sujet de la formation",
            placeholder="Ex : Python, Machine Learning, Django…",
            key="subject_input",
        )
    
    with col2:
        mode = st.selectbox(
            "Mode",
            ["📖 Cours Complet", "🏋️ Exercices", "❓ Quiz", "🗓️ Plan", "📚 PDFs par Chapitre"],
        )
```

**Explication:**
- `st.columns([3, 1])` → crée 2 colonnes (75% et 25%)
- `st.text_input()` → champ texte
- L'utilisateur tape "Python" → `subject_raw = "Python"`

---

### **ÉTAPE 4: Générer la formation (app.py, ligne 495-510)**

```python
if st.button("🚀 Générer", type="primary"):
    with st.spinner(f"Génération de la formation..."):
        # Appelle la fonction de génération
        data = _build_formation_data(subject, level, days, engine)
        
        # Sauvegarde en session (accessible dans tous les tabs)
        st.session_state["last_subject"] = subject
        st.session_state["last_data"] = data
```

**Explication:**
- `st.button()` → crée un bouton clickable
- `with st.spinner()` → affiche un loading spinner
- `st.session_state` → dict global Streamlit (persiste entre refreshes)

---

### **ÉTAPE 5: _build_formation_data() - FONCTION CLÉE! (app.py, ligne 347-470)**

**C'est LA fonction la plus importante du projet!**

```python
def _build_formation_data(subject: str, level: str, days: int, 
                          engine: LLMEngine, force: bool = False) -> dict:
    """
    Retourne les données de formation.
    3 étapes:
    1. Chercher en cache
    2. Chercher dans les JSON locaux
    3. Générer via l'IA (si pas trouvé)
    """
    
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ÉTAPE A: Créer la clé du cache
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    cache_key = f"{subject.lower().strip()}_{level}"
    # Exemple: "python_débutant"
    
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ÉTAPE B: Vérifier le cache Streamlit (RAM, ultra-rapide)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    if not force:  # Si on force pas la régénération
        cached = st.session_state.get(f"cache_{cache_key}")
        
        if cached:
            # On a trouvé en cache
            if _is_quality_content(cached):
                st.success("✅ Formation récupérée du cache (instant!)")
                return cached  # ← RETOUR RAPIDE!
            else:
                # Cache de mauvaise qualité
                st.warning("⚠️ Cache de mauvaise qualité")
                del st.session_state[f"cache_{cache_key}"]
    
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ÉTAPE C: Vérifier les fichiers JSON locaux (disque, rapide)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    course = get_course(subject)  # Cherche dans data/formations_json/
    
    if course and _is_quality_content(course):
        st.success("✅ Formation récupérée des données locales (rapide!)")
        st.session_state[f"cache_{cache_key}"] = course
        return course  # ← RETOUR RAPIDE!
    elif course:
        st.warning("⚠️ Données locales de mauvaise qualité")
    
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ÉTAPE D: Génération par l'IA (LENT, 2-3 min sur CPU)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    st.warning("🚀 Génération en cours... (~2-3 min)")
    
    # D1: Générer le plan (3-5 chapitres)
    with st.spinner("📍 Élaboration du plan..."):
        full_plan = engine.get_plan(subject)  # Appelle LLM
        plan = full_plan[:5] if len(full_plan) > 5 else full_plan
    # plan = ["Bases et Types", "Fonctions et POO", "Modules et Packages", ...]
    
    # D2: Expander chaque chapitre
    chapters_data = []
    progress_bar = st.progress(0)
    
    for i, title in enumerate(plan):
        remaining = len(plan) - i
        st.warning(f"⏱️ ~{remaining * 30}s restants")
        
        with st.spinner(f"✍️ Chapitre {i+1}/{len(plan)}..."):
            # Générer le contenu
            content = engine.expand_topic(title, subject, level, 
                                         category=category)
            
            # Extraire les concepts (regex pour les **mots entre **astérisques**)
            concepts = [w.strip() for w in re.findall(r"[*]([^*]+)[*]", content)[:5]]
            
            # Générer les exercices
            exercises = engine.make_exercises(title, subject, nb=1)
            
            # Créer la structure du chapitre
            chapters_data.append({
                "title": title,
                "objectives": [f"Comprendre: {title}", ...],
                "key_concepts": concepts,
                "sections": [{
                    "title": "Cours",
                    "content": content,
                    "code": ""
                }],
                "exercises": exercises,
                "common_errors": []
            })
        
        progress_bar.progress((i + 1) / len(plan))
    
    # D3: Générer le Quiz Final
    with st.spinner("📝 Génération du quiz..."):
        generated_quiz = engine.make_quiz(subject, nb=5)
    
    # D4: Générer les ressources
    with st.spinner("📚 Recherche de ressources..."):
        generated_resources = engine.get_resources(subject)
    
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ÉTAPE E: Assembler les données
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    data = {
        "title": f"Formation {subject.title()}",
        "icon": "🤖",
        "domain": category.title(),
        "chapters": chapters_data,  # 3-5 chapitres complètement générés
        "resources": generated_resources,
        "quiz": generated_quiz,
        "schedule": []
    }
    
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ÉTAPE F: Sauvegarder en JSON
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    try:
        category = _get_category(subject)
        json_dir = Path("data/formations_json") / category
        json_dir.mkdir(parents=True, exist_ok=True)
        
        file_name = f"{subject.lower().replace(' ', '_')}.json"
        save_path = json_dir / file_name
        
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        st.success(f"✅ Formation sauvegardée !")
    
    except Exception as e:
        print(f"[Warning] Sauvegarde échouée: {e}")
    
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # ÉTAPE G: Ajouter au cache et retourner
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    st.session_state[f"cache_{cache_key}"] = data
    return data
```

**Schéma du flux:**

```
Subject = "Python"
         ↓
Cache Streamlit → TROUVÉ? → Retourner (instant)
         ↓ Non trouvé
JSON local → TROUVÉ? → Retourner (100ms)
         ↓ Non trouvé
Génération IA ↓
    ├─ Plan (LLM)
    ├─ Expand (LLM × 5)
    ├─ Exercices (LLM × 5)
    ├─ Quiz (LLM)
    └─ Ressources (LLM)
         ↓
Sauvegarder JSON
         ↓
Ajouter au cache
         ↓
Retourner (2-3 min)
```

---

## 🧠 **3. FONCTIONS IMPORTANTES EXPLIQUÉES**

### **Fonction A: `engine.get_plan()` (llm_engine.py, ligne 140-160)**

**But:** Générer les 3-5 titres de chapitres

```python
def get_plan(self, subject: str, nb: int = 5) -> list[str]:
    """Génère les titres des chapitres (plan pédagogique)."""
    
    prompt = f"""Tu es un expert en {subject}.
Crée un plan pédagogique de {nb} chapitres pour un cours sur {subject}.

Retourne UNIQUEMENT une liste de titres, 1 par ligne:
- Chapitre 1 titre
- Chapitre 2 titre
- etc...

Plan:"""
    
    response = self.generate(prompt, max_tokens=200)
    
    # Parse la réponse → extrait les titres
    lines = response.split('\n')
    chapters = []
    for line in lines:
        line = line.strip().lstrip('-•*').strip()
        if len(line) > 5 and len(line) < 100:
            chapters.append(line)
    
    return chapters[:nb]
```

**Exemple:**
```
Input:  "Python"
Output: [
  "Bases et Types de Données",
  "Fonctions et POO",
  "Modules et Gestion des Fichiers"
]
```

---

### **Fonction B: `engine.expand_topic()` (llm_engine.py, ligne 170-200)**

**But:** Générer le contenu détaillé d'un chapitre

```python
def expand_topic(self, title: str, subject: str, level: str, 
                category: str = "autres") -> str:
    """Développe un titre de chapitre en contenu complet."""
    
    prompt = f"""Tu es un expert en {subject} (niveau {level}).
Développe le chapitre suivant:

TITRE: {title}

Structure:
1. Définition claire et concise
2. 3-4 concepts clés avec explications
3. Exemple pratique et applicable
4. Erreurs courantes à éviter

Formate avec du Markdown (**gras**, `code`, etc.)

Contenu développé:"""
    
    response = self.generate(prompt, max_tokens=256)
    
    # Validation
    if not response or len(response) < 50:
        return f"**{title}**\n(Contenu court)"
    
    return response
```

**Exemple:**
```
Input:  title="Bases et Types", subject="Python", level="Débutant"
Output: "**Bases et Types de Données**

Python est **typé dynamiquement**. Les types principaux:
- **int** : nombres entiers (ex: 42)
- **str** : textes (ex: 'Hello')
- **list** : listes (ex: [1, 2, 3])

*Les f-strings permettent l'interpolation propre:*
```python
name = 'Alice'
print(f'Bonjour {name}!')
```

*Erreur courante:* Oublier que les strings sont immutables..."
```

---

### **Fonction C: `engine.generate()` (llm_engine.py, ligne 100-130)**

**But:** Appeler le modèle PyTorch pour générer du texte

```python
def generate(self, prompt: str, max_tokens: int = 256, 
             temperature: float = 0.7) -> str:
    """Génère du texte avec le modèle PyTorch."""
    
    if not self.status["loaded"]:
        # Fallback statique si modèle pas chargé
        return self._static_fallback(prompt)
    
    try:
        # Tokenizer: convertir texte → nombres
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            max_length=1024,
            truncation=True
        )
        
        # Générer: appeler le modèle PyTorch
        outputs = self.model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            temperature=temperature,
            top_p=0.9,
            repetition_penalty=1.4,
            do_sample=True
        )
        
        # Decoder: convertir nombres → texte
        response = self.tokenizer.decode(
            outputs[0],
            skip_special_tokens=True
        )
        
        # Nettoyer (supprimer le prompt du output)
        response = response[len(prompt):]
        
        return response.strip()
    
    except Exception as e:
        logger.error(f"Erreur génération: {e}")
        return self._static_fallback(prompt)
```

**Pipeline complet:**
```
"Tu es expert en Python..." (string)
         ↓
Tokenizer → [2094, 1823, 4931, ...] (IDs de tokens)
         ↓
Modèle PyTorch (LLM)
         ↓
[8291, 4382, 9123, ...] (IDs générés)
         ↓
Decoder → "Python est un langage..." (string)
```

---

### **Fonction D: `PDFGenerator.course()` (pdf_gen.py, ligne 100-200)**

**But:** Générer un PDF complet du cours

```python
def course(self, subject: str, level: str, days: int, data: dict) -> bytes:
    """Génère PDF du cours complet."""
    
    buf = io.BytesIO()  # Fichier en mémoire
    
    try:
        # Créer le document
        doc = SimpleDocTemplate(buf, pagesize=A4)
        story = []
        
        # PAGE 1: Couverture
        story.append(Paragraph(data['title'], self.styles['cover_title']))
        story.append(Spacer(1, 0.3 * cm))
        story.append(Paragraph(f"Niveau: {level}", self.styles['cover_sub']))
        story.append(Spacer(1, 1 * cm))
        
        # PAGES 2+: Chapitres
        for i, chapter in enumerate(data.get('chapters', []), 1):
            story.append(PageBreak())  # Nouvelle page
            story.append(Paragraph(
                f"Chapitre {i}: {chapter['title']}",
                self.styles['chapter']
            ))
            
            # Objectifs
            objs_text = " • ".join(chapter.get('objectives', []))
            story.append(Paragraph(objs_text, self.styles['normal']))
            
            # Sections
            for section in chapter.get('sections', []):
                story.append(Paragraph(section['title'], self.styles['section']))
                story.append(Paragraph(section['content'], self.styles['normal']))
        
        # Construire le PDF
        doc.build(story)
    
    except Exception as e:
        logger.error(f"Erreur PDF: {e}")
        return b""
    
    # Retourner les bytes du PDF
    buf.seek(0)
    return buf.getvalue()
```

**Output:** Fichier PDF prêt à télécharger

---

## 🔗 **4. DÉPENDANCES ENTRE FICHIERS**

```
app.py (MAIN)
    ├─ importe → core/llm_engine.py
    │   └─ importe → transformers, torch
    ├─ importe → core/pdf_gen.py
    │   └─ importe → reportlab
    ├─ importe → core/voice.py
    │   └─ importe → vosk, sounddevice
    ├─ importe → core/learning_tools.py
    ├─ importe → core/sharepoint_service.py
    └─ importe → data/courses.py
        └─ charge → data/formations_json/*.json

core/llm_engine.py
    ├─ charge → models/checkpoint-5/
    └─ charge → models/vosk-model-fr/

data/courses.py
    ├─ charge → data/formations_json/tech/
    ├─ charge → data/formations_json/business/
    └─ charge → data/formations_json/...
```

---

## 📖 **5. CODE PAS À PAS: EXEMPLE COMPLET**

### **Exemple: L'utilisateur génère "Python" au niveau "Débutant"**

#### **STEP 1: User clique "🚀 Générer"**

```python
# app.py ligne 495
if st.button("🚀 Générer", type="primary"):
    subject = "python"
    level = "Débutant"
    
    data = _build_formation_data(subject, level, days=7, engine=engine)
```

#### **STEP 2: Chercher en cache Streamlit**

```python
# app.py ligne 375
cache_key = "python_débutant"
cached = st.session_state.get(f"cache_python_débutant")
# → None (première fois)
```

#### **STEP 3: Chercher en fichier JSON local**

```python
# app.py ligne 387 → appelle data/courses.py
course = get_course("python")

# data/courses.py ligne 110
json_file = Path("data/formations_json/tech/python.json")
# → Fichier existe! Charger le JSON
```

#### **STEP 4: Retourner le JSON sauvegardé**

```python
# data/courses.py ligne 115
with open(json_file, "r") as f:
    data = json.load(f)

# Le JSON contient:
# {
#   "title": "Python — Du Débutant à l'Expert",
#   "chapters": [
#     {
#       "title": "Bases et Types",
#       "sections": [...]
#     }
#   ]
# }

return data  # ← RETOUR ULTRA-RAPIDE!
```

#### **STEP 5: Afficher selon le mode**

```python
# app.py ligne 530
if "Cours" in mode:  # mode = "📖 Cours Complet"
    _display_course("python", data)  # Afficher le cours
    
    # Générer PDF
    pdf_bytes = pdf.course("python", "Débutant", 7, data)
    
    # Afficher le bouton de téléchargement
    st.download_button(
        "📥 Télécharger le cours (PDF)",
        data=pdf_bytes,
        file_name="cours_python.pdf"
    )
```

#### **STEP 6: User clique "📥 Télécharger le cours (PDF)"**

```python
# core/pdf_gen.py ligne 100
pdf_bytes = pdf.course("python", "Débutant", 7, data)

# 1. Créer un buffer en mémoire
buf = io.BytesIO()

# 2. Remplir le buffer avec le contenu PDF
doc = SimpleDocTemplate(buf, pagesize=A4)
story = []

# Ajouter titre
story.append(Paragraph("Python — Du Débutant à l'Expert", styles['cover_title']))

# Ajouter chapitres
for chapter in data['chapters']:
    story.append(Paragraph(f"Chapitre: {chapter['title']}", styles['chapter']))
    for section in chapter['sections']:
        story.append(Paragraph(section['content'], styles['normal']))

# 3. Construire le PDF
doc.build(story)

# 4. Retourner les bytes
buf.seek(0)
return buf.getvalue()

# ← PDF prêt à télécharger!
```

---

## 💻 **RÉSUMÉ: FONCTIONS PAR FICHIER**

| Fichier | Fonction | Entrée | Sortie | Temps |
|---------|----------|--------|--------|-------|
| **app.py** | `_build_formation_data()` | subject, level | dict complet | 100ms-3min |
| **app.py** | `_display_course()` | subject, data | None (affiche) | instant |
| **llm_engine.py** | `get_plan()` | subject | list[str] | 10s |
| **llm_engine.py** | `expand_topic()` | title, subject | str | 30s |
| **llm_engine.py** | `generate()` | prompt | str | 10-60s |
| **pdf_gen.py** | `course()` | subject, data | bytes | 5s |
| **data/courses.py** | `get_course()` | subject | dict \| None | 100ms |
| **core/voice.py** | `listen()` | seconds | str \| None | var. |

---

## 🎓 **PROCHAINES ÉTAPES RECOMMANDÉES**

1. **Comprendre `llm_engine.generate()`** → C'est le cœur du projet
2. **Débugguer avec des logs** → Ajouter `print()` ou `logger.info()`
3. **Tester les tokens** → Changer `MAX_NEW_TOKENS` pour voir l'effet
4. **Profiler les perf** → Mesurer le temps de chaque fonction
5. **Ajouter des tests** → `python -m pytest scratch/test_llm.py`


Vous avez des questions sur une fonction spécifique? 🚀
