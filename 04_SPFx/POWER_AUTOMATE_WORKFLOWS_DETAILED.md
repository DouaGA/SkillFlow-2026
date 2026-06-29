# ⚡ POWER AUTOMATE WORKFLOWS - GUIDE COMPLET

**Pour OPTION 1 + OPTION 3 Implementation**

---

## 🎯 WORKFLOWS REQUIS (6 TOTAL)

| # | Nom | Trigger | Type | Priorité |
|---|-----|---------|------|----------|
| W1b | SessionProposal | Admin crée session | Cloud Flow | Medium |
| W2 | SessionAccepted | Formateur accepte | Cloud Flow | **HIGH** |
| W2b | SessionRejected | Formateur refuse | Cloud Flow | **HIGH** |
| W3 | SessionCompleted | Session terminée | Cloud Flow | HIGH |
| W4 | BadgeUnlocked | Badge débloqué | Cloud Flow | Medium |
| W5 | BudgetReward | Récompense calculée | Cloud Flow | Medium |

---

## 📋 W1b: SESSION PROPOSAL

**Objectif**: Notifier formateur quand admin propose une session

### 1. TRIGGER

```json
{
  "Type": "Automated",
  "Trigger": "When an item is created",
  "List": "Sessions",
  "Condition": "Status = 'Proposée'",
  
  "Output": {
    "ItemId": "ID de la session",
    "FormationTitre": "Titre de la formation",
    "FormateurId": "ID du formateur assigné",
    "FormateurEmail": "Email du formateur",
    "DateDebut": "Date de début",
    "DateFin": "Date de fin",
    "AdminNotes": "Notes de l'admin",
    "PlacesMax": "Nombre de places",
    "Salle": "Salle",
    "HeureDebut": "Heure début",
    "HeureFin": "Heure fin"
  }
}
```

### 2. ACTIONS

#### Action 1: Récupérer détails du formateur

```json
{
  "Type": "SharePoint - Get item",
  "List": "Formateurs",
  "ID": "@triggerBody()?['FormateurId']",
  
  "Output": {
    "FormateurNom": "Nom du formateur",
    "FormateurEmail": "Email",
    "FormateurDepartement": "Département",
    "IsActive": "Actif?"
  }
}
```

#### Action 2: Vérifier disponibilité (Condition)

```json
{
  "Type": "Condition",
  "Expression": "@equals(outputs('Get_Formateur')?['body/IsActive'], true)",
  
  "True_Branch": [
    "Continuer workflow"
  ],
  "False_Branch": [
    "Envoyer alerte admin",
    "Terminer workflow"
  ]
}
```

#### Action 3: Envoyer email au formateur

```json
{
  "Type": "Send an email (V2)",
  "To": "@{outputs('Get_Formateur')?['body/FormateurEmail']}",
  "Subject": "📋 Nouvelle proposition de formation: @{triggerBody()?['FormationTitre']}",
  
  "Body": {
    "Type": "HTML",
    "Content": """
    <html>
      <body style="font-family: Arial, sans-serif; color: #333;">
        <h2 style="color: #2D3869;">📋 Nouvelle Proposition de Formation</h2>
        
        <p>Bonjour <b>@{outputs('Get_Formateur')?['body/FormateurNom']}</b>,</p>
        
        <p>Vous avez reçu une nouvelle proposition de formation:</p>
        
        <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
          <tr style="background-color: #f5f5f5;">
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Formation</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{triggerBody()?['FormationTitre']}</td>
          </tr>
          <tr>
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Date début</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{triggerBody()?['DateDebut']}</td>
          </tr>
          <tr style="background-color: #f5f5f5;">
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Date fin</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{triggerBody()?['DateFin']}</td>
          </tr>
          <tr>
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Heures</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{triggerBody()?['HeureDebut']} - @{triggerBody()?['HeureFin']}</td>
          </tr>
          <tr style="background-color: #f5f5f5;">
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Salle</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{triggerBody()?['Salle']}</td>
          </tr>
          <tr>
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Places max</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{triggerBody()?['PlacesMax']}</td>
          </tr>
          <tr style="background-color: #f5f5f5;">
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Notes Admin</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{triggerBody()?['AdminNotes']}</td>
          </tr>
        </table>
        
        <p style="background-color: #e8f5e9; padding: 15px; border-left: 4px solid #4caf50; margin: 20px 0;">
          <b>💡 Actions requises:</b><br/>
          Veuillez accepter ou refuser cette proposition dans le portail formateur dans les 7 jours.<br/>
          <a href="https://skillflow.sharepoint.com/sites/formation/portail-formateur" style="color: #2D3869; text-decoration: none; font-weight: bold;">→ Accédez au portail</a>
        </p>
        
        <hr style="border: 1px solid #ddd; margin: 20px 0;">
        <p style="font-size: 12px; color: #707EAE;">
          Ce message a été généré automatiquement par SkillFlow.
        </p>
      </body>
    </html>
    """
  }
}
```

#### Action 4: Envoyer notification Teams (Optionnel)

```json
{
  "Type": "Post a message in a chat or channel",
  "Team": "SkillFlow Formation Team",
  "Channel": "Propositions Sessions",
  
  "Message": {
    "contentType": "application/vnd.microsoft.card.adaptive",
    "content": {
      "type": "message",
      "body": [
        {
          "type": "Container",
          "items": [
            {
              "type": "TextBlock",
              "text": "📋 Nouvelle Proposition de Formation",
              "weight": "bolder",
              "size": "large",
              "color": "attention"
            },
            {
              "type": "FactSet",
              "facts": [
                {
                  "name": "Formation:",
                  "value": "@{triggerBody()?['FormationTitre']}"
                },
                {
                  "name": "Formateur:",
                  "value": "@{outputs('Get_Formateur')?['body/FormateurNom']}"
                },
                {
                  "name": "Dates:",
                  "value": "@{triggerBody()?['DateDebut']} → @{triggerBody()?['DateFin']}"
                },
                {
                  "name": "Status:",
                  "value": "⏳ En attente de réponse"
                }
              ]
            }
          ]
        }
      ],
      "actions": [
        {
          "type": "Action.OpenUrl",
          "title": "Voir dans le portail",
          "url": "https://skillflow.sharepoint.com/sites/formation/portail-formateur"
        }
      ]
    }
  }
}
```

#### Action 5: Log webhook (Pour suivi)

```json
{
  "Type": "HTTP",
  "Method": "POST",
  "URI": "https://[YOUR_TENANT].flow.microsoft.com/webhooks/api/logs",
  
  "Body": {
    "WorkflowName": "W1b-SessionProposal",
    "EventType": "SessionProposalCreated",
    "SessionId": "@{triggerBody()?['ID']}",
    "FormateorId": "@{triggerBody()?['FormateurId']}",
    "Timestamp": "@{utcNow()}",
    "Status": "Completed"
  }
}
```

### 3. RÉSUMÉ W1b

- **Trigger**: Création d'item dans Sessions list
- **Filter**: Status = 'Proposée'
- **Outputs**: Email notification + Teams notification
- **Temps d'exécution**: < 30 secondes
- **Coût**: 1 action Power Automate

---

## ✅ W2: SESSION ACCEPTED

**Objectif**: Confirmer acceptation d'une session par le formateur

### 1. TRIGGER

```json
{
  "Type": "Manual (Cloud flow button)",
  "Name": "SessionService.acceptSession() HTTP call",
  
  "Trigger_Type": "HTTP POST",
  "Endpoint": "/triggers/acceptSession",
  
  "Input_Parameters": {
    "sessionId": "number - ID de la session",
    "formateurId": "number - ID du formateur",
    "formateurEmail": "string - Email du formateur"
  }
}
```

**ALTERNATIVE**: Automated trigger when item updated:

```json
{
  "Type": "Automated",
  "Trigger": "When an item is modified",
  "List": "Sessions",
  "Condition": [
    "RequestStatus = 'accepted'",
    "AND Status = 'Programmée'"
  ]
}
```

### 2. INPUTS (HTTP PAYLOAD)

```json
{
  "SessionId": 12345,
  "FormateurId": 789,
  "FormateurEmail": "jean.dupont@company.com",
  "FormateurName": "Jean Dupont",
  "SessionTitle": "Angular Advanced",
  "SessionDate": "2026-04-22"
}
```

### 3. ACTIONS

#### Action 1: Récupérer détails session

```json
{
  "Type": "SharePoint - Get item",
  "List": "Sessions",
  "ID": "@triggerBody()?['SessionId']",
  
  "Output": {
    "FormationTitre": "Titre",
    "DateDebut": "Date début",
    "DateFin": "Date fin",
    "HeureDebut": "Heure début",
    "HeureFin": "Heure fin",
    "Salle": "Salle",
    "PlacesMax": "Places max",
    "AdminEmail": "Email admin",
    "AdminNotes": "Notes"
  }
}
```

#### Action 2: Mettre à jour session (Statut confirmé)

```json
{
  "Type": "SharePoint - Update item",
  "List": "Sessions",
  "ID": "@triggerBody()?['SessionId']",
  
  "Fields_To_Update": {
    "RequestStatus": "accepted",
    "Status": "Programmée",
    "DateResponded": "@{utcNow()}",
    "DateProposed": "@{outputs('Get_Session')?['body/DateProposed']}"
  }
}
```

#### Action 3: Créer notification formateur

```json
{
  "Type": "Send an email (V2)",
  "To": "@{triggerBody()?['FormateurEmail']}",
  "CC": "@{outputs('Get_Session')?['body/AdminEmail']}",
  "Subject": "✅ Votre acceptation confirmée: @{outputs('Get_Session')?['body/FormationTitre']}",
  
  "Body": {
    "Type": "HTML",
    "Content": """
    <html>
      <body style="font-family: Arial, sans-serif; color: #333;">
        <h2 style="color: #2e7d32;">✅ Acceptation Confirmée!</h2>
        
        <p>Bonjour <b>@{triggerBody()?['FormateurName']}</b>,</p>
        
        <p style="color: #2e7d32; font-size: 16px; font-weight: bold;">
          Votre acceptation de la formation <b>@{outputs('Get_Session')?['body/FormationTitre']}</b> a été confirmée.
        </p>
        
        <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
          <tr style="background-color: #e8f5e9;">
            <td style="padding: 10px; border: 1px solid #c8e6c9;"><b>Formation</b></td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;">@{outputs('Get_Session')?['body/FormationTitre']}</td>
          </tr>
          <tr>
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Dates confirmées</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{outputs('Get_Session')?['body/DateDebut']} - @{outputs('Get_Session')?['body/DateFin']}</td>
          </tr>
          <tr style="background-color: #f5f5f5;">
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Heures</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{outputs('Get_Session')?['body/HeureDebut']} - @{outputs('Get_Session')?['body/HeureFin']}</td>
          </tr>
          <tr>
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Salle</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{outputs('Get_Session')?['body/Salle']}</td>
          </tr>
          <tr style="background-color: #f5f5f5;">
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Places attendues</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{outputs('Get_Session')?['body/PlacesMax']}</td>
          </tr>
        </table>
        
        <p style="background-color: #e3f2fd; padding: 15px; border-left: 4px solid #2196f3; margin: 20px 0;">
          <b>📝 Prochaines étapes:</b><br/>
          1. Les employés peuvent maintenant s'inscrire<br/>
          2. Vous recevrez la liste des participants 48h avant<br/>
          3. Préparez vos supports de formation<br/>
          4. Confirmez votre présence 24h avant
        </p>
        
        <hr style="border: 1px solid #ddd; margin: 20px 0;">
        <p style="font-size: 12px; color: #707EAE;">
          Date de confirmation: @{utcNow('dd/MM/yyyy HH:mm')}
        </p>
      </body>
    </html>
    """
  }
}
```

#### Action 4: Notifier admin

```json
{
  "Type": "Send an email (V2)",
  "To": "@{outputs('Get_Session')?['body/AdminEmail']}",
  "Subject": "✅ Formation acceptée par @{triggerBody()?['FormateurName']}: @{outputs('Get_Session')?['body/FormationTitre']}",
  
  "Body": {
    "Type": "HTML",
    "Content": """
    <html>
      <body>
        <h2 style="color: #2e7d32;">✅ Confirmation d'Acceptation</h2>
        
        <p><b>Formateur:</b> @{triggerBody()?['FormateurName']}</p>
        <p><b>Formation:</b> @{outputs('Get_Session')?['body/FormationTitre']}</p>
        <p><b>Statut:</b> CONFIRMÉE</p>
        <p><b>Date/Heure:</b> @{utcNow('dd/MM/yyyy HH:mm')}</p>
        
        <p style="background-color: #e8f5e9; padding: 10px; border-left: 4px solid #4caf50;">
          La session peut maintenant accueillir les inscriptions des employés.
        </p>
        
        <a href="https://skillflow.sharepoint.com/sites/formation/lists/Sessions/@{triggerBody()?['SessionId']}" 
           style="background-color: #2D3869; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
          Voir la session
        </a>
      </body>
    </html>
    """
  }
}
```

#### Action 5: Créer événement calendrier

```json
{
  "Type": "Send an email (V2) - Meeting Request",
  "To": "@{triggerBody()?['FormateurEmail']}",
  "Subject": "📅 Formation: @{outputs('Get_Session')?['body/FormationTitre']}",
  
  "Calendar_Fields": {
    "StartTime": "@{outputs('Get_Session')?['body/DateDebut']}T@{outputs('Get_Session')?['body/HeureDebut']}",
    "EndTime": "@{outputs('Get_Session')?['body/DateFin']}T@{outputs('Get_Session')?['body/HeureFin']}",
    "Location": "@{outputs('Get_Session')?['body/Salle']}",
    "RequiredAttendees": "@{triggerBody()?['FormateurEmail']}",
    "OptionalAttendees": "@{outputs('Get_Session')?['body/AdminEmail']}"
  }
}
```

#### Action 6: Envoyer notification Teams

```json
{
  "Type": "Post a message in a chat or channel",
  "Team": "SkillFlow Formation",
  "Channel": "Confirmations Sessions",
  
  "Message": {
    "contentType": "application/vnd.microsoft.card.adaptive",
    "content": {
      "type": "message",
      "body": [
        {
          "type": "Container",
          "items": [
            {
              "type": "TextBlock",
              "text": "✅ Session Acceptée",
              "weight": "bolder",
              "size": "large",
              "color": "good"
            },
            {
              "type": "FactSet",
              "facts": [
                {
                  "name": "Formation:",
                  "value": "@{outputs('Get_Session')?['body/FormationTitre']}"
                },
                {
                  "name": "Formateur:",
                  "value": "@{triggerBody()?['FormateurName']}"
                },
                {
                  "name": "Dates:",
                  "value": "@{outputs('Get_Session')?['body/DateDebut']} - @{outputs('Get_Session')?['body/DateFin']}"
                },
                {
                  "name": "Statut:",
                  "value": "🟢 Confirmée"
                }
              ]
            }
          ]
        }
      ]
    }
  }
}
```

### 4. RÉSUMÉ W2

- **Trigger**: Formateur clique "Accept" dans SessionRequestCard
- **Input**: SessionId, FormateurId, FormateurEmail
- **Outputs**: 
  - Email confirmation formateur
  - Email notification admin
  - Calendrier invite
  - Teams notification
  - SharePoint update
- **Temps d'exécution**: < 1 minute
- **Coût**: 6 actions Power Automate

---

## ❌ W2b: SESSION REJECTED

**Objectif**: Gérer le refus d'une session avec raison

### 1. TRIGGER

```json
{
  "Type": "HTTP POST",
  "Endpoint": "/triggers/refuseSession",
  
  "Input_Parameters": {
    "sessionId": "number",
    "formateurId": "number",
    "formateurEmail": "string",
    "formateurName": "string",
    "rejectionReason": "string - Raison du refus",
    "sessionTitle": "string"
  }
}
```

### 2. INPUTS

```json
{
  "SessionId": 12345,
  "FormateurId": 789,
  "FormateurEmail": "jean.dupont@company.com",
  "FormateurName": "Jean Dupont",
  "RejectionReason": "Conflit avec autre engagement le 22/04",
  "SessionTitle": "Angular Advanced"
}
```

### 3. ACTIONS

#### Action 1: Récupérer détails session

```json
{
  "Type": "SharePoint - Get item",
  "List": "Sessions",
  "ID": "@triggerBody()?['SessionId']"
}
```

#### Action 2: Mettre à jour session

```json
{
  "Type": "SharePoint - Update item",
  "List": "Sessions",
  "ID": "@triggerBody()?['SessionId']",
  
  "Fields": {
    "RequestStatus": "rejected",
    "Status": "Refusée",
    "FormatorNotes": "@{triggerBody()?['RejectionReason']}",
    "DateResponded": "@{utcNow()}"
  }
}
```

#### Action 3: Email confirmation au formateur

```json
{
  "Type": "Send an email (V2)",
  "To": "@{triggerBody()?['FormateurEmail']}",
  "Subject": "📌 Votre refus de session enregistré: @{triggerBody()?['SessionTitle']}",
  
  "Body": {
    "Type": "HTML",
    "Content": """
    <html>
      <body>
        <h2 style="color: #ff9800;">📌 Refus Enregistré</h2>
        
        <p>Bonjour <b>@{triggerBody()?['FormateurName']}</b>,</p>
        
        <p>Votre refus pour la formation <b>@{triggerBody()?['SessionTitle']}</b> a été enregistré.</p>
        
        <p><b>Raison communiquée:</b></p>
        <p style="background-color: #fff3e0; padding: 10px; border-left: 4px solid #ff9800; margin: 10px 0;">
          @{triggerBody()?['RejectionReason']}
        </p>
        
        <p style="color: #707EAE; font-size: 12px;">
          Date/Heure: @{utcNow('dd/MM/yyyy HH:mm')}
        </p>
        
        <hr style="border: 1px solid #ddd; margin: 20px 0;">
        <p>L'administrateur va rechercher un autre formateur pour cette session.</p>
      </body>
    </html>
    """
  }
}
```

#### Action 4: Créer tâche de réassignation pour l'admin

```json
{
  "Type": "Create item in SharePoint",
  "List": "AdminTasks",
  
  "Fields": {
    "Title": "RÉASSIGN: @{triggerBody()?['SessionTitle']} - Refusée par @{triggerBody()?['FormateurName']}",
    "Priority": "High",
    "Status": "À faire",
    "Description": "Raison du refus: @{triggerBody()?['RejectionReason']}",
    "SessionId": "@{triggerBody()?['SessionId']}",
    "RejectedFormateurId": "@{triggerBody()?['FormateurId']}",
    "DueDate": "@{addDays(utcNow(), 1)}"
  }
}
```

#### Action 5: Email à l'admin avec détails

```json
{
  "Type": "Send an email (V2)",
  "To": "@{outputs('Get_Session')?['body/AdminEmail']}",
  "Subject": "❌ Session REFUSÉE: @{triggerBody()?['SessionTitle']} par @{triggerBody()?['FormateurName']}",
  
  "Body": {
    "Type": "HTML",
    "Content": """
    <html>
      <body>
        <h2 style="color: #d13438;">❌ Refus de Session</h2>
        
        <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
          <tr style="background-color: #ffebee;">
            <td style="padding: 10px; border: 1px solid #ffcdd2;"><b>Formation</b></td>
            <td style="padding: 10px; border: 1px solid #ffcdd2;">@{triggerBody()?['SessionTitle']}</td>
          </tr>
          <tr>
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Formateur</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{triggerBody()?['FormateurName']}</td>
          </tr>
          <tr style="background-color: #ffebee;">
            <td style="padding: 10px; border: 1px solid #ffcdd2;"><b>Dates</b></td>
            <td style="padding: 10px; border: 1px solid #ffcdd2;">@{outputs('Get_Session')?['body/DateDebut']} - @{outputs('Get_Session')?['body/DateFin']}</td>
          </tr>
          <tr>
            <td style="padding: 10px; border: 1px solid #ddd;"><b>Raison du refus</b></td>
            <td style="padding: 10px; border: 1px solid #ddd;">@{triggerBody()?['RejectionReason']}</td>
          </tr>
          <tr style="background-color: #ffebee;">
            <td style="padding: 10px; border: 1px solid #ffcdd2;"><b>Refusée le</b></td>
            <td style="padding: 10px; border: 1px solid #ffcdd2;">@{utcNow('dd/MM/yyyy HH:mm')}</td>
          </tr>
        </table>
        
        <p style="background-color: #fff3e0; padding: 15px; border-left: 4px solid #ff9800; margin: 20px 0;">
          <b>⚠️ ACTION REQUISE:</b><br/>
          Une tâche de réassignation a été créée pour vous.<br/>
          Veuillez trouver un autre formateur pour cette session.
        </p>
        
        <a href="https://skillflow.sharepoint.com/sites/formation/lists/Sessions/@{triggerBody()?['SessionId']}" 
           style="background-color: #d13438; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
          Voir la session
        </a>
      </body>
    </html>
    """
  }
}
```

#### Action 6: Notifier Teams

```json
{
  "Type": "Post a message in a chat or channel",
  "Team": "SkillFlow Formation",
  "Channel": "Refus Sessions",
  
  "Message": {
    "contentType": "application/vnd.microsoft.card.adaptive",
    "content": {
      "type": "message",
      "body": [
        {
          "type": "Container",
          "items": [
            {
              "type": "TextBlock",
              "text": "❌ Session Refusée",
              "weight": "bolder",
              "size": "large",
              "color": "attention"
            },
            {
              "type": "FactSet",
              "facts": [
                {
                  "name": "Formation:",
                  "value": "@{triggerBody()?['SessionTitle']}"
                },
                {
                  "name": "Formateur:",
                  "value": "@{triggerBody()?['FormateurName']}"
                },
                {
                  "name": "Raison:",
                  "value": "@{triggerBody()?['RejectionReason']}"
                },
                {
                  "name": "Status:",
                  "value": "🔴 Action requise"
                }
              ]
            }
          ]
        }
      ],
      "actions": [
        {
          "type": "Action.OpenUrl",
          "title": "Voir et réassigner",
          "url": "https://skillflow.sharepoint.com/sites/formation/lists/Sessions/@{triggerBody()?['SessionId']}"
        }
      ]
    }
  }
}
```

### 4. RÉSUMÉ W2b

- **Trigger**: Formateur clique "Reject" dans SessionRequestCard
- **Inputs**: SessionId, RejectionReason, FormateurInfo
- **Outputs**:
  - Email confirmation formateur
  - Email alerte admin
  - Tâche réassignation créée
  - Teams notification
  - SharePoint update
- **Temps d'exécution**: < 1 minute
- **Coût**: 6 actions

---

## 🏁 W3: SESSION COMPLETED

**Objectif**: Notifier quand session terminée + Déclencher calcul badges/récompenses

### 1. TRIGGER

```json
{
  "Type": "Automated",
  "Trigger": "When an item is modified",
  "List": "Sessions",
  "Condition": "Status = 'Terminée'",
  
  "Output": {
    "SessionId": "ID",
    "FormationTitre": "Titre",
    "FormateurId": "ID du formateur",
    "FormateurEmail": "Email",
    "FormateurName": "Nom",
    "DateDebut": "Date début",
    "DateFin": "Date fin",
    "ParticipantCount": "Nombre participants",
    "AvgScore": "Score moyen",
    "Salle": "Salle",
    "AdminEmail": "Email admin"
  }
}
```

### 2. ACTIONS

#### Action 1: Récupérer participants

```json
{
  "Type": "SharePoint - Get items",
  "List": "SessionParticipants",
  "Filter": "SessionId = @{triggerBody()?['SessionId']}"
}
```

#### Action 2: Calculer statistiques (Compose)

```json
{
  "Type": "Compose",
  "Inputs": {
    "ParticipantCount": "@{length(outputs('Get_Participants')?['value'])}",
    "TotalScore": "@{sum(map(outputs('Get_Participants')?['value'], item => item['Evaluation']))}",
    "AverageScore": "@{div(sum(map(outputs('Get_Participants')?['value'], item => item['Evaluation'])), length(outputs('Get_Participants')?['value']))}",
    "DurationHours": "8"
  }
}
```

#### Action 3: Calculer récompense (HTTP Call à Azure Function)

```json
{
  "Type": "HTTP",
  "Method": "POST",
  "URI": "https://skillflow-functions.azurewebsites.net/api/calculateReward",
  
  "Headers": {
    "Content-Type": "application/json"
  },
  
  "Body": {
    "participantCount": "@{outputs('Compose_Stats')?['ParticipantCount']}",
    "avgScore": "@{outputs('Compose_Stats')?['AverageScore']}",
    "durationHours": "@{outputs('Compose_Stats')?['DurationHours']}",
    "formateurId": "@{triggerBody()?['FormateurId']}"
  }
}
```

**Response attendue:**
```json
{
  "baseReward": 300,
  "qualityBonus": 174,
  "timeBonus": 200,
  "totalReward": 674
}
```

#### Action 4: Créer item dans FormatorRewards

```json
{
  "Type": "Create item in SharePoint",
  "List": "FormatorRewards",
  
  "Fields": {
    "Title": "Reward-@{triggerBody()?['SessionId']}-@{triggerBody()?['FormateurId']}",
    "FormatorId": "@{triggerBody()?['FormateurId']}",
    "SessionId": "@{triggerBody()?['SessionId']}",
    "BudgetAmount": "@{outputs('HTTP_CalculateReward')?['body/totalReward']}",
    "RedemptionType": "pending",
    "IsRedeemed": false
  }
}
```

#### Action 5: Email formateur avec récompense

```json
{
  "Type": "Send an email (V2)",
  "To": "@{triggerBody()?['FormateurEmail']}",
  "Subject": "🎉 Session complétée! Vous avez gagné @{outputs('HTTP_CalculateReward')?['body/totalReward']}€",
  
  "Body": {
    "Type": "HTML",
    "Content": """
    <html>
      <body>
        <h2 style="color: #2e7d32;">🎉 Session Terminée avec Succès!</h2>
        
        <p>Bonjour <b>@{triggerBody()?['FormateurName']}</b>,</p>
        
        <p style="font-size: 16px; color: #2D3869;">
          Merci d'avoir dispensé la formation <b>@{triggerBody()?['FormationTitre']}</b>.
        </p>
        
        <h3 style="color: #ff9800; margin-top: 20px;">💰 Votre Récompense</h3>
        
        <table style="width: 100%; border-collapse: collapse; background-color: #e8f5e9;">
          <tr>
            <td style="padding: 10px; border: 1px solid #c8e6c9;"><b>Participants</b></td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;">@{outputs('Compose_Stats')?['ParticipantCount']}</td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;">10€/participant</td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;"><b>@{outputs('HTTP_CalculateReward')?['body/baseReward']}€</b></td>
          </tr>
          <tr>
            <td style="padding: 10px; border: 1px solid #c8e6c9;"><b>Score moyen</b></td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;">@{outputs('Compose_Stats')?['AverageScore']}%</td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;">(Score/100)*200€</td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;"><b>@{outputs('HTTP_CalculateReward')?['body/qualityBonus']}€</b></td>
          </tr>
          <tr>
            <td style="padding: 10px; border: 1px solid #c8e6c9;"><b>Durée</b></td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;">@{outputs('Compose_Stats')?['DurationHours']}h</td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;">25€/heure</td>
            <td style="padding: 10px; border: 1px solid #c8e6c9;"><b>@{outputs('HTTP_CalculateReward')?['body/timeBonus']}€</b></td>
          </tr>
          <tr style="background-color: #fff9c4;">
            <td colspan="3" style="padding: 10px; border: 1px solid #fff59d; text-align: right;"><b>TOTAL</b></td>
            <td style="padding: 10px; border: 1px solid #fff59d;"><b style="font-size: 18px;">@{outputs('HTTP_CalculateReward')?['body/totalReward']}€</b></td>
          </tr>
        </table>
        
        <p style="background-color: #e3f2fd; padding: 15px; border-left: 4px solid #2196f3; margin: 20px 0;">
          Ce montant a été crédité sur votre portefeuille virtuel.<br/>
          Vous pouvez le utiliser pour des formations, de l'équipement, ou des jours libres.
        </p>
        
        <a href="https://skillflow.sharepoint.com/sites/formation/portail-formateur/badges" 
           style="background-color: #2e7d32; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
          Voir mes badges et mon budget
        </a>
      </body>
    </html>
    """
  }
}
```

#### Action 6: Email admin avec report

```json
{
  "Type": "Send an email (V2)",
  "To": "@{triggerBody()?['AdminEmail']}",
  "Subject": "📊 Session terminée: @{triggerBody()?['FormationTitre']} - Report complet",
  
  "Body": {
    "Type": "HTML",
    "Content": """
    <html>
      <body>
        <h2>📊 Report Session Terminée</h2>
        
        <p><b>Formation:</b> @{triggerBody()?['FormationTitre']}</p>
        <p><b>Formateur:</b> @{triggerBody()?['FormateurName']}</p>
        <p><b>Date:</b> @{triggerBody()?['DateDebut']} - @{triggerBody()?['DateFin']}</p>
        
        <h3>Statistiques</h3>
        <ul>
          <li>Participants: @{outputs('Compose_Stats')?['ParticipantCount']}</li>
          <li>Score moyen: @{outputs('Compose_Stats')?['AverageScore']}%</li>
          <li>Récompense: @{outputs('HTTP_CalculateReward')?['body/totalReward']}€</li>
        </ul>
        
        <p>Les certificats ont été générés automatiquement.</p>
      </body>
    </html>
    """
  }
}
```

#### Action 7: Envoyer notification Teams

```json
{
  "Type": "Post message in Teams",
  "Team": "SkillFlow Formation",
  "Channel": "Sessions Complétées",
  
  "Message": {
    "body": [
      {
        "type": "TextBlock",
        "text": "✅ Session Terminée Avec Succès",
        "weight": "bolder",
        "size": "large"
      },
      {
        "type": "FactSet",
        "facts": [
          {
            "name": "Formation:",
            "value": "@{triggerBody()?['FormationTitre']}"
          },
          {
            "name": "Formateur:",
            "value": "@{triggerBody()?['FormateurName']}"
          },
          {
            "name": "Participants:",
            "value": "@{outputs('Compose_Stats')?['ParticipantCount']}"
          },
          {
            "name": "Score moyen:",
            "value": "@{outputs('Compose_Stats')?['AverageScore']}%"
          },
          {
            "name": "Récompense versée:",
            "value": "@{outputs('HTTP_CalculateReward')?['body/totalReward']}€"
          }
        ]
      }
    ]
  }
}
```

### 3. RÉSUMÉ W3

- **Trigger**: Status updated to "Terminée"
- **Actions**: Calcul récompense + Emails + Teams
- **Outputs**:
  - FormatorRewards item créé
  - Budget formateur mis à jour
  - Certificats générés
  - Emails notifications
- **Temps**: < 2 minutes
- **Coût**: 7 actions

---

## 🏅 W4: BADGE UNLOCKED

**Objectif**: Notifier formateur quand badge est débloqué

### 1. TRIGGER

```json
{
  "Type": "HTTP POST",
  "Endpoint": "/triggers/badgeUnlocked",
  
  "Input": {
    "formateurId": "number",
    "formateurEmail": "string",
    "formateurName": "string",
    "badgeType": "string (BRONZE|SILVER|GOLD|PLATINUM|EXCELLENCE|ENGAGEMENT)",
    "badgeDescription": "string",
    "sessionCount": "number (optional)",
    "avgScore": "number (optional)"
  }
}
```

### 2. ACTIONS

#### Action 1: Créer badge dans SharePoint

```json
{
  "Type": "Create item",
  "List": "FormatorBadges",
  
  "Fields": {
    "Title": "@{triggerBody()?['BadgeType']}",
    "FormatorId": "@{triggerBody()?['FormateurId']}",
    "BadgeType": "@{triggerBody()?['BadgeType']}",
    "DateAwarded": "@{utcNow()}",
    "Description": "@{triggerBody()?['BadgeDescription']}"
  }
}
```

#### Action 2: Email formateur avec badge

```json
{
  "Type": "Send an email (V2)",
  "To": "@{triggerBody()?['FormateurEmail']}",
  "Subject": "🏅 Nouveau badge débloqué: @{triggerBody()?['BadgeType']}!",
  
  "Body": {
    "Type": "HTML",
    "Content": """
    <html>
      <body>
        <h2 style="text-align: center;">🏅 Félicitations!</h2>
        
        <p style="text-align: center; font-size: 18px;">
          Vous avez débloqué le badge: <b>@{triggerBody()?['BadgeType']}</b>
        </p>
        
        <div style="text-align: center; margin: 30px 0;">
          <div style="font-size: 48px;">
            @{if(equals(triggerBody()?['BadgeType'], 'Formateur Bronze'), '🥉', 
              if(equals(triggerBody()?['BadgeType'], 'Formateur Argent'), '🥈',
              if(equals(triggerBody()?['BadgeType'], 'Formateur Or'), '🥇',
              if(equals(triggerBody()?['BadgeType'], 'Formateur Platine'), '💎',
              if(equals(triggerBody()?['BadgeType'], 'Excellence Pédagogique'), '⭐',
              if(equals(triggerBody()?['BadgeType'], 'Engagement Formateur'), '💪', '🏅'))))))}
          </div>
        </div>
        
        <p style="text-align: center; background-color: #e8f5e9; padding: 15px; border-radius: 5px;">
          <b>@{triggerBody()?['BadgeDescription']}</b>
        </p>
        
        <p style="text-align: center; margin-top: 20px;">
          Votre engagement et votre qualité sont reconnus!<br/>
          Continuez comme ça pour débloquer les prochains badges.
        </p>
        
        <a href="https://skillflow.sharepoint.com/sites/formation/portail-formateur/badges" 
           style="display: block; text-align: center; background-color: #2e7d32; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; margin-top: 20px; width: fit-content; margin-left: auto; margin-right: auto;">
          Voir tous mes badges
        </a>
      </body>
    </html>
    """
  }
}
```

#### Action 3: Notifier Teams

```json
{
  "Type": "Post message",
  "Channel": "Badges Débloqués",
  
  "Message": {
    "body": [
      {
        "type": "TextBlock",
        "text": "🏅 Nouveau Badge Débloqué!",
        "weight": "bolder",
        "size": "large"
      },
      {
        "type": "FactSet",
        "facts": [
          {
            "name": "Formateur:",
            "value": "@{triggerBody()?['FormateurName']}"
          },
          {
            "name": "Badge:",
            "value": "@{triggerBody()?['BadgeType']}"
          },
          {
            "name": "Description:",
            "value": "@{triggerBody()?['BadgeDescription']}"
          }
        ]
      }
    ]
  }
}
```

### 3. RÉSUMÉ W4

- **Trigger**: FormatorBadgeService.calculateBadgesForFormator() call
- **Outputs**: Email badge notification + Teams update
- **Coût**: 3 actions

---

## 💰 W5: BUDGET REWARD

**Objectif**: Notifier formateur de récompenses cumulées

### 1. TRIGGER

```json
{
  "Type": "Scheduled",
  "Schedule": "Weekly (every Monday morning)",
  "Time": "08:00 UTC"
}
```

### 2. ACTIONS

#### Action 1: Récupérer toutes récompenses non lues

```json
{
  "Type": "SharePoint - Get items",
  "List": "FormatorRewards",
  "Filter": "IsNotified = false AND IsRedeemed = false",
  "Expand": "FormatorId/Email, FormatorId/Nom"
}
```

#### Action 2: Grouper par formateur (Apply to each)

```json
{
  "Type": "Apply to each",
  "Input": "@{outputs('Get_Rewards')?['value']}",
  
  "Actions": [
    {
      "Type": "Compose",
      "Name": "Compose Total Budget",
      "Inputs": {
        "FormatorId": "@{item()['FormatorId']}",
        "TotalBudget": "@{sum(map(filter(outputs('Get_Rewards')?['value'], x => equals(x['FormatorId'], item()['FormatorId'])), y => y['BudgetAmount']))}"
      }
    }
  ]
}
```

#### Action 3: Envoyer email récapitulatif

```json
{
  "Type": "Send an email (V2)",
  "To": "@{item()['FormatorId']?['Email']}",
  "Subject": "💰 Votre budget virtuel: @{outputs('Compose_Total')?['TotalBudget']}€ disponible",
  
  "Body": {
    "Type": "HTML",
    "Content": """
    <html>
      <body>
        <h2 style="color: #2e7d32;">💰 Budget Virtuel Disponible</h2>
        
        <p>Bonjour,</p>
        
        <p style="font-size: 20px; color: #2e7d32; font-weight: bold;">
          Vous disposez de <b>@{outputs('Compose_Total')?['TotalBudget']}€</b> de budget virtuel.
        </p>
        
        <h3>Utilisations possibles:</h3>
        <ul>
          <li>📚 <b>Formation personnelle</b> - Cours en ligne, certifications</li>
          <li>💻 <b>Équipement</b> - Ordinateur, logiciels, matériel</li>
          <li>⏰ <b>Jours libres</b> - RTT supplémentaires</li>
        </ul>
        
        <p style="background-color: #e3f2fd; padding: 15px; border-left: 4px solid #2196f3; margin: 20px 0;">
          Pour utiliser votre budget, contactez le département RH.<br/>
          Votre budget expire dans 12 mois s'il n'est pas utilisé.
        </p>
        
        <a href="https://skillflow.sharepoint.com/sites/formation/portail-formateur/badges" 
           style="background-color: #2D3869; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
          Gérer mon budget
        </a>
      </body>
    </html>
    """
  }
}
```

#### Action 4: Marquer comme notifié

```json
{
  "Type": "SharePoint - Update item",
  "List": "FormatorRewards",
  "ID": "@{item()['ID']}",
  
  "Fields": {
    "IsNotified": true,
    "NotificationDate": "@{utcNow()}"
  }
}
```

### 3. RÉSUMÉ W5

- **Trigger**: Scheduled weekly
- **Outputs**: Email budget summary
- **Coût**: 4 actions × N formateurs

---

## 📋 RÉCAPITULATIF WORKFLOWS

| Workflow | Trigger | Outputs | Temps | Coût |
|----------|---------|---------|-------|------|
| W1b SessionProposal | Created (Proposée) | Email + Teams | < 30s | 1 |
| W2 SessionAccepted | HTTP POST | Email + Calendar + Teams | < 1min | 6 |
| W2b SessionRejected | HTTP POST | Email + Task + Teams | < 1min | 6 |
| W3 SessionCompleted | Modified (Terminée) | Email + Reward + Teams | < 2min | 7 |
| W4 BadgeUnlocked | HTTP POST | Email + Teams | < 30s | 3 |
| W5 BudgetReward | Scheduled Weekly | Email summary | < 1min | 4×N |

**Total Actions**: ~27 actions de base + N pour W5

---

## 🔐 SECURITY & PERMISSIONS

### SharePoint Lists Permissions
```
Sessions: 
  - Admins: Full Control
  - Formateurs: Edit (own items only)
  - Employees: Read

FormatorBadges:
  - Admins: Full Control
  - Formateurs: Read (own)
  - Employees: Read (all)

FormatorRewards:
  - Admins: Full Control
  - Formateurs: Read (own)
  - Employees: None
```

### Flow Permissions
```
- Workflows called by: Authenticated users only
- SharePoint access: Service Principal (with minimal permissions)
- Email: Shared mailbox for no-reply@skillflow
- Teams: Bot account (skillflow-bot@company)
```

---

## 🧪 TESTING WORKFLOWS

### Test Case 1: Complete W1b → W2 Flow
```
1. Admin creates session (Proposée)
   ✓ W1b triggers → Email sent
   ✓ Formateur receives notification
2. Formateur clicks Accept
   ✓ W2 triggers → Status becomes Programmée
   ✓ Email confirmation received
   ✓ Calendar invite created
   ✓ Admin notified
```

### Test Case 2: Complete Rejection Flow
```
1. Admin creates session
   ✓ W1b triggers
2. Formateur clicks Reject + enters reason
   ✓ W2b triggers → Status becomes Refusée
   ✓ Both notified
   ✓ Admin task created
```

### Test Case 3: Reward Calculation Flow
```
1. Session completed
   ✓ W3 triggers
   ✓ Reward calculated (30 participants, 87% score, 8h)
   ✓ Should be: (30*10) + (0.87*200) + (8*25) = 674€
   ✓ FormatorRewards item created
   ✓ Email sent with calculation breakdown
```

---

## ⚠️ ERROR HANDLING

### For all workflows:
```
If HTTP call fails:
  → Retry 3 times with exponential backoff
  → Send alert email to admin
  → Log to diagnostic table

If email fails:
  → Queue for retry (next day)
  → Log error
  → Don't block workflow

If SharePoint update fails:
  → Rollback previous actions
  → Alert admin
  → Manual intervention required
```

---

## 📊 MONITORING & LOGGING

### Each workflow should log:
- Start time / End time
- Success / Failure status
- Input parameters
- Output results
- Error messages (if any)

### Logging location:
```
SharePoint List: "WorkflowLogs"
Columns:
- WorkflowName
- EventType
- Timestamp
- Status
- Details (JSON)
- Error (if failed)
```

---

**Status**: ✅ Ready to implement in Power Automate  
**Total Workflows**: 6  
**Total Actions**: ~27+  
**Estimated Setup Time**: 4-6 hours
