# 🚀 SkillFlow + N8N Workflow - Quick Start

## Qu'est-ce que c'est?

**Workflow N8N complet** qui intègre **skillflow.py** pour générer des formations IA via orchestration multi-agents Ollama.

```
[Site] → N8N Webhook → SkillFlow API → Ollama Orchestrator → Mistral Generator → Save Dataset → [Site]
```

---

## 3️⃣ DÉMARRAGE RAPIDE

### ① Terminal 1 - Ollama
```bash
ollama serve
```

### ② Terminal 2 - SkillFlow API
```bash
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia
.\venv\Scripts\Activate.ps1
uvicorn skillflow_api:app --host 0.0.0.0 --port 8001 --reload
```

### ③ Terminal 3 - N8N
```bash
n8n start
```

✅ **Vérifier accès:**
- SkillFlow API: http://localhost:8001/health
- N8N: http://localhost:5678
- Ollama: http://localhost:11434

---

## 📥 IMPORTER WORKFLOW

1. **Ouvrir N8N** → http://localhost:5678
2. **Menu ☰** → **Workflows** → **"..." → Import**
3. **Sélectionner** `SkillFlow_Workflow_Final.json`
4. **Vérifier** que tous les nœuds sont importés:
   - ✅ Webhook
   - ✅ 2x Code Parse
   - ✅ HTTP SkillFlow
   - ✅ 3x Ollama (Orchestrator, Mistral, Vocal)
   - ✅ HTTP Save
   - ✅ Code Assemble
   - ✅ HTTP Response

---

## 🔧 CONFIGURATION

### **Chaque nœud Ollama = même URL:**
```
Base URL: http://localhost:11434
```

**Double-cliquer sur les 3 nœuds 🦙:**
- 🦙 Ollama - Orchestrator (tinyllama)
- 🦙 Ollama - Mistral (mistral)  
- 🦙 Ollama - Vocal (tinyllama)

**Et mettre:**
```json
{
  "baseURL": "http://localhost:11434"
}
```

### **Modèles Ollama requis:**
```bash
ollama pull tinyllama
ollama pull mistral
```

---

## 🧪 TEST COMPLET

### Via Postman / cURL
```bash
curl -X POST http://localhost:5678/webhook/n8n/skillflow \
  -H "Content-Type: application/json" \
  -d '{
    "sujet": "Python",
    "niveau": "Débutant",
    "langue": "fr"
  }'
```

### Via Navigateur
1. N8N → Menu ☰ → Workflows → Select "SkillFlow_Workflow_N8N"
2. **Click** le Webhook "Webhook - Bouton Site"
3. **Copy** l'URL publique
4. **Test URL** dans un nouvel onglet (GET) ou Postman (POST)

---

## 📊 FLUX COMPLET

```
┌─────────────────────────────────────────────────────────┐
│  USER INPUT: sujet="Python", niveau="Débutant"         │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
        ┌────────────────────┐
        │ ① Code - Parse     │ ← Format les données
        └────────┬───────────┘
                 │
                 ▼
    ┌───────────────────────────┐
    │ ② HTTP - SkillFlow API    │ ← Appel API 8001
    │   /api/v1/generate-...    │
    └────────┬──────────────────┘
             │
             ▼
    ┌────────────────────┐
    │ ③ Code - Parse 1   │ ← Valide réponse
    └────────┬───────────┘
             │
             ▼
    ┌────────────────────┐
    │ ④ Code - Parse 2   │ ← Prépare prompt
    └──┬──────────────┬──┘
       │              │
       ▼              ▼
  ┌──────────────┐  ┌────────────────┐
  │ ⑤ Ollama     │  │ ⑨ Ollama Vocal │
  │ Orchestrator │  │ TinyLlama      │
  │ TinyLlama    │  └────────┬───────┘
  └──────┬───────┘           │
         │                   │
         ▼                   │
  ┌──────────────┐           │
  │ ⑥ Ollama     │           │
  │ Mistral      │           │
  │ (3000 tokens)│           │
  └──────┬───────┘           │
         │                   │
         ▼                   │
  ┌──────────────┐           │
  │ ⑦ Code Fmt   │           │
  └──────┬───────┘           │
         │                   │
         ▼                   │
  ┌──────────────┐           │
  │ ⑧ HTTP Save  │           │
  │ Dataset      │           │
  └──────┬───────┘           │
         │                   │
         ▼                   │
  ┌──────────────────────┐   │
  │ ⑨ Code - Assemble    │◄──┘
  └──────┬───────────────┘
         │
         ▼
    ┌─────────────────┐
    │ ⑩ HTTP Response │ ← JSON back to site
    │ POST :3000      │
    └─────────────────┘
```

---

## 📁 FICHIERS

| Fichier | Description |
|---------|-------------|
| `skillflow_api.py` | **FastAPI wrapper** pour SkillFlow |
| `SkillFlow_Workflow_Final.json` | **Workflow N8N complet** (import-ready) |
| `N8N_CONFIGURATION_COMPLETE.md` | **Guide détaillé** chaque nœud |
| `README_N8N_QUICK_START.md` | **Ce fichier** - démarrage rapide |

---

## 🔍 TESTER CHAQUE ENDPOINT

```bash
# 1. Health check
curl http://localhost:8001/health

# 2. List domains
curl http://localhost:8001/api/v1/domains

# 3. Detect domain
curl -X POST http://localhost:8001/api/v1/detect-domain \
  -H "Content-Type: application/json" \
  -d '{"texte": "Je veux apprendre Python", "threshold": 0.5}'

# 4. Generate formation
curl -X POST http://localhost:8001/api/v1/generate-formation \
  -H "Content-Type: application/json" \
  -d '{"sujet": "Python", "niveau": "Débutant"}'

# 5. Swagger UI
http://localhost:8001/docs
```

---

## 🆘 ERREURS COURANT

### ❌ "Connection refused 8001"
```bash
# Terminal 2 - vérifier que c'est lancé:
uvicorn skillflow_api:app --host 0.0.0.0 --port 8001 --reload
```

### ❌ "Model tinyllama not found"
```bash
# Terminal 1:
ollama pull tinyllama
ollama pull mistral
```

### ❌ "N8N connection refused"
```bash
# Terminal 3:
n8n start
```

### ❌ "JSON parse error in Code node"
- Vérifier syntaxe JavaScript exacte
- Vérifier les quotes, crochets, virgules
- Copier depuis `N8N_CONFIGURATION_COMPLETE.md`

### ❌ "Ollama timeout"
- Augmenter timeout nœud Ollama à 300s
- Vérifier que modèles téléchargés: `ollama list`
- Vérifier port 11434 accessible

---

## 🎯 RÉSULTAT ATTENDU

**Workflow complet en 5 secondes:**

1. ✅ Site envoie `sujet + niveau`
2. ✅ N8N parse les données
3. ✅ Appel SkillFlow API
4. ✅ Orchestrator Ollama valide structure
5. ✅ Mistral génère formation JSON
6. ✅ Dataset sauvegardé
7. ✅ Script vocal généré
8. ✅ Réponse renvoyée au site

**JSON Réponse finale:**
```json
{
  "status": "success",
  "message": "Formation générée et sauvegardée",
  "formation": {...},
  "fichier_sauvegarde": "data/generated_datasets/...",
  "etapes": ["✅ Détection", "✅ API Call", ...]
}
```

---

## 📚 DOCUMENTATION COMPLÈTE

👉 Ouvrir: `N8N_CONFIGURATION_COMPLETE.md` pour configuration détaillée de chaque nœud

---

## ✨ PROCHAINES ÉTAPES

- [ ] Lancer 3 terminaux
- [ ] Tester endpoints SkillFlow API
- [ ] Importer workflow dans N8N
- [ ] Configurer URLs Ollama dans chaque nœud
- [ ] Tester webhook via curl/Postman
- [ ] Intégrer URL webhook dans site web
- [ ] Monitorer dataset généré

---

**✅ Skillflow.py COMPLETEMENT INTÉGRÉ!**

Pas de app.py - **SkillFlow API remplace** avec endpoints complètement liés au workflow N8N.
