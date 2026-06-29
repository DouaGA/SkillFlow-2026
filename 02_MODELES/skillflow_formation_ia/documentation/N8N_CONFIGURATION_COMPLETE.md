# 📋 Configuration Détaillée Workflow N8N + SkillFlow

## 🚀 DÉMARRAGE (3 Terminaux)

```bash
# Terminal 1 - Ollama
ollama serve

# Terminal 2 - SkillFlow API (remplace app.py)
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn
uvicorn skillflow_api:app --host 0.0.0.0 --port 8001 --reload

# Terminal 3 - N8N
n8n start
```

---

## 🎛️ CONFIGURATION CHAQUE NŒUD

### **① WEBHOOK - "Bouton Site Web"**
**Type:** Webhook  
**Action:** Écoute les requêtes POST du site  

**Configuration:**
```
Authentication: None
HTTP Method: POST
Path: /n8n/skillflow
```

**Données reçues (Body JSON):**
```json
{
  "sujet": "Python",
  "niveau": "Débutant",
  "langue": "fr"
}
```

---

### **② CODE - "Détecte sujet/niveau"**
**Type:** Node Code / Execute Code  
**Utilité:** Parse et formate les données du webhook  

**Langage:** JavaScript / Python

**Code:**
```javascript
// Parse les données du webhook
const sujet = $input.first().json.sujet || "Python";
const niveau = $input.first().json.niveau || "Débutant";
const langue = $input.first().json.langue || "fr";

return {
  json: {
    sujet: sujet,
    niveau: niveau,
    langue: langue,
    timestamp: new Date().toISOString(),
    requestId: Math.random().toString(36).substring(7)
  }
};
```

---

### **③ HTTP REQUEST - "Appeler SkillFlow API"**
**Type:** HTTP Request  
**URL:** `http://localhost:8001/api/v1/generate-formation`  
**Méthode:** POST

**Configuration:**
```
URL: http://localhost:8001/api/v1/generate-formation
Method: POST
Headers:
  Content-Type: application/json

Body (JSON):
{
  "sujet": "{{ $node.Code.json.sujet }}",
  "niveau": "{{ $node.Code.json.niveau }}",
  "temperature": 0.7,
  "langue": "{{ $node.Code.json.langue }}"
}
```

**Réponse attendue:**
```json
{
  "status": "success",
  "formation_id": "form_...",
  "domaine": "python",
  "sujet": "Python",
  "contenu": "...",
  "chapitres": [...]
}
```

---

### **④ CODE - "Analyse réponse SkillFlow 1"**
**Type:** Execute Code / JavaScript

**Code:**
```javascript
const response = $input.first().json;

if (response.status !== "success") {
  throw new Error("Erreur SkillFlow: " + response.message);
}

return {
  json: {
    formationId: response.formation_id,
    domaine: response.domaine,
    contenu: response.contenu,
    chapitres: response.chapitres,
    status: "ready_for_orchestration"
  }
};
```

---

### **⑤ CODE - "Analyse réponse 2"**
**Type:** Execute Code / JavaScript

**Code:**
```javascript
const data = $input.first().json;

// Préparer les paramètres pour Agent Orchestrateur
return {
  json: {
    domaine: data.domaine,
    contenu: data.contenu,
    chapitres: data.chapitres,
    prompt: `Organise cette formation en structure cohérente:\n${data.contenu}`,
    tools: ["generation", "formatting", "validation"],
    maxTokens: 2000
  }
};
```

---

### **⑥ 🦙 OLLAMA - "Agent 1: Orchestrateur (TinyLlama)"**
**Type:** Ollama Chat Model  
**Modèle:** `tinyllama`

**Configuration:**
```
Model Name: tinyllama
Base URL: http://localhost:11434
Temperature: 0.5
Max Tokens: 2000

System Prompt:
Tu es un orchestrateur IA pour générer des formations.
Ton rôle: analyser le contenu, organiser la structure,
valider la cohérence, préparer pour Agent 2.

Format réponse JSON:
{
  "structure_validee": true/false,
  "chapitres_reorganises": [...],
  "notes": "..."
}
```

**Input:**
```
{{ $node.Code_2.json.prompt }}
```

---

### **⑦ 🦙 OLLAMA - "Agent 2: Générateur (Mistral)"**
**Type:** Ollama Chat Model  
**Modèle:** `mistral`

**Configuration:**
```
Model Name: mistral
Base URL: http://localhost:11434
Temperature: 0.8
Max Tokens: 3000

System Prompt:
Tu es un expert en création de formations structurées.
Génère le contenu formaté en JSON avec:
- chapitres détaillés
- quiz associés
- ressources
- exercices pratiques

Format JSON strict requis.
```

**Input:**
```
Génère la formation complète basée sur:

Domaine: {{ $node.Code_2.json.domaine }}
Chapitres: {{ JSON.stringify($node.Code_2.json.chapitres) }}
Contenu: {{ $node.Code_2.json.contenu }}

Retourne JSON structuré avec tous les détails.
```

---

### **⑧ CODE - "Formate réponse Mistral"**
**Type:** Execute Code / JavaScript

**Code:**
```javascript
const mistralResponse = $input.first().json;

// Parser la réponse Mistral
let contenu = typeof mistralResponse.choices?.[0]?.message?.content === 'string'
  ? mistralResponse.choices[0].message.content
  : JSON.stringify(mistralResponse);

try {
  // Essayer parser JSON
  const json = JSON.parse(contenu);
  return { json: json };
} catch {
  // Sinon retourner comme texte
  return { 
    json: { 
      formation_json: contenu,
      format: "text"
    } 
  };
}
```

---

### **⑨ HTTP REQUEST - "Sauvegarde SkillFlow"**
**Type:** HTTP Request  
**URL:** `http://localhost:8001/api/v1/save-dataset`  
**Méthode:** POST

**Configuration:**
```
URL: http://localhost:8001/api/v1/save-dataset
Method: POST
Headers:
  Content-Type: application/json

Body (JSON):
{
  "domaine": "{{ $node.Code_2.json.domaine }}",
  "formation_data": {{ $node.Code_3.json }},
  "timestamp": "{{ Date.now() }}",
  "source": "n8n_workflow",
  "workflow_id": "skillflow_final"
}
```

**Réponse:**
```json
{
  "status": "success",
  "fichier": "...",
  "taille": 5000
}
```

---

### **⑩ CODE - "Assemble réponse finale"**
**Type:** Execute Code / JavaScript

**Code:**
```javascript
const formationData = $node.Code_3.json;
const savedData = $input.first().json;

return {
  json: {
    status: "success",
    message: "Formation générée et sauvegardée",
    formation: formationData,
    fichier_sauvegarde: savedData.fichier,
    workflow_complete: true,
    duree_execution: new Date().toISOString(),
    etapes: [
      "✅ Détection sujet/niveau",
      "✅ Appel SkillFlow API",
      "✅ Analyse Orchestrateur",
      "✅ Génération Mistral",
      "✅ Sauvegarde dataset"
    ]
  }
};
```

---

### **⑪ 🦙 OLLAMA - "Agent 3: Script Vocal (TinyLlama)"**
**Type:** Ollama Chat Model  
**Modèle:** `tinyllama`

**Configuration:**
```
Model Name: tinyllama
Base URL: http://localhost:11434
Temperature: 0.6
Max Tokens: 1000

System Prompt:
Tu es un expert en synthèse vocale et pédagogie.
Génère un résumé court et engageant (max 500 mots)
pour présentation VOCALE (pyttsx3/gTTS).

Format:
- Intro: 1-2 phrases accrocheuses
- Points clés: 3-4 bullets
- CTA: appel à action court
- Tons: enthousiaste, pédagogue, clair
```

**Input:**
```
Résume pour présentation vocale:

{{ $node.Code_3.json.formation_json }}

Retourne du texte clair, structuré, facile à prononcer en français.
```

---

### **⑫ HTTP REQUEST - "Réponse vers Site"**
**Type:** HTTP Request  
**URL:** `http://localhost:3000/api/callback`  
**Méthode:** POST

**Configuration:**
```
URL: http://localhost:3000/api/callback
(à adapter à l'URL de votre site)

METHOD: POST
Headers:
  Content-Type: application/json

Body (JSON):
{
  "requestId": "{{ $node.Code.json.requestId }}",
  "status": "success",
  "formation": {{ $node.Code_4.json.formation }},
  "resume_vocal": "{{ $node.Ollama_3.json.choices[0].message.content }}",
  "dataset_url": "{{ $node.HTTP_2.json.fichier }}",
  "timestamp": "{{ Date.now() }}"
}
```

---

## 🔗 CONNEXIONS ENTRE NŒUDS

```
① WEBHOOK
   ↓
② CODE (Parse)
   ↓
③ HTTP (SkillFlow API)
   ↓
④ CODE (Analyse 1)
   ↓
⑤ CODE (Analyse 2)
   ↓
├─→ ⑥ OLLAMA (Orchestrateur)
│   ↓
│   ⑦ OLLAMA (Mistral Generator)
│   ↓
│   ⑧ CODE (Format)
│   ↓
│   ⑨ HTTP (Sauvegarde)
│   ↓
│   ⑩ CODE (Assemble)
│
└─→ ⑪ OLLAMA (Script Vocal)
    ↓
    ⑫ HTTP (Réponse Site)
```

---

## 📋 CHECKLIST AVANT LANCEMENT

- [ ] Terminal 1: `ollama serve` running
- [ ] Terminal 2: `uvicorn skillflow_api:app` running sur port 8001
- [ ] Terminal 3: `n8n start` running
- [ ] N8N accessible: http://localhost:5678
- [ ] SkillFlow API accessible: http://localhost:8001/health
- [ ] Workflow importé: SkillFlow_Workflow_Final.json
- [ ] Chaque nœud OLLAMA configuré avec URL: http://localhost:11434
- [ ] Chaque HTTP request a les bonnes URLs
- [ ] Code JavaScript validé dans chaque nœud Code
- [ ] Webhook path configuré: /n8n/skillflow

---

## 🧪 TEST WORKFLOW

**Dans N8N:**
1. Cliquer sur le Webhook "Bouton Site Web"
2. Copier l'URL publique
3. Faire POST via terminal ou Postman:

```bash
curl -X POST http://localhost:5678/webhook-test/n8n/skillflow \
  -H "Content-Type: application/json" \
  -d '{
    "sujet": "Python",
    "niveau": "Intermédiaire",
    "langue": "fr"
  }'
```

**Réponse attendue:**
```json
{
  "status": "success",
  "message": "Formation générée et sauvegardée",
  "formation": {...},
  "etapes": ["✅ Détection...", "✅ Appel...", ...]
}
```

---

## 🆘 DÉPANNAGE

### ❌ Erreur: "connection refused 8001"
**Solution:** Vérifier que `uvicorn` tourne sur le terminal 2
```bash
uvicorn skillflow_api:app --host 0.0.0.0 --port 8001 --reload
```

### ❌ Erreur: "Ollama connection refused"
**Solution:** Vérifier que `ollama serve` tourne sur terminal 1
```bash
ollama serve
```

### ❌ Erreur: "Model tinyllama not found"
**Solution:** Télécharger les modèles
```bash
ollama pull tinyllama
ollama pull mistral
```

### ❌ Erreur: "JSON parse error"
**Solution:** Vérifier le format JSON strict dans les nœuds Code

### ❌ Timeout Node OLLAMA
**Solution:** Augmenter le timeout dans les propriétés du nœud (300 secondes)

---

## 📚 RESSOURCES API

Tester l'API SkillFlow:
```bash
# Health check
curl http://localhost:8001/health

# Get domains
curl http://localhost:8001/api/v1/domains

# Detect domain
curl -X POST http://localhost:8001/api/v1/detect-domain \
  -H "Content-Type: application/json" \
  -d '{"texte": "Je veux apprendre Python"}'

# Generate formation
curl -X POST http://localhost:8001/api/v1/generate-formation \
  -H "Content-Type: application/json" \
  -d '{"sujet": "Python", "niveau": "Débutant"}'

# Docs (Swagger UI)
http://localhost:8001/docs
```

---

## 🎯 RÉSULTAT FINAL

Workflow complet: **Sujet → SkillFlow → Orchestration → Génération Mistral → Sauvegarde → Réponse Vocale → Site**

✅ **Skillflow.py complètement intégré dans N8N**
✅ **Pas de app.py - SkillFlow API remplace**
✅ **Agents Ollama orchestrent la génération**
✅ **Dataset auto-sauvegardé**
✅ **Réponse vocale générée**
