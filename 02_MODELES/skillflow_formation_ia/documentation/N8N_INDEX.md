# 📚 INDEX - SkillFlow + N8N Documentation

## 🎯 POINT DE DÉPART

**TU CHERCHES QUOI?**

### 🚀 **Je veux juste lancer le workflow rapidement**
→ Lire: **[README_N8N_QUICK_START.md](./README_N8N_QUICK_START.md)**  
⏱️ Durée: 5 minutes  
✅ Contient: 3 terminaux, import workflow, test basique

---

### 🔧 **Je veux configurer chaque nœud N8N**
→ Lire: **[N8N_COPY_PASTE_EXACT.md](./N8N_COPY_PASTE_EXACT.md)**  
⏱️ Durée: 20 minutes  
✅ Contient: Code à copier-coller pour chaque nœud numéroté 1-12

---

### 📖 **Je veux comprendre toute l'architecture en détail**
→ Lire: **[N8N_CONFIGURATION_COMPLETE.md](./N8N_CONFIGURATION_COMPLETE.md)**  
⏱️ Durée: 30 minutes  
✅ Contient: Explications complètes, schéma flux, checklist, ressources API

---

### 🆘 **Quelque chose ne marche pas**
→ Lire: **[N8N_TROUBLESHOOTING.md](./N8N_TROUBLESHOOTING.md)**  
⏱️ Durée: 15 minutes (selon erreur)  
✅ Contient: 12 erreurs courantes + solutions

---

### 💻 **Je veux voir le code de l'API SkillFlow**
→ Lancer: **[skillflow_api.py](./skillflow_api.py)**  
✅ Contient: FastAPI wrapper pour tous les endpoints SkillFlow

---

### 📋 **Je veux importer le workflow N8N directement**
→ Utiliser: **[SkillFlow_Workflow_Final.json](./SkillFlow_Workflow_Final.json)**  
✅ Contient: Workflow N8N complet avec 12 nœuds configurés

---

## 📂 FICHIERS CRÉÉS

| Fichier | Type | Utilisé pour | Lecture |
|---------|------|--------------|---------|
| **skillflow_api.py** | Python | API wrapper de skillflow | À lancer |
| **SkillFlow_Workflow_Final.json** | JSON | Workflow N8N | À importer |
| **N8N_COPY_PASTE_EXACT.md** | Markdown | Configuration nœud par nœud | 🚀 COMMENCER ICI |
| **N8N_CONFIGURATION_COMPLETE.md** | Markdown | Compréhension complète | Ensuite |
| **README_N8N_QUICK_START.md** | Markdown | Quick start 5min | Alternative rapide |
| **N8N_TROUBLESHOOTING.md** | Markdown | Dépannage | En cas d'erreur |
| **N8N_INDEX.md** | Markdown | Ce fichier | Navigation |

---

## 🎬 WORKFLOW DE DÉMARRAGE

### **Option A: Je suis pressé ⚡**
```
1. Lire: README_N8N_QUICK_START.md (5 min)
2. Lancer 3 terminaux
3. Importer: SkillFlow_Workflow_Final.json dans N8N
4. Tester webhook via curl
5. ✅ LANCÉ
```

### **Option B: Je veux tout comprendre 📚**
```
1. Lire: N8N_CONFIGURATION_COMPLETE.md (30 min)
2. Comprendre architecture (12 nœuds + flux)
3. Lancer 3 terminaux
4. Modifier: N8N_COPY_PASTE_EXACT.md pour chaque nœud (20 min)
5. Tester workflow complet
6. ✅ MAÎTRISÉ
```

### **Option C: Je débogue ❌→✅**
```
1. Voir erreur dans N8N
2. Chercher dans: N8N_TROUBLESHOOTING.md
3. Appliquer solution
4. Re-tester
5. ✅ FIXÉ
```

---

## 🔑 CONCEPTS CLÉS

### **Les 3 Services:**

| Service | Port | Rôle |
|---------|------|------|
| **Ollama** | 11434 | Modèles IA (tinyllama, mistral) |
| **SkillFlow API** | 8001 | Endpoints REST (gen, detect, save) |
| **N8N** | 5678 | Orchestration workflow |

### **Les 12 Nœuds N8N:**

```
① Webhook (écoute requêtes)
  ↓
② Code - Parse (format données)
  ↓
③ HTTP - SkillFlow (appel formation)
  ↓
④ Code - Analyse 1 (validation)
  ↓
⑤ Code - Analyse 2 (préparation)
  ├→ ⑥ Ollama - Orchestrator (tinyllama)
  │   ↓
  │   ⑦ Ollama - Mistral (mistral, génère JSON)
  │   ↓
  │   ⑧ Code - Format (parse réponse)
  │   ↓
  │   ⑨ HTTP - Save (sauvegarde dataset)
  │   ↓
  │   ⑩ Code - Assemble (réponse finale)
  │
  └→ ⑪ Ollama - Vocal (tinyllama, texte vocal)
      ↓
      ⑫ HTTP - Response (retour site)
```

### **Les 4 Endpoints SkillFlow API:**

| Endpoint | Méthode | Utilité |
|----------|---------|---------|
| `/detect-domain` | POST | Détecte domaine depuis texte |
| `/domains` | GET | Liste tous les domaines |
| `/generate-formation` | POST | Génère formation IA |
| `/generate-from-domain` | POST | Génère réponse domaine |
| `/save-dataset` | POST | Sauvegarde dataset |
| `/stats` | GET | Stats serveur |

---

## ✅ CHECKLIST AVANT LANCEMENT

### **Avant Démarrage:**
- [ ] Python 3.8+ installé
- [ ] `ollama` installé
- [ ] `n8n` installé (`npm install -g n8n`)
- [ ] FastAPI + uvicorn installés

### **Au Démarrage:**
- [ ] Terminal 1: `ollama serve` ✅
- [ ] Terminal 2: `uvicorn skillflow_api:app --port 8001` ✅
- [ ] Terminal 3: `n8n start` ✅
- [ ] Modèles Ollama téléchargés: `tinyllama`, `mistral` ✅

### **Configuration N8N:**
- [ ] Workflow importé ✅
- [ ] Chaque nœud Ollama: URL = `http://localhost:11434` ✅
- [ ] Chaque HTTP request: URL correcte ✅
- [ ] Chaque Code node: JavaScript valide ✅

### **Test:**
- [ ] `curl http://localhost:8001/health` → 200 ✅
- [ ] `curl http://localhost:5678` → N8N UI ✅
- [ ] Test webhook N8N ✅
- [ ] Formation générée avec succès ✅

---

## 🎯 RÉSULTATS ATTENDUS

### **Après import et config:**
```
Webhook reçoit: {"sujet": "Python", "niveau": "Débutant"}
                ↓
Orchestrator analyse structure
                ↓
Mistral génère contenu JSON (3000 tokens)
                ↓
Dataset sauvegardé: data/generated_datasets/...
                ↓
Vocal script généré (500 words)
                ↓
Site reçoit JSON complet avec données
```

### **Erreur qui ne devrait PAS arriver:**
- ❌ "Connection refused" → Utiliser TROUBLESHOOTING
- ❌ "Model not found" → Utiliser TROUBLESHOOTING
- ❌ "Timeout" → Utiliser TROUBLESHOOTING

---

## 📱 STRUCTURE FICHIERS

```
skillflow_formation_ia/
├── skillflow.py (original - pas modifié)
├── app.py (original - pas utilisé dans N8N)
├── skillflow_api.py ← **NOUVEAU - FastAPI wrapper**
│
├── SkillFlow_Workflow_Final.json ← **WORKFLOW N8N**
│
├── DOCUMENTATION/
│   ├── N8N_COPY_PASTE_EXACT.md ← **POUR CONFIGURER**
│   ├── N8N_CONFIGURATION_COMPLETE.md ← **COMPLET**
│   ├── README_N8N_QUICK_START.md ← **RAPIDE**
│   ├── N8N_TROUBLESHOOTING.md ← **DÉPANNAGE**
│   └── N8N_INDEX.md ← **CE FICHIER**
│
└── data/
    └── generated_datasets/ ← **DATASETS SAUVEGARDÉS**
```

---

## 🆘 J'AI BESOIN D'AIDE

### **Erreur lors du lancement?**
→ **[N8N_TROUBLESHOOTING.md](./N8N_TROUBLESHOOTING.md#❌-problème-1-connection-refused-8001)**

### **Ne comprends pas un nœud?**
→ **[N8N_CONFIGURATION_COMPLETE.md](./N8N_CONFIGURATION_COMPLETE.md)** + **[N8N_COPY_PASTE_EXACT.md](./N8N_COPY_PASTE_EXACT.md)**

### **Veux juste tester vite?**
→ **[README_N8N_QUICK_START.md](./README_N8N_QUICK_START.md)**

### **Veux comprendre l'architecture?**
→ **[N8N_CONFIGURATION_COMPLETE.md](./N8N_CONFIGURATION_COMPLETE.md)** section "LE FLOW APRÈS IMPORT"

---

## 📞 QUESTIONS FRÉQUENTES

### **Q: Pourquoi skillflow_api.py et pas app.py?**
✅ **A:** skillflow_api.py remplace app.py pour N8N. C'est une API FastAPI qui expose les fonctions SkillFlow.

### **Q: Dois-je modifier skillflow.py?**
✅ **A:** Non! skillflow.py reste inchangé. On crée une couche API par-dessus.

### **Q: Pourquoi 3 Ollama différents?**
✅ **A:** 
- **Orchestrator (tinyllama):** Léger, rapide, valide structure
- **Mistral:** Puissant, génère contenu long et complexe
- **Vocal (tinyllama):** Léger, résumé court facile à prononcer

### **Q: Combien de temps pour générer une formation?**
✅ **A:** ~5-10 secondes par formation (dépend du modèle et des tokens)

### **Q: Les datasets générés où?**
✅ **A:** `data/generated_datasets/dataset_*.json`

### **Q: Je peux changer les modèles?**
✅ **A:** Oui! Dans chaque nœud Ollama, modifier `Model Name` et les prompts

### **Q: Comment intégrer au site web?**
✅ **A:** Site POST → URL webhook N8N → Réponse JSON avec données + fichier

---

## 🚀 PROCHAINES ÉTAPES

1. **✅ Choisir votre workflow** (Option A, B ou C)
2. **✅ Lancer les 3 terminaux**
3. **✅ Configurer les nœuds N8N**
4. **✅ Tester le webhook**
5. **✅ Intégrer au site web**
6. **✅ Monitorer les datasets générés**

---

## 📊 STATISTIQUES

- **Nœuds N8N:** 12
- **Services:** 3 (Ollama, API, N8N)
- **Endpoints API:** 5+ fonctionnels
- **Modèles Ollama:** 2 (tinyllama, mistral)
- **Fichiers créés:** 6 (1 API + 1 JSON + 4 docs)
- **Temps setup:** ~15 minutes
- **Performance:** ~5-10 sec par formation

---

## ✨ RÉSUMÉ FINAL

| Fichier | Action |
|---------|--------|
| `skillflow_api.py` | Lancer en Terminal 2 |
| `SkillFlow_Workflow_Final.json` | Importer dans N8N |
| `N8N_COPY_PASTE_EXACT.md` | Suivre pour config |
| `N8N_TROUBLESHOOTING.md` | En cas de problème |

**Vous êtes prêt! 🎉**

---

**Questions? Ouvrir le fichier pertinent ci-dessus → Ctrl+F pour chercher votre question.**
