# 📋 TASKS POWER AUTOMATE - ÉTAT COMPLET

**Date**: 19 Avril 2026  
**Projet**: SkillFlow Formation Management  
**Module**: Automation & Workflows (RELEASE 2-3)  

---

## 🎯 RÉSUMÉ: ÉTAT ACTUEL

### ✅ COMPLET
- [x] Architecture Power Automate documentée
- [x] 4 workflows identifiés et mappés
- [x] Trigger schemas définis
- [x] Code d'appel TypeScript prêt
- [x] PowerAutomateConfig.ts framework created

### ⏳ MANQUANT (À FAIRE)
- [ ] W1: Créer le flow dans Power Automate portal
- [ ] W1: Récupérer URL et ID
- [ ] W2: Créer le flow dans Power Automate portal
- [ ] W2: Récupérer URL et ID
- [ ] W3: Créer le flow dans Power Automate portal
- [ ] W3: Récupérer URL et ID
- [ ] W4: Créer le flow dans Power Automate portal
- [ ] W4: Récupérer URL et ID
- [ ] Mettre à jour PowerAutomateConfig.ts avec vrais IDs/URLs
- [ ] Tester chaque workflow

### ⚠️ INCOMPLET
- [ ] Certificat PDF generation (W3) - complexité moyenne
- [ ] Documentation des payloads - not finalized

---

## 🔴 TASK 1: W1 - Session Created → Notify Formateur

### État: ❌ TODO (Configuration manquante)

### Description
Workflow qui se déclenche quand une nouvelle session de formation est créée. Envoie un email au formateur pour le notifier.

### Trigger Event
```
Quand: SessionService.createSession() exécuté
Action: HTTP POST vers flow W1
```

### Payload Expected
```json
{
  "sessionId": "1",
  "sessionTitle": "Excel Avance",
  "startDate": "2026-04-25T09:00:00Z",
  "formateurEmail": "formateur@company.com",
  "formateurName": "Jean Dupont",
  "attendeeCount": 15,
  "location": "Salle A-101"
}
```

### Workflow Configuration Steps

#### Étape 1: Créer le Flow
```
1. Allez sur: https://make.powerautomate.com
2. Cloud Flows → Instant cloud flow
3. Trigger: "When an HTTP request is received"
4. Nom: "W1_Session_Created_Notify_Formateur"
```

#### Étape 2: Définir le Trigger Schema
```json
{
  "type": "object",
  "properties": {
    "sessionId": { "type": "string" },
    "sessionTitle": { "type": "string" },
    "startDate": { "type": "string", "format": "date-time" },
    "formateurEmail": { "type": "string", "format": "email" },
    "formateurName": { "type": "string" },
    "attendeeCount": { "type": "number" },
    "location": { "type": "string" }
  },
  "required": ["sessionId", "sessionTitle", "formateurEmail"]
}
```

#### Étape 3: Ajouter Action Email
```
Action: "Send an email (Office 365 Outlook)"

To: formateurEmail
Subject: 📢 Nouvelle Session Créée: @{sessionTitle}

Body:
---
Bonjour @{formateurName},

Une nouvelle session de formation a été créée dans SkillFlow:

📚 Formation: @{sessionTitle}
📅 Date: @{startDate}
📍 Lieu: @{location}
👥 Participants attendus: @{attendeeCount}
🔗 ID Session: @{sessionId}

Veuillez vérifier le portail Formateur pour:
- Préparer le matériel pédagogique
- Consulter la liste des participants
- Confirmer votre disponibilité

Cordialement,
Système SkillFlow
---
```

#### Étape 4: Sauvegarder et Récupérer l'URL
1. Cliquez "Save"
2. Ouvrez le trigger "When an HTTP request is received"
3. **Copier l'URL générée** (ressemble à):
   ```
   https://prod-XXX.logic.azure.com/workflows/[FLOW_ID]/triggers/manual/paths/invoke?api-version=2016-04-01&sp=%2Ftriggers%2Fmanual...
   ```

#### Étape 5: Récupérer le Flow ID
1. Allez sur: https://make.powerautomate.com/flows/cloud
2. Trouvez "W1_Session_Created_Notify_Formateur"
3. Cliquez dessus → L'URL montre: `.../flows/shared_[FLOW_ID]/...`
4. **Copier l'ID** (format GUID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)

### Effort Estimé
- Création flow: 15 min
- Configuration: 10 min
- Tests: 5 min
- **Total: 30 minutes**

### Acceptance Criteria
- [ ] Flow créé dans Power Automate portal
- [ ] URL trigger copiée
- [ ] Flow ID identifié
- [ ] Email de test reçu par formateur
- [ ] Flow ID/URL mis à jour dans PowerAutomateConfig.ts

### Status
```
Création: ⏳ TODO
Configuration: ⏳ TODO
Tests: ⏳ TODO
Intégration Code: ⏳ TODO
─────────────────────────
BLOCKERS: PowerAutomateConfig.ts needs real IDs
```

---

## 🟠 TASK 2: W2 - Attendance Marked → Email Absents

### État: ❌ TODO (Configuration manquante)

### Description
Quand un formateur marque les présences et il y a des absents, envoie un email rappel aux absents.

### Trigger Event
```
Quand: FormatorService.markAttendance(status=Absent)
Action: HTTP POST vers flow W2
```

### Payload Expected
```json
{
  "sessionId": "1",
  "sessionTitle": "Excel Avance",
  "sessionDate": "2026-04-25",
  "absentEmployees": [
    {
      "name": "Ahmed Ben Ali",
      "email": "ahmed@company.com"
    },
    {
      "name": "Fatma Trabelsi",
      "email": "fatma@company.com"
    }
  ],
  "formateurName": "Jean Dupont"
}
```

### Workflow Configuration Steps

#### Étape 1: Créer le Flow
```
Nom: "W2_Attendance_Marked_Email_Absents"
Trigger: "When an HTTP request is received"
```

#### Étape 2: Trigger Schema
```json
{
  "type": "object",
  "properties": {
    "sessionId": { "type": "string" },
    "sessionTitle": { "type": "string" },
    "sessionDate": { "type": "string" },
    "formateurName": { "type": "string" },
    "absentEmployees": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "name": { "type": "string" },
          "email": { "type": "string" }
        }
      }
    }
  }
}
```

#### Étape 3: Ajouter Loop & Email
```
Action 1: "Apply to each" pour chaque absent employee
  
  Dans la boucle:
  Action: "Send an email"
  
  To: @{email}
  Subject: ⚠️ Absence notée - @{sessionTitle}
  
  Body:
  ---
  Bonjour @{name},
  
  Nous avons noté votre absence à la session:
  
  📚 Formation: @{sessionTitle}
  📅 Date: @{sessionDate}
  👨‍🏫 Formateur: @{formateurName}
  
  Options:
  1. 📝 Justifier votre absence (voir portail)
  2. 🔄 Rattraper la session (consulter calendrier)
  3. 📞 Contacter le support
  
  Cordialement,
  Système SkillFlow
  ---
```

#### Étape 4: Récupérer URL et ID
1. Sauvegarder le flow
2. Copier l'URL du trigger
3. Récupérer le Flow ID

### Effort Estimé
- Création: 15 min
- Configuration: 15 min
- Tests: 5 min
- **Total: 35 minutes**

### Acceptance Criteria
- [ ] Flow créé
- [ ] Loop "Apply to each" fonctionne
- [ ] Emails envoyés aux absents
- [ ] ID/URL mis à jour dans config

### Status
```
Création: ⏳ TODO
Configuration: ⏳ TODO
Tests: ⏳ TODO
─────────────────────────
COMPLEXITY: Moyen (boucle)
```

---

## 🟡 TASK 3: W3 - Evaluation Complete → Generate Certificate

### État: ❌ TODO (Configuration + PDF generation)

### Description
Quand une évaluation est complétée avec score >= 70, génère un certificat PDF et le sauvegarde.

### Trigger Event
```
Quand: FormatorService.saveEvaluation(score >= 70)
Action: HTTP POST vers flow W3
```

### Payload Expected
```json
{
  "employeeId": "1",
  "employeeName": "Ahmed Ben Ali",
  "trainingTitle": "Excel Avance",
  "score": 85,
  "completionDate": "2026-04-25",
  "formateurName": "Jean Dupont",
  "hoursCompleted": 14,
  "certificateTemplate": "standard"
}
```

### Workflow Configuration Steps

#### Étape 1: Créer le Flow
```
Nom: "W3_Evaluation_Complete_Generate_Certificate"
Trigger: "When an HTTP request is received"
```

#### Étape 2: Trigger Schema
```json
{
  "type": "object",
  "properties": {
    "employeeId": { "type": "string" },
    "employeeName": { "type": "string" },
    "trainingTitle": { "type": "string" },
    "score": { "type": "number" },
    "completionDate": { "type": "string" },
    "formateurName": { "type": "string" },
    "hoursCompleted": { "type": "number" }
  }
}
```

#### Étape 3: Condition - Score Check
```
Condition: IF @{triggerBody().score} >= 70

THEN: (À IMPLÉMENTER - Voir ci-après)
ELSE: 
  - Envoyer email "Retry needed" à l'employee
  - Log non-success
```

#### Étape 4: PDF Generation (THEN branch)
```
⚠️ COMPLEXITÉ: Plusieurs options

Option A: Utiliser Word Online (Recommandé - Plus simple)
  1. Créer un template Word avec:
     - Nom employee
     - Titre formation
     - Score
     - Date
  2. Fill template avec trigger data
  3. Export as PDF
  4. Save to SharePoint

Option B: Utiliser DocuSign (Plus professionnel)
  1. Intégrer DocuSign connector
  2. Utiliser template avec champs
  3. Generate document
  4. Save to SharePoint

Option C: Utiliser PDF generation service externe
  1. Appeler service tiers (ex: iText)
  2. Recevoir PDF en response
  3. Save to SharePoint
```

#### Étape 5: Save Certificate
```
Action: "Create file" (SharePoint)

Library: "Certificats"
Folder: "@{employeeId}"
File Name: "Certificate_@{trainingTitle}_@{completionDate}.pdf"
File Content: [PDF from previous step]
```

#### Étape 6: Récupérer URL et ID
1. Sauvegarder
2. Copier URL trigger
3. Récupérer Flow ID

### Effort Estimé
- Création: 20 min
- Configuration: 20 min
- PDF setup: **30 min** ⚠️
- Tests: 10 min
- **Total: 80 minutes** (complexe)

### Acceptance Criteria
- [ ] Flow créé
- [ ] Condition score >= 70 fonctionne
- [ ] Certificate PDF généré
- [ ] PDF sauvegardé dans SharePoint
- [ ] Flow ID/URL mis à jour

### Status
```
Création: ⏳ TODO
Condition: ⏳ TODO
PDF Generation: 🔴 BLOCKER (nécessite setup)
Tests: ⏳ TODO
─────────────────────────
COMPLEXITY: Élevée (PDF generation)
BLOCKERS: Word/DocuSign connector setup
PRIORITY: HIGH (core functionality)
```

---

## 🟢 TASK 4: W4 - Certificate Ready → Send Email

### État: ❌ TODO (Configuration manquante)

### Description
Envoie le certificat par email à l'employee quand il est généré et sauvegardé.

### Trigger Event
```
Quand: CertificatService.createCertificate() completed
Action: HTTP POST vers flow W4
```

### Payload Expected
```json
{
  "employeeEmail": "ahmed@company.com",
  "employeeName": "Ahmed Ben Ali",
  "trainingTitle": "Excel Avance",
  "certificateFileId": "file-123-abc",
  "certificatePath": "Certificats/1/Certificate_ExcelAvance_2026-04-25.pdf",
  "certificateLink": "https://sharepoint.com/sites/SkillFlow/Certificats/1/Certificate_ExcelAvance_2026-04-25.pdf",
  "score": 85,
  "completionDate": "2026-04-25"
}
```

### Workflow Configuration Steps

#### Étape 1: Créer le Flow
```
Nom: "W4_Certificate_Ready_Send_Email"
Trigger: "When an HTTP request is received"
```

#### Étape 2: Trigger Schema
```json
{
  "type": "object",
  "properties": {
    "employeeEmail": { "type": "string", "format": "email" },
    "employeeName": { "type": "string" },
    "trainingTitle": { "type": "string" },
    "certificateLink": { "type": "string" },
    "score": { "type": "number" },
    "completionDate": { "type": "string" }
  }
}
```

#### Étape 3: Ajouter Email with Attachment
```
Action: "Send an email (Office 365 Outlook)"

To: @{employeeEmail}
Subject: 🎉 Certificat de Formation Obtenu - @{trainingTitle}

Body:
---
Félicitations @{employeeName}! 🎊

Vous avez complété avec succès la formation:

📚 Formation: @{trainingTitle}
✅ Score Final: @{score}/100
📅 Date de Complétion: @{completionDate}

📄 Votre Certificat:
@{certificateLink}

Prochaines Étapes:
- Télécharger et imprimer votre certificat
- Ajouter à votre profil LinkedIn
- Voir les formations recommandées

Bravo pour votre progression continue! 🚀

Merci d'avoir participé à la formation SkillFlow.

Cordialement,
Équipe SkillFlow
---

Attachments: [Certificate PDF from certificateLink]
```

#### Étape 4: Récupérer URL et ID
1. Sauvegarder
2. Copier URL trigger
3. Récupérer Flow ID

### Effort Estimé
- Création: 15 min
- Configuration: 10 min
- Tests: 5 min
- **Total: 30 minutes**

### Acceptance Criteria
- [ ] Flow créé
- [ ] Email envoyé avec certificat
- [ ] Attachment reçu
- [ ] Flow ID/URL mis à jour

### Status
```
Création: ⏳ TODO
Configuration: ⏳ TODO
Tests: ⏳ TODO
─────────────────────────
COMPLEXITY: Simple
DEPENDS_ON: W3 (certificate generated first)
```

---

## 📝 TASK 5: Mettre à jour PowerAutomateConfig.ts

### État: ⏳ PARTIAL (Framework exists, IDs missing)

### Current Status
```typescript
✅ File exists: src/shared/config/PowerAutomateConfig.ts
✅ Structure complete
⏳ IDs: "YOUR_W1_ID_HERE", "YOUR_W2_ID_HERE", etc.
⏳ URLs: "https://prod-XXX.logic.azure.com/..."
```

### What Needs to Be Done

#### Récupérer pour chaque workflow (W1-W4):
```
1. Flow ID (GUID)
2. URL Trigger complète
3. Tester l'URL avec curl
4. Mettre à jour PowerAutomateConfig.ts
```

#### Template à Remplir
```typescript
// AVANT (Current - Placeholders)
workflows: {
  W1_SESSION_NOTIFICATION: {
    id: 'YOUR_W1_ID_HERE',
    url: 'https://prod-XXX.logic.azure.com/flows/shared_W1/triggers/manual/paths/invoke',
    status: 'TODO'
  }
}

// APRÈS (Target - Real values)
workflows: {
  W1_SESSION_NOTIFICATION: {
    id: 'a1b2c3d4-e5f6-7890-abcd-ef1234567890',
    url: 'https://prod-13.logic.azure.com/workflows/a1b2c3d4-e5f6-7890-abcd-ef1234567890/triggers/manual/paths/invoke?api-version=2016-04-01&sp=%2Ftriggers%2Fmanual...',
    status: 'CONFIGURED'
  }
}
```

### Effort Estimé
- Pour chaque workflow: 5 min (copier/coller IDs)
- **Total: 20 minutes**

### Acceptance Criteria
- [ ] W1 ID/URL réels
- [ ] W2 ID/URL réels
- [ ] W3 ID/URL réels
- [ ] W4 ID/URL réels
- [ ] validateConfiguration() returns no errors
- [ ] Test avec curl chaque URL

### Status
```
W1: ⏳ WAITING (for Flow creation)
W2: ⏳ WAITING (for Flow creation)
W3: ⏳ WAITING (for Flow creation)
W4: ⏳ WAITING (for Flow creation)
─────────────────────────
DEPENDENCY: Tasks 1-4 must be DONE first
```

---

## 🧪 TASK 6: Testing & Validation

### État: ❌ TODO

### Test Suite

#### Test W1 - Session Notification
```
Scenario: Admin crée une session
├─ SessionService.createSession() appelé
├─ HTTP POST envoyé à W1_URL
├─ Power Automate trigger déclenché
├─ Email reçu par formateur ✅
└─ Status: "Success"
```

#### Test W2 - Attendance Email
```
Scenario: Formateur marque absences
├─ FormatorService.markAttendance(Absent) appelé
├─ HTTP POST envoyé à W2_URL
├─ For each absent → Email envoyé ✅
└─ Status: "All emails sent"
```

#### Test W3 - Certificate Generation
```
Scenario: Évaluation avec score >= 70
├─ FormatorService.saveEvaluation(score=85)
├─ HTTP POST envoyé à W3_URL
├─ Condition score >= 70 = true
├─ PDF généré et sauvegardé ✅
├─ Fichier dans SharePoint/Certificats ✅
└─ Status: "Certificate created"
```

#### Test W4 - Certificate Email
```
Scenario: Certificat prêt pour envoi
├─ CertificatService.sendCertificate()
├─ HTTP POST envoyé à W4_URL
├─ Email avec PDF reçu ✅
└─ Status: "Sent to employee"
```

### Effort Estimé
- W1 test: 10 min
- W2 test: 10 min
- W3 test: 15 min (+ PDF check)
- W4 test: 10 min
- **Total: 45 minutes**

### Status
```
Test Plan: ⏳ PENDING
Execution: ⏳ WAITING (for Task 1-5)
```

---

## 📊 RÉSUMÉ DES TASKS

| # | Task | État | Effort | Dépend De | Priorité |
|---|------|------|--------|-----------|----------|
| 1 | W1 Creation | ❌ TODO | 30 min | - | 🔴 HIGH |
| 2 | W2 Creation | ❌ TODO | 35 min | - | 🔴 HIGH |
| 3 | W3 Creation | ❌ TODO | 80 min | - | 🔴 CRITICAL |
| 4 | W4 Creation | ❌ TODO | 30 min | W3 | 🔴 HIGH |
| 5 | Config Update | ⏳ PARTIAL | 20 min | 1-4 | 🟠 MEDIUM |
| 6 | Testing | ❌ TODO | 45 min | 1-5 | 🟠 MEDIUM |
| **TOTAL** | **All PA Tasks** | **5% DONE** | **240 min (4h)** | - | **RELEASE 2** |

---

## 🎯 TIMELINE RECOMMANDÉE

```
JOUR 1 (2 heures):
├─ Task 1: W1 Creation (30 min)
├─ Task 2: W2 Creation (35 min)
└─ Task 4: W4 Creation (30 min) [Can do W1-W2-W4 in parallel]

JOUR 2 (1.5 heures):
├─ Task 3: W3 Creation + PDF setup (80 min)
└─ Task 5: Update PowerAutomateConfig.ts (20 min)

JOUR 3 (1 heure):
└─ Task 6: Full Testing (45 min)

TOTAL: 4 heures (≈ 1/2 journée development)
```

---

## 🔗 RÉFÉRENCES

- PowerAutomateConfig.ts: [src/shared/config/PowerAutomateConfig.ts](../src/shared/config/PowerAutomateConfig.ts)
- Guide Implémentation: [GUIDE_IMPLEMENTATION_PRIORITES.md](./GUIDE_IMPLEMENTATION_PRIORITES.md)
- Power Automate Portal: https://make.powerautomate.com

---

## ✅ CHECKLIST DE LANCEMENT

- [ ] Tous les workflows créés (W1-W4)
- [ ] IDs et URLs collectés
- [ ] PowerAutomateConfig.ts mis à jour
- [ ] validateConfiguration() = no errors
- [ ] Tous les workflows testés
- [ ] Emails reçus correctement
- [ ] PDFs générés et sauvegardés
- [ ] Ready for RELEASE 2 integration

---

**Status Global**: 🔴 **NOT STARTED** (Waiting for manual creation in Power Automate portal)

Prêt à commencer? → Allez à TASK 1! 🚀
