# 🎓 SkillFlow Formation IA - Édition Finale

**Version nettoyée - 2026-04-13**

## 🚀 Démarrage Rapide

```bash
# 1. Activer l'environnement virtuel
.\venv\Scripts\Activate.ps1

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer l'application principale
streamlit run skillflow.py
```

## 📚 Documentation

**Toute la documentation se trouve dans:** `documentation/`

👉 [Lire l'INDEX complet](documentation/00_INDEX.md)  
👉 [Guide de démarrage](documentation/START_HERE.md)  

## 📁 Structure du Projet

| Dossier | Contenu |
|---------|---------|
| `modules/` | Code modulaire (vocal, chatbot, RAG, etc.) |
| `models/` | Modèles IA (Phi3, TinyLLaMA, Vosk) |
| `data/` | Datasets formations, sources, traitement |
| `configs/` | Configuration modèles & entraînement |
| `scripts/` | Scripts de préparation & fine-tuning |
| `notebooks/` | Notebooks d'analyse & développement |
| `documentation/` | 📚 Toute la documentation du projet |
| `tests/` | Suites de tests unitaires |
| `static/` | Ressources statiques (HTML, CSS) |

## 🎯 Fichiers Essentiels

- **skillflow.py** - Application principale (Streamlit)
- **app.py** - Application alternative  
- **skillflow_api.py** - API REST
- **requirements.txt** - Dépendances Python
- **SkillFlow_Workflow_Final.json** - Workflow N8N

## ✅ Nettoyage Effectué

🗑️ **Suppression des fichiers inutiles:**
- Tests temporaires (test_*.py)
- Scratch folder (tests rapides)
- Awesome list (non-pertinente)
- node_modules (dépendances NPM)
- Fichiers cache Python

📚 **Centralisation de la documentation:**
- 19 fichiers `.md` → `documentation/`

## 📖 Navigation

```
Pour comprendre le projet : documentation/START_HERE.md
Pour démarrer : documentation/QUICKSTART.md
Pour la version complète : documentation/README.md
Pour le vocal : documentation/README_VOCAL_FR.md
Pour N8N : documentation/N8N_INDEX.md
```

---

**Besoin d'aide?** Consultez [documentation/00_INDEX.md](documentation/00_INDEX.md)
