# 🚀 N8N + SkillFlow Integration - Guide Rapide

**Mise en place complète en 5 minutes**

---

## 📋 Avant de Commencer

✅ N8N installé et en cours d'exécution  
✅ SkillFlow projet cloné  
✅ Python 3.8+  
✅ 2 terminaux disponibles  

---

## ⚡ Étape 1: Lancer l'API SkillFlow

**Terminal 1 - Démarrer l'API:**

```bash
# Aller au dossier SkillFlow
cd C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia

# Activer l'env
.\venv\Scripts\Activate.ps1

# Lancer l'API (port 8001)
python skillflow_api.py
```

✅ **Résultat attendu:**
```
║════════════════════════════════════════╗
║    SkillFlow API - Running ✓            ║
║════════════════════════════════════════║
║  http://localhost:8001/docs             ║
║  http://localhost:8001/health (check)   ║
║════════════════════════════════════════╝
```

---

## 🔗 Étape 2: Importer le Workflow dans N8N

### Option A: Via l'Interface N8N (Recommandée) 🎨

1. **Ouvrir N8N**
   ```
   http://localhost:5678
   ```

2. **Créer un nouveau Workflow**
   - Cliquer sur le **+** (New Workflow)
   - OU Menu → Import Workflow

3. **Importer le fichier JSON**
   - Choisir: `SkillFlow_Workflow_Final.json`
   - Cliquer **Import**
   - Le workflow apparaît avec tous les nodes

4. **Sauvegarder**
   - Cliquer **Save**
   - Donner un nom: `SkillFlow Formation IA`

### Option B: Copier-Coller le JSON

```bash
# Depuis PowerShell (Terminal 1 ou 2)
cd C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia

# Copier le contenu JSON
Get-Content SkillFlow_Workflow_Final.json | Set-Clipboard
```

Puis dans N8N:
1. Menu → **Workflows**
2. **New** → **Paste Workflow**
3. Coller le JSON
4. **Import** → **Save**

---

## ✅ Étape 3: Vérifier la Configuration

### Nodes Essentiels à Vérifier

**1️⃣ Webhook - Bouton Site**
```
POST /n8n/skillflow
```
- ✅ Authentification: None
- ✅ HTTP Method: POST

**2️⃣ Code - Parse Input**
```javascript
// Extrait les paramètres
sujet: "Python" (par défaut)
niveau: "Débutant" (par défaut)
langue: "fr" (par défaut)
```

**3️⃣ HTTP Request - SkillFlow API**
```
URL: http://localhost:8001/api/v1/generate-formation
Method: POST
Headers: Content-Type: application/json
```

**4️⃣ Code - Format Response**
```javascript
// Formate la réponse pour affichage
```

---

## 🧪 Étape 4: Tester l'Intégration

### Test 1: Webhook Direct

**Terminal 2 (nouveau):**

```bash
# Appeler le webhook directement
curl -X POST http://localhost:3000/webhook/n8n/skillflow ^
  -H "Content-Type: application/json" ^
  -d '{
    "sujet": "Python",
    "niveau": "Débutant",
    "langue": "fr"
  }'
```

**Résultat attendu:**
```json
{
  "success": true,
  "formation": {
    "sujet": "Python",
    "niveau": "Débutant",
    "contenu": "..."
  }
}
```

### Test 2: Via l'Interface N8N

1. Ouvrir le workflow dans N8N
2. Cliquer sur **Execute Workflow** (play ▶️)
3. Voir les résultats en temps réel

---

## 🐛 Dépannage

### ❌ Erreur: "Cannot connect to 127.0.0.1:8001"

**Vérifier:**
```bash
# Terminal 1 - L'API est lancée?
# Voir: http://localhost:8001/health

# Si pas lancée:
docker ps  # Si N8N en Docker
# ou
python skillflow_api.py
```

### ❌ Erreur: "Webhook URL not found"

**Solution:**
1. Vérifier le chemin dans le webhook: `/n8n/skillflow`
2. Vérifier que le webhook est sauvegardé
3. Cliquer **Listen** si N8N demande

### ❌ Erreur: "Port 8001 already in use"

```bash
# Tuer le processus qui utilise 8001
netstat -ano | findstr :8001
taskkill /PID <PID> /F

# Puis relancer
python skillflow_api.py
```

---

## 🎯 API Endpoints Disponibles

Tous accessibles via le workflow N8N:

| Endpoint | Méthode | Paramètres |
|----------|---------|-----------|
| `/api/v1/generate-formation` | POST | `sujet, niveau, langue, temperature` |
| `/api/v1/ask-question` | POST | `question, contexte, domaine` |
| `/api/v1/detect-domain` | POST | `texte, threshold` |
| `/api/v1/list-domains` | GET | — |
| `/api/v1/vocal-response` | POST | `domaine, question, niveau` |
| `/health` | GET | — |

📖 **Docs complets:** http://localhost:8001/docs

---

## 📊 Flux Complet

```
┌─────────────────────────────────────────────────────────┐
│  Utilisateur / Site Web / Application                   │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼ (POST /n8n/skillflow)
┌─────────────────────────────────────────────────────────┐
│  N8N Webhook                                            │
│  - Reçoit: sujet, niveau, langue                       │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼ (Parse + Format)
┌─────────────────────────────────────────────────────────┐
│  N8N Code Nodes                                         │
│  - Extrait paramètres                                  │
│  - Prépare l'appel API                                 │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼ (HTTP POST)
┌─────────────────────────────────────────────────────────┐
│  SkillFlow API (Port 8001)                             │
│  - Génère formation                                    │
│  - Répond à questions                                 │
│  - Détecte domaines                                   │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼ (JSON Response)
┌─────────────────────────────────────────────────────────┐
│  N8N Format Response                                    │
│  - Prépare la sortie                                  │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼ (Retour au webhook)
┌─────────────────────────────────────────────────────────┐
│  Utilisateur / Site Web                                │
│  - Reçoit la formation générée                        │
└─────────────────────────────────────────────────────────┘
```

---

## 💡 Conseils Utiles

### Pour Déboguer un Node N8N

1. Cliquer sur le node
2. À droite → **Inspect** (loupe 🔍)
3. Voir Input/Output en temps réel
4. Utiliser **Execute** pour tester un node seul

### Monitorer les Requêtes API

```bash
# Dans un Terminal 3, voir les logs en temps réel
python skillflow_api.py
# Voir toutes les requêtes: 127.0.0.1:8001 - POST /api/v1/...
```

### Customiser le Workflow

1. Ajouter des validations (node "If")
2. Ajouter des logs (node "Code")
3. Ajouter des transformations de données
4. Intégrer d'autres services (Slack, Email, DB, etc.)

---

## 🚀 Prochaines Étapes

- ✅ **Intégration réussie?** → Lire [N8N_INDEX.md](N8N_INDEX.md) pour les détails
- 🔧 **Customiser le workflow?** → Voir [N8N_CONFIGURATION_COMPLETE.md](N8N_CONFIGURATION_COMPLETE.md)
- 📞 **Ajouter des nodes?** → Consulter [N8N_COPY_PASTE_EXACT.md](N8N_COPY_PASTE_EXACT.md)
- 🐛 **Problèmes?** → [N8N_TROUBLESHOOTING.md](N8N_TROUBLESHOOTING.md)

---

## 📞 Support

```bash
# Vérifier l'API
curl http://localhost:8001/health

# Voir la doc interactive
http://localhost:8001/docs

# Voir N8N
http://localhost:5678
```

---

**✅ Vous êtes prêt!** Lancez les 2 services et testez l'intégration. 🎉
