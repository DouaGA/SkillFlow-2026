# 📚 SkillFlow Formation IA - Index Documentation

## Structure de la Documentation

### 🚀 Démarrage Rapide
- [START_HERE.md](START_HERE.md) - **COMMENCER ICI** - Guide de démarrage
- [QUICKSTART.md](QUICKSTART.md) - Guide rapide de démarrage
- [README.md](README.md) - Guide complet du projet

### 🎤 Module Vocal
- [README_VOCAL_FR.md](README_VOCAL_FR.md) - Documentation vocal (Français)
- [GUIDE_UTILISATION_VOCAL.md](GUIDE_UTILISATION_VOCAL.md) - Guide d'utilisation du vocal
- [ASSISTANT_VOCAL_RESUME.md](ASSISTANT_VOCAL_RESUME.md) - Résumé de l'assistant vocal
- [MANIFESTE_VOCAL.md](MANIFESTE_VOCAL.md) - Manifeste du système vocal
- [VOCAL_QUICK_START.md](VOCAL_QUICK_START.md) - Démarrage rapide vocal
- [VOCAL_IMPROVEMENTS.md](VOCAL_IMPROVEMENTS.md) - Améliorations vocal

### 🔄 Intégration N8N
- [N8N_INTEGRATION_QUICK_START.md](N8N_INTEGRATION_QUICK_START.md) - ⚡ **COMMENCER ICI** - 5 min pour connecter N8N
- [README_N8N_QUICK_START.md](README_N8N_QUICK_START.md) - Démarrage rapide N8N
- [README_N8N_WORKFLOW.md](README_N8N_WORKFLOW.md) - Workflows N8N
- [N8N_INDEX.md](N8N_INDEX.md) - Index complet N8N
- [N8N_CHEAT_SHEET.md](N8N_CHEAT_SHEET.md) - Antisèche N8N
- [N8N_CONFIGURATION_COMPLETE.md](N8N_CONFIGURATION_COMPLETE.md) - Configuration complète N8N
- [N8N_COPY_PASTE_EXACT.md](N8N_COPY_PASTE_EXACT.md) - Configurations prêtes à copier-coller
- [N8N_TROUBLESHOOTING.md](N8N_TROUBLESHOOTING.md) - Dépannage N8N
- [MANIFEST_N8N_DELIVERY.md](MANIFEST_N8N_DELIVERY.md) - Manifest N8N

### 📊 Données & Modèles
- [1_KAGGLE_DATASETS.md](1_KAGGLE_DATASETS.md) - Datasets Kaggle
- [INDEX_DOCUMENTATION.md](INDEX_DOCUMENTATION.md) - Index documentation orignal

---

## 📁 Structure Racine

```
skillflow_formation_ia/
├── skillflow.py                    # Application principale Streamlit
├── app.py                          # Application alternative
├── skillflow_api.py                # API SkillFlow
├── requirements.txt                # Dépendances Python
│
├── modules/                        # Code modulaire
│   ├── assistant_vocal.py
│   ├── chatbot.py
│   ├── rag_pipeline.py
│   └── vocal.py
│
├── models/                         # Modèles IA
│   ├── phi3-formation-final/
│   ├── tinyllama-formation-final/
│   └── vosk-model-small-fr-0.22/
│
├── data/                           # Données d'entraînement
│   ├── awesome_enriched_formations.json
│   ├── sources_config.json
│   ├── dataset_skillflow/
│   └── processed/
│
├── configs/                        # Fichiers configuration
│   ├── classification_domaines.py
│   ├── model_config.yaml
│   └── training_config.yaml
│
├── scripts/                        # Scripts d'entraînement
│   ├── finetune.py
│   ├── setup_vosk_fr.py
│   ├── generate_real_formations.py
│   └── ...
│
├── notebooks/                      # Jupyter Notebooks
│   ├── 01_analyse_donnees.ipynb
│   ├── 02_preparation_dataset.ipynb
│   └── ...
│
├── documentation/                  # 📚 TOUTE LA DOCUMENTATION
│   ├── 00_INDEX.md                # Vous êtes ici
│   ├── START_HERE.md
│   ├── README.md
│   └── ... (18 fichiers .md)
│
├── tests/                          # Suites de tests unitaires
├── static/                         # Ressources statiques
├── output/                         # Sorties générées
└── venv/                           # Environnement virtuel Python
```

## 🎯 Fichiers Essentiels

| Fichier | Rôle |
|---------|------|
| `skillflow.py` | Application principale (Streamlit) |
| `app.py` | Application alternative |
| `skillflow_api.py` | API REST |
| `modules/` | Code métier réutilisable |
| `models/` | Modèles IA (Phi3, TinyLLaMA, Vosk) |
| `data/` | Données formations enrichies |
| `configs/` | Configuration modèles et entraînement |
| `scripts/` | Scripts de préparation et fine-tuning |
| `notebooks/` | Notebooks d'analyse et développement |

## 🗑️ Fichiers Supprimés (Nettoyage)

✅ **Supprimé - Fichiers de test inutiles:**
- test_api_fix.py
- test_awesome_integration.py
- test_n8n_full_cycle.py
- test_vocal_improvements.py

✅ **Supprimé - Dossiers/fichiers non-pertinents:**
- scratch/ (tests temporaires)
- awesome/ (awesome list non-pertinente)
- node_modules/ (dépendances NPM inutilisées)
- __pycache__/ (cache Python)
- AUDIT_FORMATIONS.json (audit ancien)
- diagnose_n8n_ports.py (diagnostic N8N)

---

## 🔗 Liens Rapides

👉 **Nouveau développeur?** → Lire [START_HERE.md](START_HERE.md)  
🎤 **Aide vocal?** → Voir [README_VOCAL_FR.md](README_VOCAL_FR.md)  
🔄 **N8N Workflow?** → Consulter [N8N_INDEX.md](N8N_INDEX.md)  
📊 **Données?** → Voir [1_KAGGLE_DATASETS.md](1_KAGGLE_DATASETS.md)  

---

*Dernière mise à jour: 2026-04-13*
