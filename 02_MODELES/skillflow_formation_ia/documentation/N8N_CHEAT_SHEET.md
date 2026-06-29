# 📋 CHEAT SHEET - SkillFlow N8N Workflow

## ⚡ DÉMARRAGE (Copy-Paste en 3 terminaux)

### Terminal 1
```bash
ollama serve
```

### Terminal 2
```bash
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia
.\venv\Scripts\Activate.ps1
uvicorn skillflow_api:app --host 0.0.0.0 --port 8001 --reload
```

### Terminal 3
```bash
n8n start
```

---

## 📥 IMPORT WORKFLOW (3 clics)

1. http://localhost:5678 → Menu ☰
2. Workflows → "..." → Import
3. `SkillFlow_Workflow_Final.json`

---

## 🔧 CONFIG (1 minute par nœud)

*Double-cliquer sur CHAQUE nœud 🦙:*

```
BaseURL: http://localhost:11434
Model: tinyllama (ou mistral)
Temp: 0.5-0.8
Tokens: 1000-3000
```

---

## 🧪 TEST WEBHOOK

```bash
curl -X POST http://localhost:5678/webhook/n8n/skillflow \
  -H "Content-Type: application/json" \
  -d '{"sujet":"Python","niveau":"Débutant","langue":"fr"}'
```

**Réponse:** JSON avec `status: "success"` + formation générée

---

## 🎯 LES 12 NŒUDS

| # | Nom | Type | Action |
|---|-----|------|--------|
| ① | Webhook | Webhook | Écoute POST |
| ② | Parse | Code | Format input |
| ③ | SkillFlow API | HTTP | GET formation |
| ④ | Analyse 1 | Code | Parse réponse |
| ⑤ | Analyse 2 | Code | Prépare prompt |
| ⑥ | Orchestrator | Ollama | tinyllama 0.5 |
| ⑦ | Mistral | Ollama | mistral 0.8 |
| ⑧ | Format | Code | Parse JSON |
| ⑨ | Save | HTTP | POST dataset |
| ⑩ | Assemble | Code | JSON final |
| ⑪ | Vocal | Ollama | tinyllama 0.6 |
| ⑫ | Response | HTTP | Retour site |

---

## 📊 FLUX SIMPLIFIÉ

```
POST /webhook/n8n/skillflow
        ↓
    Parse input
        ↓
    Call API 8001
        ↓
    Ollama Orchestrator (valide)
        ↓
    Ollama Mistral (génère)
        ↓
    Save dataset
        ↓
    Ollama Vocal (résumé)
        ↓
    POST response
```

---

## 🔗 TOUS LES URLS

| Service | URL | Port |
|---------|-----|------|
| N8N | http://localhost:5678 | 5678 |
| SkillFlow API | http://localhost:8001 | 8001 |
| Ollama | http://localhost:11434 | 11434 |
| Webhook | http://localhost:5678/webhook/n8n/skillflow | test |

---

## ✅ ERROR CHECKLIST

- [ ] Terminal 1 tourne (`ollama serve`)
- [ ] Terminal 2 tourne (`uvicorn...port 8001`)
- [ ] Terminal 3 tourne (`n8n start`)
- [ ] Modèles: `ollama list` → tinyllama, mistral
- [ ] API healthy: `curl http://localhost:8001/health`
- [ ] N8N up: http://localhost:5678
- [ ] Workflow imported
- [ ] Ollama URLs = `http://localhost:11434` (3x)

---

## 🚨 ERREURS RAPIDES

| Erreur | Fix |
|--------|-----|
| `ECONNREFUSED 8001` | `uvicorn` terminal 2 pas lancé |
| `Model not found` | `ollama pull tinyllama mistral` |
| `ECONNREFUSED 11434` | `ollama serve` terminal 1 pas lancé |
| `Timeout` | Augmenter timeout nœud Ollama → 300s |
| `JSON Parse` | Vérifier syntaxe JavaScript stricte |
| `$node undefined` | Vérifier nom nœud exact (case-sensitive) |

---

## 💡 TIPS

✅ Tous les nœuds Ollama = MÊME base URL  
✅ Expressions: `={{ }}` pas `{{ }}`  
✅ Code return: `{ json: {...} }`  
✅ Connections: pas de boucles!  
✅ Modèles: télécharger avant lanche  
✅ Tokens: plus petit = plus rapide  

---

## 🏎️ PERFS

- Formation complète: **5-10 sec**
- Orchestrator: **2-3 sec**
- Mistral gen: **3-5 sec**
- Vocal: **1-2 sec**
- Save: **<0.5 sec**

---

## 📁 DOCS

| Doc | Lire si... |
|-----|-----------|
| README_N8N_QUICK_START.md | veux juste lancer |
| N8N_COPY_PASTE_EXACT.md | dois configurer chaque nœud |
| N8N_CONFIGURATION_COMPLETE.md | veux TOUT comprendre |
| N8N_TROUBLESHOOTING.md | erreur ❌ |
| N8N_INDEX.md | perdu 🧭 |
| skillflow_api.py | voir le code |

---

**TL;DR:** 3 terminals → import workflow → test curl → ✅ BOOM done!

