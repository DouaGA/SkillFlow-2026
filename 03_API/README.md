# SkillFlow API - Backend FastAPI

Backend API complet pour SkillFlow - Système de gestion des formations avec IA.

## Architecture

```
03_API/
├── requirements.txt          # Dépendances Python
├── .env                       # Variables d'environnement
├── app/
│   ├── __init__.py
│   ├── main.py               # Application FastAPI principale
│   ├── config.py             # Configuration et settings
│   ├── services/
│   │   ├── __init__.py
│   │   ├── mongodb_service.py    # Opérations MongoDB (CRUD async)
│   │   ├── sharepoint_service.py # Intégration SharePoint Lists REST API
│   │   └── ai_service.py         # Chargement models fine-tunés
│   └── routers/
│       ├── __init__.py
│       ├── auth.py          # Authentification Azure AD + JWT
│       ├── formations.py     # CRUD formations (SharePoint)
│       ├── demandes.py       # Workflow approbation (MongoDB)
│       └── chatbot.py        # Chatbot IA
```

## Installation

### 1. Créer un environnement virtuel

```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Configurer les variables d'environnement

Éditer le fichier `.env` avec vos configurations :

```env
# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=skillflow_db

# Azure AD
AZURE_TENANT_ID=votre-tenant-id
AZURE_CLIENT_ID=votre-client-id
AZURE_CLIENT_SECRET=votre-client-secret

# SharePoint
SHAREPOINT_SITE_URL=https://votre-tenant.sharepoint.com/sites/skillflow

# Models IA
PHI3_MODEL_PATH=../02_MODELES/skillflow_formation_ia/models/phi3-formation-final
SKILLFLOW_MODEL_PATH=../02_MODELES/skillflow_formation_ia/models/skillflow-finetuned
```

### 4. Démarrer MongoDB

```bash
# Avec Docker
docker run -d -p 27017:27017 --name mongodb mongo:latest

# Ou localement si MongoDB est installé
mongod
```

### 5. Lancer l'API

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

L'API sera disponible à : `http://localhost:8000`

## Documentation API

Une fois l'API lancée, consultez :
- **Swagger UI** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc
- **Health Check** : http://localhost:8000/health

## Endpoints disponibles

### Authentication (`/api/v1/auth`)
- `POST /login` - Login avec Azure AD
- `POST /refresh-token` - Rafraîchir le token
- `POST /verify` - Vérifier un token
- `GET /me` - Profil utilisateur actuel
- `POST /logout` - Déconnexion
- `POST /register` - Inscription nouvel utilisateur

### Formations (`/api/v1/formations`)
- `GET /` - Lister toutes les formations
- `GET /{id}` - Détail d'une formation
- `POST /` - Créer une formation (admin)
- `GET /search/by-skill?skill=Python` - Chercher par compétence
- `GET /filter/by-level?level=intermediate` - Filtrer par niveau
- `GET /stats/summary` - Statistiques sur les formations

### Demandes (`/api/v1/demandes`)
- `POST /` - Créer une demande formation
- `GET /{id}` - Détail d'une demande
- `GET /employee/{id}` - Demandes d'un employé
- `GET /status/{status}` - Demandes par statut
- `PUT /{id}` - Modifier une demande
- `POST /{id}/submit-for-approval` - Soumettre pour approbation
- `POST /{id}/approve` - Approuver (manager/RH)
- `POST /{id}/reject` - Rejeter avec raison
- `GET /{id}/approvals` - Approbations d'une demande
- `GET /pending/for-user/{id}` - Approbations en attente

### Chatbot (`/api/v1/chatbot`)
- `POST /ask` - Poser une question à l'IA
- `POST /analyze-formation-query` - Analyser une query
- `POST /generate-learning-path` - Générer un parcours personnalisé
- `GET /models/status` - Status des modèles
- `POST /chat` - Chat multi-tour
- `POST /skill-recommendation` - Recommandations de compétences
- `GET /formation-suggestion` - Suggestions de formations

## Services

### MongoDB Service (`mongodb_service.py`)
Gestion asynchrone des données persistantes :
- Profils employés
- Demandes de formation
- Historique approvals
- Budgets et certifications

**Fonctions principales:**
```python
# Employes
await create_employe(data)
await get_employe(id)
await update_employe(id, data)
await list_employes()

# Demandes
await create_demande(data)
await get_demande(id)
await get_demandes_by_employee(id)
await get_demandes_by_status(status)
await update_demande(id, data)

# Approvals
await create_approval(data)
await get_approvals_for_demande(id)
await get_pending_approvals_for_user(id)
await update_approval(id, data)
```

### SharePoint Service (`sharepoint_service.py`)
Intégration REST API SharePoint pour :
- Catalogue formations (SharePoint List)
- Sessions de formations
- Demandes (backup entre systèmes)

**Authentification:** Azure AD OAuth 2.0 avec token Bearer

### AI Service (`ai_service.py`)
Chargement et utilisation des modèles fine-tunés :
- **Phi3** : Modèle général
- **SkillFlow** : Modèle fine-tuné pour les formations

**Fonctions principales:**
```python
# Initialiser au démarrage
await init_models()

# Questions/réponses
await answer_question(question, context)
await analyze_formation_query(query)
await generate_learning_path(profile, target_skills)
await get_model_info()
```

## Workflow d'approbation

```
Employé crée demande (SUBMITTED)
         ↓
      Manager (MANAGER_PENDING)
         ↙        ↘
    Approuve    Rejette
    (MANAGER_APPROVED) (MANAGER_REJECTED)
         ↓
    RH/Finances (RH_PENDING)
         ↙        ↘
    Approuve    Rejette
    (RH_APPROVED) (RH_REJECTED)
         ↓
    Formation planifiée (COMPLETED)
```

## Structure de données MongoDB

### Collection: employes
```json
{
  "_id": ObjectId,
  "email": "user@company.com",
  "name": "John Doe",
  "department": "Engineering",
  "role": "Developer",
  "skills": ["Python", "JavaScript"],
  "budget_remaining": 5000.0,
  "last_login": "2024-03-23T10:00:00"
}
```

### Collection: demandes
```json
{
  "_id": ObjectId,
  "employee_id": "emp_123",
  "formation_id": "form_456",
  "status": "manager_pending",
  "justification": "Need Python for new project",
  "budget_requested": 1200.0,
  "intended_start_date": "2024-04-01",
  "created_at": "2024-03-23T10:00:00",
  "updated_at": "2024-03-23T10:00:00"
}
```

### Collection: approvals
```json
{
  "_id": ObjectId,
  "demande_id": "dem_123",
  "approver_id": "mgr_456",
  "approver_role": "manager",
  "status": "approved",
  "comments": "Good investment",
  "approved_at": "2024-03-23T11:00:00"
}
```

## Variables d'environnement importantes

| Variable | Description | Exemple |
|----------|-------------|---------|
| `ENVIRONMENT` | Mode dev/prod | `development` |
| `SECRET_KEY` | Clé secrète JWT | `your-secret-key` |
| `MONGODB_URL` | URL MongoDB | `mongodb://localhost:27017` |
| `AZURE_TENANT_ID` | Tenant Azure AD | `12345678-...` |
| `AZURE_CLIENT_ID` | Client ID Azure AD | `87654321-...` |
| `AZURE_CLIENT_SECRET` | Secret Azure AD | `your-secret` |
| `SHAREPOINT_SITE_URL` | URL site SharePoint | `https://company.sharepoint.com/sites/skillflow` |
| `PHI3_MODEL_PATH` | Chemin modèle Phi3 | `../02_MODELES/.../phi3` |
| `SKILLFLOW_MODEL_PATH` | Chemin modèle SkillFlow | `../02_MODELES/.../skillflow` |

## Lancer en production

```bash
# Avec Uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# Avec Gunicorn + Uvicorn
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Tests

```bash
# Vérifier les imports
python -c "from app.main import app; print('OK')"

# Tester une requête simple
curl http://localhost:8000/health
```

## Dépannage

### Models ne chargeant pas
- Vérifier que les chemins dans `.env` sont corrects
- S'assurer que PyTorch/CUDA sont bien installés
- Vérifier les chemins absolus vs relatifs

### MongoDB connexion échouée
- Vérifier que MongoDB est lancé
- Vérifier l'URL dans `.env`
- Tester : `python -c "import motor; print('OK')"`

### Azure AD problèmes
- Vérifier TENANT_ID, CLIENT_ID, CLIENT_SECRET
- S'assurer que l'app est registered dans Azure
- Vérifier les permissions API

### SharePoint access denied
- Vérifier que le compte a accès au site SharePoint
- Vérifier les noms des Lists (case-sensitive)
- S'assurer que le token Azure AD est valide

## Améliorations possibles (TODO)

- [ ] Token blacklist pour logout
- [ ] Rate limiting par utilisateur
- [ ] Conversation history pour chatbot
- [ ] Cache Redis pour formations
- [ ] Métriques Prometheus
- [ ] Tests unitaires pytest
- [ ] CI/CD GitHub Actions
- [ ] Docker compose pour déploiement
- [ ] Swagger schema custom
- [ ] Logging structuré JSON

## Support

Pour toute question ou problème, consultez l'équipe SkillFlow.
