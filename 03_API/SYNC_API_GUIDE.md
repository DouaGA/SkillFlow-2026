# SkillFlow API - Synchronisation Bidirectionnelle SharePoint ↔ MongoDB

## Architecture

```
Frontend (SPFx) 
    ↓↑ (HTTP REST)
Backend API (Gestionnaire Central)
    ├→ MongoDB (persistence)
    ├→ SharePoint (sync bidirectionnelle)
    └→ WebSocket (temps réel)
```

## Endpoints Disponibles

### 1. Créer une Demande (Auto-Sync)
```bash
POST /api/v1/demandes/create
Content-Type: application/json

{
  "employee_id": "emp-123",
  "employee_email": "user@company.com",
  "employee_name": "John Doe",
  "formation_id": "form-456",
  "formation_title": "Python Avancé",
  "justification": "Améliorer compétences Python pour projet AI",
  "intended_start_date": "2026-04-15",
  "budget_requested": 1500
}

Response:
{
  "status": "success",
  "demande_id": "507f1f77bcf86cd799439011",
  "message": "Demande créée et synchronisée",
  "data": {...}
}
```

**Automatiquement:**
✓ Créée en MongoDB
✓ Synchronisée vers SharePoint (DemandesFormation)
✓ Notifiée aux clients WebSocket

### 2. Créer une Formation (Auto-Sync)
```bash
POST /api/v1/formations/create
Content-Type: application/json

{
  "title": "Python Avancé",
  "description": "Formation avancée en Python et asyncio",
  "domain": "Programmation",
  "level": "Avancé",
  "duration": 40,
  "provider": "Expert-Training",
  "cost": 1500,
  "code": "PYTH-ADV-001",
  "skills": ["Python", "asyncio", "FastAPI"]
}

Response:
{
  "status": "success",
  "formation_id": "507f1f77bcf86cd799439012",
  "message": "Formation créée et synchronisée",
  "data": {...}
}
```

**Automatiquement:**
✓ Créée en MongoDB
✓ Synchronisée vers SharePoint (CatalogueFormations)
✓ Notifiée aux clients WebSocket

### 3. Mettre à Jour une Demande (Auto-Sync)
```bash
POST /api/v1/demandes/{demande_id}/update
Content-Type: application/json

{
  "status": "Approuvée",
  "manager_email": "manager@company.com",
  "manager_nom": "Jane D"
}

Response:
{
  "status": "success",
  "message": "Demande mise à jour et synchronisée",
  "data": {...}
}
```

**Automatiquement:**
✓ Modifiée en MongoDB
✓ Synchronisée vers SharePoint
✓ Notifiée aux clients WebSocket

### 4. Récupérer et Fusionner SharePoint ↔ MongoDB
```bash
GET /api/v1/sync/pull-sharepoint

Response:
{
  "status": "success",
  "message": "Données synchronisées",
  "formations": [...],
  "demandes": [...]
}
```

**Automatiquement:**
✓ Récupère données de SharePoint
✓ Fusionne avec MongoDB
✓ Ajoute les nouveaux items de SharePoint
✓ Notifie les clients WebSocket

### 5. WebSocket - Synchronisation en Temps Réel
```javascript
// Frontend (JavaScript)
const ws = new WebSocket('ws://localhost:8000/ws?user_id=user-123');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  
  if (message.event === 'demande_created') {
    console.log('Nouvelle demande:', message.data);
    // Rafraîchir UI
  }
  
  if (message.event === 'demande_updated') {
    console.log('Demande modifiée:', message.data);
    // Rafraîchir UI
  }
  
  if (message.event === 'formation_created') {
    console.log('Nouvelle formation:', message.data);
    // Rafraîchir UI
  }
  
  if (message.event === 'sync_status') {
    console.log('Statut sync:', message.status, message.message);
  }
};

// Envoyer un message de test
ws.send(JSON.stringify({
  type: 'ping'
}));
```

## Configuration SharePoint (Sync Réelle)

### Étape 1: Créer une Azure App Registration

1. Allez à https://portal.azure.com
2. Azure Active Directory → App registrations → New registration
3. Nom: "SkillFlow API"
4. Supported account types: "Accounts in this organizational directory only"
5. Redirect URI: `http://localhost:8000/auth/callback`

### Étape 2: Générer les Secrets

1. Certificates & secrets → New client secret
2. Copier le **Client ID** (Application ID)
3. Copier le **Client Secret** (Value)

### Étape 3: Configurer les Permissions React

1. API permissions → Add a permission
2. Microsoft Graph → Application permissions
3. Ajouter:
   - `Sites.ReadWrite.All`
   - `List.ReadWrite.All`
   - `ListItem.ReadWrite.All`

### Étape 4: Configurer le .env

```bash
# .env ou .env.sharepoint
AZURE_TENANT_ID=yml6b.onmicrosoft.com
AZURE_CLIENT_ID=<copier client-id du portail>
AZURE_CLIENT_SECRET=<copier secret du portail>
SHAREPOINT_SITE_ID=<récupéré auto>
```

### Étape 5: Tester la Connection

```bash
GET /api/v1/sync/pull-sharepoint
```

Devrait voir les données depuis SharePoint fusionnées!

## Mode Démo (Sans Azure)

Si Azure non configuré:
- ✓ Tout fonctionne en mode local MongoDB
- ⚠ Les données ne sync pas vers SharePoint
- ✓ Les WebSocket et temps réel fonctionnent
- ✓ Parfait pour développement/testing

### Utiliser le Mode Démo:

```bash
# Les endpoints functions normalement, juste sans SharePoint sync
POST /api/v1/demandes/create  # ✓ Créée en MongoDB, ⚠ pas sync SharePoint
GET /api/v1/sync/pull-sharepoint  # Retourne données MongoDB uniquement
```

## Architecture Détaillée du Flux

### Réception d'une Demande:

```
Frontend (SPFx)
    ↓
POST /api/v1/demandes/create
    ↓
Backend:
  1. Créer en MongoDB
  2. Si Azure config:
     - Authentifier via OAuth
     - POST vers SharePoint REST API
     - Marquer comme "synced_to_sharepoint"
  3. Notifier via WebSocket
    ↓
Réponse success + ID
    ↓
Front reçoit via WebSocket l'événement "demande_created"
    ↓
UI rafraîchit instantanément
```

### Mise à Jour d'une Demande:

```
Frontend modifie via:
    ↓
POST /api/v1/demandes/{demande_id}/update
    ↓
Backend:
  1. Mettre à jour en MongoDB
  2. Si Azure config:
     - Synchroniser vers SharePoint
  3. Notifier les clients WebSocket
    ↓
Tous les clients connectés reçoivent l'update en temps réel
```

### Récupération depuis SharePoint (Scheduled):

```
Backend Timer (toutes les 5 min) ou
Frontend appelle: GET /api/v1/sync/pull-sharepoint
    ↓
Backend:
  1. Authentifier via OAuth
  2. Récupérer de SharePoint
  3. Fusionner avec MongoDB (évite doublons)
  4. Ajouter les items nouveaux
  5. Notifier tous les clients WebSocket
    ↓
Frontend reçoit la liste complète + événements WebSocket
```

## Fichiers Nouveaux

- `app/sharepoint_sync.py` - Module de sync SharePoint (Microsoft Graph API)
- `app/websocket_manager.py` - Module de gestion WebSocket
- `.env.sharepoint` - Configuration pour Azure

## Test Complet

```bash
# 1. Démarrer le backend
cd 03_API
python run.py

# 2. Dans un autre terminal, tester création de demande
curl -X POST http://localhost:8000/api/v1/demandes/create \
  -H "Content-Type: application/json" \
  -d '{
    "employee_id": "emp-123",
    "employee_email": "user@company.com",
    "employee_name": "John Doe",
    "formation_id": "form-456",
    "formation_title": "Python Avancé",
    "justification": "Test sync",
    "intended_start_date": "2026-04-15"
  }'

# 3. Tester récupération SharePoint
curl http://localhost:8000/api/v1/sync/pull-sharepoint

# 4. Ouvrir le WebSocket dans le frontend
# ws://localhost:8000/ws?user_id=user-123
```

## Dépannage

**Erreur: "Authentification SharePoint échouée"**
- Solution: Configurez AZURE_CLIENT_ID et AZURE_CLIENT_SECRET

**WebSocket non fonctionne**
- Solution: Vérifier que le frontend utilise `ws://` et non `http://`

**Les données de SharePoint ne s'ajoutent pas**
- Solution: Vérifier que les noms de liste sont exacts: "DemandesFormation", "CatalogueFormations"

**Duplication de données**
- Normal! Le sync fusionne par titre. Même si synced deux fois, une seule reste
