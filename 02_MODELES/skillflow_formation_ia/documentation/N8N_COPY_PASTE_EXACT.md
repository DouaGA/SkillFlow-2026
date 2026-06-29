# 🎯 COPY-PASTE Configuration N8N - Nœud par Nœud

> **Suivre dans cet ordre exact après import du workflow**

---

## NŒUD 1️⃣: WEBHOOK - "Bouton Site Web"

**Action:** Double-cliquer → aucun changement nécessaire (déjà configuré)

**Vérifier uniquement:**
```
Authentication: None
HTTP Method: POST
Path: /n8n/skillflow
```

**URL publique (testable):**
```
POST http://localhost:5678/webhook/n8n/skillflow
```

**Body test:**
```json
{
  "sujet": "Python",
  "niveau": "Débutant",
  "langue": "fr"
}
```

---

## NŒUD 2️⃣: CODE - "Parse Input"

**Action:** Double-cliquer → tab "Code" → effacer et coller:

```javascript
const sujet = $input.first().json.sujet || 'Python';
const niveau = $input.first().json.niveau || 'Débutant';
const langue = $input.first().json.langue || 'fr';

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

✅ **Save**

---

## NŒUD 3️⃣: HTTP REQUEST - "Call SkillFlow API"

**Action:** Double-cliquer → configurer:

**URL:**
```
http://localhost:8001/api/v1/generate-formation
```

**Method:** `POST`

**Headers:**
```
Content-Type: application/json
```

**Tab "Body" → JSON:**
```json
{
  "sujet": "={{ $node.Code_Parse.json.sujet }}",
  "niveau": "={{ $node.Code_Parse.json.niveau }}",
  "temperature": 0.7,
  "langue": "={{ $node.Code_Parse.json.langue }}"
}
```

✅ **Save**

---

## NŒUD 4️⃣: CODE - "Analyse 1"

**Action:** Double-cliquer → tab "Code" → effacer et coller:

```javascript
const response = $input.first().json;

if (response.status !== 'success') {
  throw new Error('Erreur SkillFlow: ' + (response.message || 'Unknown'));
}

return {
  json: {
    formationId: response.formation_id,
    domaine: response.domaine,
    contenu: response.contenu,
    chapitres: response.chapitres,
    status: 'ready_for_orchestration'
  }
};
```

✅ **Save**

---

## NŒUD 5️⃣: CODE - "Analyse 2"

**Action:** Double-cliquer → tab "Code" → effacer et coller:

```javascript
const data = $input.first().json;

return {
  json: {
    domaine: data.domaine,
    contenu: data.contenu,
    chapitres: data.chapitres,
    prompt: `Organise cette formation en structure cohérente:\n${data.contenu}`,
    tools: ['generation', 'formatting', 'validation'],
    maxTokens: 2000
  }
};
```

✅ **Save**

---

## NŒUD 6️⃣: 🦙 OLLAMA - "Orchestrator"

**Action:** Double-cliquer → configurer:

**Model Name:**
```
tinyllama
```

**Base URL:**
```
http://localhost:11434
```

**Temperature:** `0.5`

**Max Tokens:** `2000`

**System Prompt (coller exact):**
```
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

**Messages → Content:**
```
{{ $node.Code_Analyse2.json.prompt }}
```

✅ **Save**

---

## NŒUD 7️⃣: 🦙 OLLAMA - "Mistral Generator"

**Action:** Double-cliquer → configurer:

**Model Name:**
```
mistral
```

**Base URL:**
```
http://localhost:11434
```

**Temperature:** `0.8`

**Max Tokens:** `3000`

**System Prompt (coller exact):**
```
Tu es un expert en création de formations structurées.
Génère le contenu formaté en JSON avec:
- chapitres détaillés
- quiz associés
- ressources
- exercices pratiques

Format JSON strict requis.
```

**Messages → Content:**
```
Génère la formation complète basée sur:

Domaine: {{ $node.Code_Analyse2.json.domaine }}
Chapitres: {{ JSON.stringify($node.Code_Analyse2.json.chapitres) }}
Contenu: {{ $node.Code_Analyse2.json.contenu }}

Retourne JSON structuré avec tous les détails.
```

✅ **Save**

---

## NŒUD 8️⃣: CODE - "Format Mistral"

**Action:** Double-cliquer → tab "Code" → effacer et coller:

```javascript
const mistralResponse = $input.first().json;

let contenu = typeof mistralResponse.choices?.[0]?.message?.content === 'string'
  ? mistralResponse.choices[0].message.content
  : JSON.stringify(mistralResponse);

try {
  const json = JSON.parse(contenu);
  return { json: json };
} catch {
  return { 
    json: { 
      formation_json: contenu,
      format: 'text'
    } 
  };
}
```

✅ **Save**

---

## NŒUD 9️⃣: HTTP REQUEST - "Save Dataset"

**Action:** Double-cliquer → configurer:

**URL:**
```
http://localhost:8001/api/v1/save-dataset
```

**Method:** `POST`

**Body (JSON):**
```json
{
  "domaine": "={{ $node.Code_Analyse2.json.domaine }}",
  "formation_data": "={{ $node.Code_Format.json }}",
  "timestamp": "={{ Date.now() }}",
  "source": "n8n_workflow",
  "workflow_id": "skillflow_final"
}
```

✅ **Save**

---

## NŒUD 🔟: CODE - "Assemble"

**Action:** Double-cliquer → tab "Code" → effacer et coller:

```javascript
const formationData = $node.Code_Format.json;
const savedData = $input.first().json;

return {
  json: {
    status: 'success',
    message: 'Formation générée et sauvegardée',
    formation: formationData,
    fichier_sauvegarde: savedData.fichier,
    workflow_complete: true,
    duree_execution: new Date().toISOString(),
    etapes: [
      '✅ Détection sujet/niveau',
      '✅ Appel SkillFlow API',
      '✅ Analyse Orchestrateur',
      '✅ Génération Mistral',
      '✅ Sauvegarde dataset'
    ]
  }
};
```

✅ **Save**

---

## NŒUD 1️⃣1️⃣: 🦙 OLLAMA - "Vocal Script"

**Action:** Double-cliquer → configurer:

**Model Name:**
```
tinyllama
```

**Base URL:**
```
http://localhost:11434
```

**Temperature:** `0.6`

**Max Tokens:** `1000`

**System Prompt (coller exact):**
```
Tu es un expert en synthèse vocale et pédagogie.
Génère un résumé court et engageant (max 500 mots)
pour présentation VOCALE (pyttsx3/gTTS).

Format:
- Intro: 1-2 phrases accrocheuses
- Points clés: 3-4 bullets
- CTA: appel à action court
- Tons: enthousiaste, pédagogue, clair
```

**Messages → Content:**
```
Résume pour présentation vocale:

{{ $node.Code_Format.json.formation_json }}

Retourne du texte clair, structuré, facile à prononcer en français.
```

✅ **Save**

---

## NŒUD 1️⃣2️⃣: HTTP REQUEST - "Response to Site"

**Action:** Double-cliquer → configurer:

**URL:**
```
http://localhost:3000/api/callback
```

> (À adapter si votre site est ailleurs)

**Method:** `POST`

**Body (JSON):**
```json
{
  "requestId": "={{ $node.Code_Parse.json.requestId }}",
  "status": "success",
  "formation": "={{ $node.Code_Assemble.json.formation }}",
  "resume_vocal": "={{ $node.Ollama_Vocal.json }}",
  "dataset_url": "={{ $node.HTTP_Save.json.fichier }}",
  "timestamp": "={{ Date.now() }}"
}
```

✅ **Save**

---

## ✅ CHECKLIST FINALE

- [ ] Nœud 1️⃣: Webhook → vérification basic OK
- [ ] Nœud 2️⃣: Code Parse → JavaScript copié ✅
- [ ] Nœud 3️⃣: HTTP SKillFlow → URL + Body correct
- [ ] Nœud 4️⃣: Code Analyse1 → JavaScript copié ✅
- [ ] Nœud 5️⃣: Code Analyse2 → JavaScript copié ✅
- [ ] Nœud 6️⃣: Ollama Orchestrator → tinyllama + URL 11434 ✅
- [ ] Nœud 7️⃣: Ollama Mistral → mistral + URL 11434 ✅
- [ ] Nœud 8️⃣: Code Format → JavaScript copié ✅
- [ ] Nœud 9️⃣: HTTP Save → URL + Body correct
- [ ] Nœud 🔟: Code Assemble → JavaScript copié ✅
- [ ] Nœud 1️⃣1️⃣: Ollama Vocal → tinyllama + URL 11434 ✅
- [ ] Nœud 1️⃣2️⃣: HTTP Response → URL + Body correct

---

## 🧪 TEST WORKFLOW

**Dans terminal:**
```bash
curl -X POST http://localhost:5678/webhook/n8n/skillflow \
  -H "Content-Type: application/json" \
  -d '{
    "sujet": "Machine Learning",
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
  "fichier_sauvegarde": "data/generated_datasets/...",
  "etapes": ["✅ Détection...", "✅ Appel...", ...]
}
```

---

✨ **FINI! Workflow 100% configuré!**
