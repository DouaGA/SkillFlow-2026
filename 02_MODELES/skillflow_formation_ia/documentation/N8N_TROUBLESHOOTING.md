# 🆘 Guide Dépannage N8N + SkillFlow Workflow

---

## ❌ PROBLÈME 1: "Connection refused 8001"

### Symptôme:
```
Error in Node "HTTP - Call SkillFlow API": Error: getaddrinfo ECONNREFUSED 127.0.0.1:8001
```

### ✅ Solution:

**Terminal 2 - Vérifier que l'API tourne:**
```bash
netstat -ano | findstr :8001
```

Si rien n'apparaît, relancer:
```bash
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia
.\venv\Scripts\Activate.ps1
uvicorn skillflow_api:app --host 0.0.0.0 --port 8001 --reload
```

**Vérifier accès direct:**
```bash
curl http://localhost:8001/health
```

✅ Doit retourner:
```json
{"status": "healthy", "service": "skillflow_api"}
```

---

## ❌ PROBLÈME 2: "Model tinyllama not found" / "Model mistral not found"

### Symptôme:
```
Error in Node "🦙 Ollama - Orchestrator": Error: pull tinyllama: model not found
```

### ✅ Solution:

**Dans Terminal 1 (où ollama serve tourne)**, ouvrir un autre prompt PowerShell:

```bash
# Télécharger les modèles
ollama pull tinyllama
ollama pull mistral

# Vérifier qu'ils sont téléchargés
ollama list
```

✅ Doit afficher:
```
NAME                    ID              SIZE    MODIFIED
mistral:latest          ...             4.1 GB  2 hours ago
tinyllama:latest        ...             637 MB  5 hours ago
```

**Puis relancer workflow.**

---

## ❌ PROBLÈME 3: "Connection refused 11434" (Ollama)

### Symptôme:
```
Error in Node "🦙 Ollama - Orchestrator": Error: connect ECONNREFUSED 127.0.0.1:11434
```

### ✅ Solution:

**Terminal 1 - Vérifier que ollama serve tourne:**
```bash
ollama serve
```

Si erreur, relancer depuis zéro:
```bash
# Tuer processus existant (PowerShell as Admin)
taskkill /F /IM ollama.exe
taskkill /F /IM cmd.exe

# Relancer
ollama serve
```

**Vérifier accès:**
```bash
curl http://localhost:11434
```

---

## ❌ PROBLÈME 4: "N8N connection refused"

### Symptôme:
```
Cannot reach http://localhost:5678
```

### ✅ Solution:

**Terminal 3:**
```bash
n8n start
```

Si erreur port déjà utilisé:
```bash
# Tuer processus N8N
taskkill /F /IM node.exe

# Relancer
n8n start
```

✅ Vérifier: http://localhost:5678

---

## ❌ PROBLÈME 5: "JSON Parse Error" dans Code Node

### Symptôme:
```
Unexpected token { in JSON at position 0
```

### ✅ Solution:

**C'est une erreur JavaScript**, pas JSON. Vérifier:

1. **Syntaxe exacte** - copier depuis `N8N_COPY_PASTE_EXACT.md`
2. **Pas de caractères spéciaux** avant/après le code
3. **Vérifier accolades + crochets**:
   ```javascript
   return { json: { ... } };  // ✅ Correct
   return json: { ... };      // ❌ Incorrect
   ```

**Debugging:**
- Cliquer sur "Test" dans le nœud Code
- Voir erreur exacte en bas
- Corriger ligne par ligne

---

## ❌ PROBLÈME 6: "Body parameters undefined"

### Symptôme:
```
HTTP Node returns empty body
```

### ✅ Solution:

Dans nœud HTTP, vérifier:

1. **Tab "Body"** → pas vide
2. **Format:** JSON (pas form-data)
3. **Syntax expressions:**
   ```
   ={{ $node.Code_Parse.json.sujet }}
   ```
   Pas:
   ```
   $node.Code_Parse.json.sujet  ❌ (sans =)
   ```

---

## ❌ PROBLÈME 7: "Timeout" sur nœud Ollama

### Symptôme:
```
Operation timed out after 30000ms
```

### ✅ Solution:

**Le modèle répond trop lentement.** Options:

1. **Augmenter timeout** dans nœud Ollama:
   - Double-cliquer
   - Tab "Options" (bas)
   - Timeout: `300000` (5 min au lieu de 30s)

2. **Vérifier performance Ollama:**
   ```bash
   # Terminal 1 - vérifier pas d'erreurs
   ollama serve
   ```

3. **Réduire Max Tokens** pour génération plus rapide:
   - Orchestrator: `2000` → `1500`
   - Mistral: `3000` → `2000`
   - Vocal: `1000` → `500`

4. **Tuer autres processus** (Chrome, autres apps)

---

## ❌ PROBLÈME 8: "Workflow never completes"

### Symptôme:
```
Workflow stuck, ne passe jamais au nœud suivant
```

### ✅ Solution:

**Checker les connexions entre nœuds:**

1. **NE JAMAIS créer une boucle:**
   ```
   Correct: 1 → 2 → 3 → 4
   Incorrect: 1 → 2 → 3 → 2 (boucle!)
   ```

2. **Vérifier Tab "Connections":**
   - Right panel → Connections
   - Chaque nœud doit avoir OUTPUT vers un seul autre nœud
   - Pas de liens réversibles

3. **N8N peut avoir plusieurs branches** (OK):
   ```
   2 → 6 (Ollama 1)
   2 → 11 (Ollama 2)
   6 → 7 (séquentiel)
   11 → 12 (merge final)
   ```

---

## ❌ PROBLÈME 9: "Undefined variable" dans expressions

### Symptôme:
```
Error: $node.Code_Parse is undefined
```

### ✅ Solution:

**C'est un problème d'ordre d'exécution.** Vérifier:

1. **Le nœud avant existe** et s'appelle bien `Code_Parse`
2. **L'ordre des connexions** est correct (voir connections)
3. **Nom exact du nœud** - casesensitive!
   ```
   ={{ $node.Code_Parse.json }}     ✅
   ={{ $node.code_parse.json }}     ❌ (pas "parse")
   ```

**Comment vérifier le vrai nom:**
- Cliquer sur le nœud source
- Titre en haut = vrai nom à utiliser
- Copier-coller le nom exact

---

## ❌ PROBLÈME 10: "SkillFlow API returns error"

### Symptôme:
```json
{
  "status": "error",
  "message": "ModuleNotFoundError: No module named skillflow"
}
```

### ✅ Solution:

**L'API ne peut pas importer skillflow.py.** Fixer:

```bash
# Terminal 2 - réinstaller les imports
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia

# Vérifier que skillflow.py existe
ls skillflow.py  # Doit afficher le fichier

# Vérifier que DOMAINES_ETENDUS est accessible
python -c "from skillflow import DOMAINES_ETENDUS; print(len(DOMAINES_ETENDUS))"

# Si erreur, vérifier imports manquants
pip install -r requirements.txt
```

---

## ❌ PROBLÈME 11: "Dataset not saved"

### Symptôme:
```json
{
  "status": "success",
  "but: fichier": null
}
```

### ✅ Solution:

**Dossier output n'existe pas.** Créer:

```powershell
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia
mkdir -Path "data\generated_datasets" -Force
```

Vérifier permissions (Admin si needed).

---

## ⚠️ PROBLÈME 12: N8N "No matching output for connection"

### Symptôme:
```
Error: Cannot connect nœud A to nœud B - no matching output
```

### ✅ Solution:

**Tous les nœuds N8N ont un output par défaut**, sauf Code qui faut spécifier `return`.

Vérifier nœud Code retourne JSON:
```javascript
return { json: {...} };
```

SI c'est un nœud Ollama, il retourne automatiquement.

---

## 🧪 DEBUG CHECKLIST

**Avant de crier au bug:**

- [ ] Les 3 terminaux tournent? (ollama, API, N8N)
- [ ] Modèles téléchargés? (`ollama list`)
- [ ] API accessible? (`curl http://localhost:8001/health`)
- [ ] N8N accessible? (`http://localhost:5678`)
- [ ] Workflow importé et nœuds visibles?
- [ ] Chaque nœud Code a syntaxe JavaScript correcte?
- [ ] Pas de boucles dans les connexions?
- [ ] Noms nœuds exacts dans expressions?
- [ ] JSON Body valides dans HTTP requests?
- [ ] Ollama URLs = `http://localhost:11434`?

---

## 🔍 DEBUGGING AVANCÉ

### Voir le contenu d'une variable:

Dans un nœud Code, ajouter **log:**
```javascript
console.log("Debug:", $node.Code_Parse.json);
return { json: { debug: $node.Code_Parse.json } };
```

### Voir output nœud Ollama:

- Cliquer sur nœud Ollama → Output (tab bas)
- Voir réponse exacte du modèle

### Voir body HTTP rejeté:

- Double-cliquer HTTP node
- Tab "Body" → voir les valeurs injectées
- Si `{{ }}` reste en rouge, c'est expression invalide

---

## 📞 LAST RESORT

Si rien ne marche:

1. **Recommencer from scratch:**
   ```bash
   # Terminal 3 - purge N8N
   n8n start --tunnel
   ```

2. **Vérifier fichiers existent:**
   ```bash
   ls skillflow_api.py
   ls SkillFlow_Workflow_Final.json
   ls requirements.txt
   ```

3. **Voir logs détaillés:**
   ```bash
   # Terminal 2 - mettre verbose
   uvicorn skillflow_api:app --log-level debug --reload
   ```

4. **Re-import workflow:**
   - N8N → Delete workflow
   - Re-import `SkillFlow_Workflow_Final.json`
   - Reconfigurer URLs Ollama uniquement

---

✨ **Aucun problème ne dure longtemps avec cette checklist!**
