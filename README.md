# 🎓 SkillFlow 2026 — Plateforme Intelligente de Gestion de Formation

> **SkillFlow** est une plateforme multi-portails intégrée à Microsoft 365, conçue pour orchestrer et automatiser la gestion du cycle de vie des formations professionnelles au sein des organisations. Elle combine un frontend moderne en SPFx, un stockage sécurisé dans SharePoint Online, des automatisations métier avancées (Power Automate, n8n) et des microservices d'Intelligence Artificielle souverains déployés dans le Cloud.

---

## 🏗️ Architecture Globale du Projet

L'architecture de **SkillFlow** repose sur quatre couches technologiques distinctes et interconnectées, garantissant une séparation claire des responsabilités, une modularité élevée et une réduction optimale des coûts d'hébergement.

```
                                 ┌─────────────────────────┐
                                 │    Portails SPFx UI     │
                                 │ React 17 / Fluent UI    │
                                 └────────────┬────────────┘
                                              │
                                              │ (REST / PnP JS)
                                              ▼
                      ┌───────────────────────────────────────────────┐
                      │        Microsoft 365 / SharePoint             │
                      │   (BaaS / Listes SharePoint & Graph API)      │
                      └───────────────────────┬───────────────────────┘
                                              │
                                              │ (OAuth / Azure AD)
                                              ▼
                      ┌───────────────────────────────────────────────┐
                      │          Microservice de Sécurité             │
                      │        SkillGuard Sentinel (FastAPI)          │
                      └───────────────────────┬───────────────────────┘
                                              │
                    ┌─────────────────────────┼─────────────────────────┐
                    │                         │                         │
                    ▼                         ▼                         ▼
        ┌───────────────────────┐ ┌───────────────────────┐ ┌───────────────────────┐
        │   Moteur LLM Local    │ │   Base Vectorielle    │ │     Service OCR       │
        │ TinyLlama-1.1B (HF)   │ │  ChromaDB / FAISS     │ │ Tesseract OCR (HF)    │
        └───────────────────────┘ └───────────────────────┘ └───────────────────────┘
```

1. **Couche Présentation (Frontend)** : Hébergée nativement sur Microsoft 365 via **SharePoint Framework (SPFx 1.20)** et bâtie avec **React 17** et **Fluent UI** (le Design System officiel de Microsoft).
2. **Couche Application & Données (Backend)** : Utilise **SharePoint Online** comme *Backend-as-a-Service (BaaS)* pour le stockage transactionnel via OData (avec la bibliothèque PnP JS) et Azure AD / Microsoft Graph API pour la gestion de l'annuaire d'entreprise.
3. **Couche Intelligence Artificielle (Cloud & Souverain)** : Microservices hébergés sur Hugging Face Spaces et Render :
   - **Sentinel (SkillGuard)** : Passerelle de sécurité Pydantic (FastAPI / Render).
   - **TinyLlama-1.1B** : Inférence LLM légère optimisée pour CPU (Hugging Face Spaces).
   - **ChromaDB / FAISS** : Moteur de recherche sémantique (Hybrid RAG).
   - **Tesseract OCR** : Reconnaissance optique de documents (Flask / Hugging Face Spaces).
4. **Couche Business Intelligence & Automatisation** :
   - **Power Automate** : Workflows de notification Outlook, d'approbation et de génération automatique de certificats PDF.
   - **n8n (Orchestrateur ETL)** : Extraction de KPI et génération de rapports automatiques Power BI.
   - **Power BI Service** : Dashboards d'analyse stratégique et de consommation budgétaire.

---

## 📂 Structure Détaillée des Dossiers

La racine du projet s'articule autour des dossiers et modules suivants :

```
SKILLFLOW_IA_2026/
├── 02_MODELES/                 # Code source des modèles IA et microservices associés
│   ├── skillflow_clean_v3/     # Moteur LLM de génération pédagogique de cours (Streamlit)
│   ├── M3_ANALYSE/             # Algorithmes d'extraction OCR et de classification des compétences
│   └── M4_SECURITE/            # SkillGuard Sentinel (Sécurisation des requêtes LLM)
├── 03_API/                     # API unifiée (FastAPI / Python) pour interconnecter les services IA
├── 04_SPFx/                    # Solution principale SharePoint Framework (Client Side Solution)
│   ├── src/
│   │   ├── webparts/           # Les 5 portails utilisateurs (React)
│   │   └── shared/             # Couche de services partagés (56 services TypeScript, hooks, styles)
├── 05_VECTOR_SERVICE/          # Moteur de recherche sémantique vectorielle (FAISS/ChromaDB)
├── 06_HF_DEPLOY/               # Dockerfiles et scripts de déploiement pour Hugging Face Spaces
├── navbar/                     # Extension SPFx (Application Customizer) pour la barre de navigation globale
└── Rapport_LaTeX/              # Documentation académique et technique complète du projet PFE
```

---

## 🧠 Les 4 Modules IA

### 1. Module de Génération Pédagogique (LLM) — `skillflow_clean_v3/`
Ce module utilise le modèle souverain open-source **TinyLlama-1.1B-Chat** configuré pour tourner sur CPU au sein de l'environnement gratuit de Hugging Face Spaces.
- **Fonctionnalité** : Génère automatiquement des supports de cours structurés, des exercices interactifs et des plans de formation au format JSON, qui sont ensuite transformés en présentations `PPTX` téléchargeables.
- **Avantage** : Assure que toutes les données pédagogiques générées restent au sein d'une infrastructure contrôlée, sans transfert de données RH vers des services tiers payants (OpenAI/GPT).

### 2. Module RAG & Recherche Sémantique (Vector Service) — `05_VECTOR_SERVICE/`
- **Technologie** : Base vectorielle légère FAISS / ChromaDB couplée au modèle d'embedding `all-MiniLM-L6-v2` (384 dimensions).
- **Fonctionnalité** : Alimente l'assistant conversationnel **SkillBot** en effectuant des recherches sémantiques basées sur la similarité cosinus sur l'ensemble du catalogue de formations et des profils des employés.
- **Indexation** : Réindexation automatique des données au démarrage pour compenser la non-persistance sur le tier gratuit de Hugging Face.

### 3. Module OCR & Reconnaissance de Documents (Analyse) — `M3_ANALYSE/`
- **Technologie** : Moteur open-source **Tesseract OCR** configuré pour le français et l'anglais (`fra+eng`), encapsulé dans une API Flask.
- **Fonctionnalité** : Permet aux employés de charger leur CV ou leurs certificats de réussite. Le module extrait automatiquement le texte brut, identifie les compétences clés et les enrichit directement dans leur profil SharePoint.

### 4. Module de Sécurité IA (Sentinel) — `M4_SECURITE/`
- **Technologie** : API FastAPI nommée **SkillGuard Sentinel** hébergée sur la plateforme Render.
- **Fonctionnalité** : Filtre toutes les requêtes utilisateur (invites de chat ou demandes LLM) avant qu'elles ne parviennent aux modèles d'IA. Elle détecte les tentatives d'injections de prompts, applique des restrictions de rôles (RBAC), restreint les appels via un Rate Limiter (5 requêtes / 10 secondes) et consigne chaque transaction dans un audit trail RH.

---

## 🖥️ Les 5 Portails Utilisateurs (Acteurs)

Le dossier `04_SPFx` implémente les interfaces dédiées à chaque profil via des Web Parts SharePoint indépendants :

### 👤 1. Portail Employé (`employeePortal`)
- **Fonctionnalités** :
  - Tableau de bord personnel (Formations en cours, demandes soumises, certifications).
  - Consultation et filtrage du catalogue de formations validées.
  - Système d'inscription et soumission de demandes de formation.
  - Recommandations personnalisées IA basées sur son profil et ses compétences.
  - Assistant de messagerie interactif **SkillBot** (RAG).
  - Zone de téléversement (OCR) de CV/Certificats pour extraction de compétences.

### 👥 2. Portail Manager (`managerPortal`)
- **Fonctionnalités** :
  - Suivi en temps réel des budgets de formation alloués à son équipe (jauges interactives).
  - Module d'approbation à double niveau des demandes de formation de ses collaborateurs (approbation ou rejet avec motif obligatoire).
  - Formulaire de proposition de nouvelles formations à ajouter au catalogue (statut `EN_COLLECTE`).
  - Suivi des allocations trimestrielles restantes.

### 💼 3. Portail Responsable RH (`rhPortal`)
- **Fonctionnalités** :
  - Pilotage des enveloppes budgétaires annuelles et trimestrielles par département.
  - Validation finale des propositions de formations faites par les managers pour publication au catalogue général.
  - Validation financière (Niveau 2) des demandes de formation des employés avec blocage automatique si budget insuffisant.
  - Rapports de synthèse Power BI décisionnels intégrés pour l'analyse du ROI.

### 🛠️ 4. Portail Administrateur (`adminFormationPortal`)
- **Fonctionnalités** :
  - Gestion des comptes utilisateurs et attribution dynamique des groupes de sécurité Azure AD (RBAC) via Microsoft Graph.
  - Planification logistique des sessions de formation (salles, dates, capacités, formateurs).
  - Configuration de la navigation globale unifiée entre les 5 portails.
  - Outil de simulation de rôles pour tester les politiques d'accès.

### 👨‍🏫 5. Portail Formateur (`formateurPortal`)
- **Fonctionnalités** :
  - Consultation de son planning de sessions proposées, confirmées ou terminées.
  - Module de génération de supports pédagogiques via LLM.
  - Suivi et enregistrement des présences (Feuille d'émargement).
  - Évaluation finale des acquis des apprenants (génération et envoi du certificat PDF).

---

## 📋 Product Backlog & Sprints (Scrum)

Le projet s'est déroulé en deux Releases majeures décomposées en quatre Sprints de 4 semaines chacun.

| Release | Sprint | Périmètre Fonctionnel | Durée |
| :--- | :--- | :--- | :--- |
| **Release 1** | **Sprint 1** | Gestion des comptes & groupes Azure AD, Catalogue de formations et Moteur de recommandation IA. | 4 sem. (Février 2026) |
| | **Sprint 2** | Gestion budgétaire des départements, Contrôles de dépassement financier et Intégration des tableaux de bord Power BI. | 4 sem. (Mars 2026) |
| **Release 2** | **Sprint 3** | Cycle de vie des sessions de formation, émargement, et Génération de supports de cours par le LLM. | 4 sem. (Avril 2026) |
| | **Sprint 4** | Workflow d'approbation hiérarchique, Assistant conversationnel SkillBot (RAG) et Module d'extraction OCR. | 4 sem. (Mai 2026) |

---

## 🔧 Spécifications du Stack Technique

*   **Frontend (M365)** : SharePoint Framework (SPFx 1.20), React 17, Fluent UI React, Sass (SCSS) pour une intégration transparente dans le portail SharePoint et Teams.
*   **Backend & APIs** : API REST OData native de SharePoint gérée par PnP JS, API Microsoft Graph pour l'interrogation d'Azure AD (Entra ID).
*   **Microservices (Python)** : FastAPI pour le routage de sécurité Sentinel, Flask pour l'OCR, Streamlit pour l'interface de génération de cours locale.
*   **Modèles d'IA** : TinyLlama-1.1B-Chat (Apache 2.0), all-MiniLM-L6-v2 (Embedding), Tesseract OCR (Reconnaissance de texte).
*   **Automatisation & BI** : Power BI Service, Power Automate (Workflows d'approbation et alertes Outlook), n8n (ETL & Pipelines analytiques).
*   **Outils de Contrôle & Dev** : Docker (Conteneurisation des services IA), Git (Gestion des versions), VS Code (IDE).

---

## 🔒 Configuration & Sécurité

### Fichiers de Configuration d'Environnement (.env)
Les fichiers `.env` contiennent les secrets applicatifs (clés d'API, tokens) et sont **exclus** des commits Git via le fichier `.gitignore` afin de garantir la sécurité du code en production. 

1.  **Pour le module de sécurité Sentinel (`02_MODELES/M4_SECURITE/`)** :
    *   Renommez `.env.example` en `.env`
    *   Configurez votre `SENTINEL_API_KEY` et votre `HF_TOKEN` Hugging Face.
2.  **Pour l'API unifiée (`03_API/`)** :
    *   Renommez `.env.example` en `.env`
    *   Remplissez les identifiants d'Azure App Registration (`AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`) et l'URL de votre site SharePoint.

### Configuration du service SPFx (`04_SPFx/`)
L'authentification vers Azure AD et le Sentinel est configurée de manière centralisée dans `04_SPFx/src/shared/services/AIService.ts`. Assurez-vous de modifier l'adresse du microservice Sentinel et d'injecter la clé d'API correspondante dans `SENTINEL_CONFIG` lors du déploiement :
```typescript
const SENTINEL_CONFIG = {
  url: "https://votre-sentinel-render.com/api/secure-chat",
  apiKey: "votre-cle-api-sentinel"
};
```
