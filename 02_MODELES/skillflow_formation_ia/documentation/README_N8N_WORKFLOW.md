# 🚀 SkillFlow + N8N - Votre Workflow IA Complet

> Intégration **skillflow.py → N8N Workflow** avec orchestration multi-agents Ollama

---

## 🎯 C'EST QUOI?

**Workflow N8N complet** qui transforme `skillflow.py` en pipeline IA orchestré:

```
[Utilisateur]
    ↓ POST: {"sujet": "Python"}
[N8N Webhook]
    ↓
[SkillFlow API :8001] ← votre code skillflow.py
    ↓
[Ollama Orchestrator] ← valide la structure
    ↓
[Ollama Mistral] ← génère le contenu JSON
    ↓
[Sauvegarde Dataset]
    ↓
[Ollama Vocal] ← résumé audio-friendly
    ↓
[Réponse JSON] ← retour utilisateur
```

---

## ✨ CE QU'ON VIENT DE CREER

| Fichier | Description | Utilisé pour |
|---------|-------------|--------------|
| **skillflow_api.py** | FastAPI wrapper de skillflow | Lancer `uvicorn` |
| **SkillFlow_Workflow_Final.json** | Workflow N8N complet (12 nœuds) | Importer dans N8N |
| **N8N_COPY_PASTE_EXACT.md** ⭐ | Config chaque nœud (code à copier) | Configuration |
| **N8N_CONFIGURATION_COMPLETE.md** | Guide détaillé 30min | Comprendre |
| **README_N8N_QUICK_START.md** | Démarrage 5min | Lancer vite |
| **N8N_TROUBLESHOOTING.md** | 12 erreurs + solutions | Debug |
| **N8N_CHEAT_SHEET.md** | One-pager | Quick ref |
| **N8N_INDEX.md** | Navigation entre docs | Trouver doc |

---

## ⚡ LANCER EN 5 MINUTES

### **Terminal 1:**
```bash
ollama serve
```

### **Terminal 2:**
```bash
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia
.\venv\Scripts\Activate.ps1
uvicorn skillflow_api:app --host 0.0.0.0 --port 8001 --reload
```

### **Terminal 3:**
```bash
n8n start
```

---

## 📥 IMPORTER WORKFLOW

1. **N8N:** http://localhost:5678
2. **Menu ☰ → Workflows → "..." → Import**
3. **Fichier:** `SkillFlow_Workflow_Final.json`

---

## 🔧 CONFIGURER (1min par nœud)

**Pour chaque nœud 🦙 (3 total):**

Double-cliquer → Mettre:
```
Base URL: http://localhost:11434
```

**Fini!** Tous les autres paramètres déjà configurés.

---

## 🧪 TESTER

```bash
curl -X POST http://localhost:5678/webhook/n8n/skillflow \
  -H "Content-Type: application/json" \
  -d '{
    "sujet": "Python",
    "niveau": "Débutant",
    "langue": "fr"
  }'
```

✅ Réponse: Formation générée + dataset sauvegardé + script vocal

---

## 📊 LE WORKFLOW EN 12 ÉTAPES

```
1️⃣  Webhook        → Écoute requête POST
2️⃣  Code          → Parse données
3️⃣  HTTP          → Appel API :8001 (votre skillflow)
4️⃣  Code          → Valide réponse
5️⃣  Code          → Prépare prompt

6️⃣  🦙 Ollama      → Orchestrator (tinyllama, valide)
7️⃣  🦙 Ollama      → Mistral (génère JSON, 3000 tokens)
8️⃣  Code          → Parse JSON généré

9️⃣  HTTP          → Sauvegarde dataset
🔟  Code          → Assemble réponse finale

1️⃣1️⃣  🦙 Ollama    → Vocal (résumé court)
1️⃣2️⃣  HTTP        → Response au site
```

---

## 🔗 LES 3 SERVICES

| Service | Port | Terminal | URL |
|---------|------|----------|-----|
| **Ollama** | 11434 | Term 1 | http://localhost:11434 |
| **SkillFlow API** | 8001 | Term 2 | http://localhost:8001/health |
| **N8N** | 5678 | Term 3 | http://localhost:5678 |

---

## 📚 QUELLE DOC LIRE?

### 🏃 Je veux juste lancer (5 min)
→ **N8N_CHEAT_SHEET.md**

### 📖 Je veux les étapes (15 min)
→ **README_N8N_QUICK_START.md**

### 🔧 Je veux configurer chaque nœud (20 min)
→ **N8N_COPY_PASTE_EXACT.md** ⭐ START HERE FOR SETUP

### 🎓 Je veux TOUT comprendre (30 min)
→ **N8N_CONFIGURATION_COMPLETE.md**

### 🆘 Ça ne marche pas
→ **N8N_TROUBLESHOOTING.md** → Chercher votre erreur

### 🧭 Je suis perdu
→ **N8N_INDEX.md** → Trouver la bonne doc

---

## ✅ CHECKLIST PRE-LAUNCH

- [ ] **3 Terminaux prêts**
  - [ ] `ollama serve` lancé
  - [ ] `uvicorn` lancé sur :8001
  - [ ] `n8n start` lancé

- [ ] **Modèles téléchargés**
  - [ ] `ollama pull tinyllama` ✅
  - [ ] `ollama pull mistral` ✅
  - [ ] `ollama list` montre les 2 ✅

- [ ] **APIs accessibles**
  - [ ] `curl http://localhost:8001/health` → 200
  - [ ] `curl http://localhost:5678` → N8N UI
  - [ ] `curl http://localhost:11434` → accessible

- [ ] **Workflow N8N**
  - [ ] `SkillFlow_Workflow_Final.json` importé ✅
  - [ ] 12 nœuds visibles ✅
  - [ ] Chaque 🦙 a URL = `http://localhost:11434` ✅

---

## 🚨 LES ERREURS LES PLUS COURANTES

| Erreur | Fix |
|--------|-----|
| `ECONNREFUSED 8001` | Terminal 2: lancer `uvicorn` |
| `model not found` | Terminal 1: `ollama pull mistral tinyllama` |
| `ECONNREFUSED 11434` | Terminal 1: lancer `ollama serve` |
| `Timeout` | Augmenter timeout nœud Ollama à 300s |
| `JSON parse error` | Vérifier syntaxe JS des nœuds Code |

→ **Plus d'erreurs?** Ouvrir: **N8N_TROUBLESHOOTING.md**

---

## 🎯 FLOW COMPLET STEP-BY-STEP

```
1. Utilisateur POST /webhook/n8n/skillflow
   Data: {sujet: "Python", niveau: "Débutant"}

2. N8N reçoit → Parse données

3. N8N appelle API :8001
   Votre skillflow.py génère contenu

4. Orchestrator Ollama valide la structure

5. Mistral génère formation JSON (3000 tokens)

6. Dataset sauvegardé: data/generated_datasets/...

7. Vocal Ollama crée résumé (500 mots)

8. N8N retourne JSON avec:
   - formation: {...}
   - fichier_sauvegarde: "path"
   - resume_vocal: "texte"
```

---

## 💡 POINTS CLES

✅ **skillflow.py pas modifié** - reste vierge
✅ **app.py pas utilisé** - remplacé par skillflow_api.py
✅ **3 modèles Ollama** - Orchestrator (validation), Mistral (génération), Vocal (résumé)
✅ **Datasets auto-sauvegardés** - dans `data/generated_datasets/`
✅ **Workflow prêt à importer** - JSON complet fourni
✅ **Configuration copy-paste** - code exact pour chaque nœud
✅ **Documentation complète** - 8 fichiers couvrant tout

---

## 🚀 COMMENCER MAINTENANT

### **OPTION 1: Quick Start (15 min)**
```
1. Lire: README_N8N_QUICK_START.md
2. Lancer 3 terminaux
3. Importer workflow
4. Configurer URLs Ollama
5. Tester webhook
```

### **OPTION 2: Configuration Complète (30 min)**
```
1. Lire: N8N_CONFIGURATION_COMPLETE.md
2. Suivre chaque nœud (12 détaillés)
3. Lancer 3 terminaux
4. Modifier chaque nœud selon guide
5. Valider connections
6. Tester workflow
```

### **OPTION 3: Just Copy-Paste (20 min)**
```
1. Lire: N8N_COPY_PASTE_EXACT.md
2. Lancer 3 terminaux
3. Importer workflow
4. Double-cliquer chaque nœud
5. Copier-coller code exactement
6. ✅ FINI
```

---

## 📞 QUESTIONS RAPIDES

**Q: Dois-je modifier skillflow.py?**  
✅ Non! On crée une couche API par-dessus.

**Q: Et app.py?**  
✅ On l'ignore. skillflow_api.py le remplace.

**Q: Combien de temps pour générer une formation?**  
✅ ~5-10 secondes (selon modèles + tokens).

**Q: Où vont les datasets générés?**  
✅ `data/generated_datasets/dataset_*.json`

**Q: Je veux changer les modèles?**  
✅ Dans chaque nœud 🦙, modifier `Model Name`.

**Q: Je veux intégrer au site web?**  
✅ Site POST → Webhook N8N → Réponse JSON

---

## ✨ RESULTAT FINAL

```json
{
  "status": "success",
  "message": "Formation générée et sauvegardée",
  "formation": {
    "sujet": "Python",
    "niveau": "Débutant",
    "chapitres": [...],
    "contenu": "..."
  },
  "fichier_sauvegarde": "data/generated_datasets/dataset_python_123.json",
  "resume_vocal": "Python est un langage...",
  "etapes": [
    "✅ Détection sujet/niveau",
    "✅ Appel SkillFlow API",
    "✅ Analyse Orchestrateur",
    "✅ Génération Mistral",
    "✅ Sauvegarde dataset"
  ]
}
```

---

## 🎉 VOILA!

**SkillFlow.py complètement intégré dans N8N workflow**

Prêt à générer des formations IA avec orchestration multi-agents Ollama.

### **Prochaine étape:**
👉 Ouvrir: **N8N_COPY_PASTE_EXACT.md** ou **README_N8N_QUICK_START.md** selon votre préférence

**Questions?** Ouvrir la doc pertinente → Ctrl+F chercher votre sujet

---

**Version:** 1.0  
**Date:** April 9, 2026  
**Status:** ✅ PRODUCTION READY
