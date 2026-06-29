# 🔧 GUIDE D'IMPLÉMENTATION - PRIORITÉS CRITIQUES

## TABLE DES MATIÈRES
1. Configuration Power Automate (W1-W4)
2. Complétion RH Access Management
3. Peuplement Données SharePoint
4. Validation Workflows

---

## 📌 SECTION 1: Configuration Power Automate

### Overview des 4 Workflows Requis

```
┌──────────────────────────────────────────────────────┐
│     POWER AUTOMATE WORKFLOW ORCHESTRATION             │
├──────────────────────────────────────────────────────┤
│                                                      │
│  W1: Session Created                                │
│  ├─ Trigger: HTTP POST from SessionService          │
│  ├─ Action: Send Email to Formateur                 │
│  └─ Payload: Session details + attendees            │
│                                                      │
│  W2: Attendance Marked - Absent                      │
│  ├─ Trigger: HTTP POST from FormatorService         │
│  ├─ Action: Email to absent participants            │
│  └─ Payload: Session info + missing attendees       │
│                                                      │
│  W3: Evaluation Completed (Score >= 70)             │
│  ├─ Trigger: HTTP POST from FormatorService         │
│  ├─ Action: Generate PDF Certificate                │
│  └─ Payload: Employee data + score + training       │
│                                                      │
│  W4: Certificate Ready for Delivery                  │
│  ├─ Trigger: HTTP POST from AdminService            │
│  ├─ Action: Email Certificate to Employee           │
│  └─ Payload: PDF attachment + congratulations       │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### 🔴 WORKFLOW W1: Session Created → Notify Formateur

**Étapes à suivre**:

#### 1. Créer le Flow dans Power Automate

```
Power Automate > Create > Cloud flows > Instant cloud flow (button)
Nom: "W1_Session_Created_Notify_Formateur"
Trigger Type: "When an HTTP request is received"
```

#### 2. Définir le Trigger Schema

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
  }
}
```

#### 3. Ajouter l'action d'email

```
Action: Send an email (Office 365 Outlook)
To: @triggerBody()['formateurEmail']
Subject: "Nouvelle Session Créée: @triggerBody()['sessionTitle']"
Body: |
  Bonjour @triggerBody()['formateurName'],
  
  Une nouvelle session de formation a été créée:
  
  📚 Formation: @triggerBody()['sessionTitle']
  📅 Date: @triggerBody()['startDate']
  📍 Lieu: @triggerBody()['location']
  👥 Participants: @triggerBody()['attendeeCount']
  🔗 Session ID: @triggerBody()['sessionId']
  
  Veuillez consulter le portail pour plus de détails.
  
  Cordialement,
  Système SkillFlow
```

#### 4. Récupérer l'URL du Trigger

1. Sauvegarder le flow
2. Cliquer sur le trigger "When an HTTP request is received"
3. Copier l'URL HTTP POST générée
4. Exemple: `https://prod-XXX.logic.azure.com/workflows/xxxxx/triggers/manual/paths/invoke?api-version=2016-04-01&sp=%2Ftriggers%2Fmanual...`

#### 5. Récupérer l'ID du Flow

1. Aller dans Power Automate > My flows
2. Cliquer sur le flow "W1_Session_Created_Notify_Formateur"
3. Dans l'URL, voir: `.../flows/shared_XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX/...`
4. L'ID c'est: `XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX`

#### 6. Appel depuis le code TypeScript

```typescript
// src/shared/services/PowerAutomateIntegrationService.ts

export class PowerAutomateIntegrationService {
  public static async triggerW1_SessionNotification(
    session: ISession,
    formateur: IEmploye
  ): Promise<void> {
    const payload = {
      sessionId: session.Id,
      sessionTitle: session.Title,
      startDate: session.StartDate,
      formateurEmail: formateur.Email,
      formateurName: formateur.Title,
      attendeeCount: session.Participants?.length || 0,
      location: session.Location || "À déterminer"
    };

    try {
      await fetch(POWER_AUTOMATE_CONFIG.workflows.W1_SESSION_NOTIFICATION.url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        signal: AbortSignal.timeout(POWER_AUTOMATE_CONFIG.options.timeout)
      });
    } catch (error) {
      console.error('W1 Workflow failed:', error);
      if (!POWER_AUTOMATE_CONFIG.options.ignoreErrors) throw error;
    }
  }
}
```

---

### 🟠 WORKFLOW W2: Attendance Marked - Email Absents

**Process similaire à W1**:

#### 1. Créer le Flow

```
Nom: "W2_Attendance_Marked_Email_Absents"
Trigger: HTTP POST
```

#### 2. Trigger Schema

```json
{
  "type": "object",
  "properties": {
    "sessionId": { "type": "string" },
    "sessionTitle": { "type": "string" },
    "sessionDate": { "type": "string" },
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

#### 3. Actions

```
For each absent employee:
  Send email with:
  - Subject: "Absence notée - @{sessionTitle} du @{sessionDate}"
  - Body: Reminder + instructions pour justifier/rattraper
```

#### 4. Récupérer URL et ID → Mettre à jour PowerAutomateConfig.ts

---

### 🟡 WORKFLOW W3: Evaluation Complete → Generate Certificate

**Ce workflow est plus complexe - avec PDF generation**:

#### 1. Créer le Flow

```
Nom: "W3_Evaluation_Complete_Generate_Certificate"
Trigger: HTTP POST
```

#### 2. Trigger Schema

```json
{
  "type": "object",
  "properties": {
    "employeeId": { "type": "string" },
    "employeeName": { "type": "string" },
    "trainingTitle": { "type": "string" },
    "score": { "type": "number" },
    "completionDate": { "type": "string" },
    "formateurName": { "type": "string" }
  }
}
```

#### 3. Conditions & Actions

```
Condition: IF @triggerBody()['score'] >= 70
  
  THEN:
    1. Create PDF certificate (utiliser Template variable ou DocuSign)
    2. Save to SharePoint Document Library (Certificats)
    3. Send email to employee with attachment
    
  ELSE:
    1. Log unsuccessful evaluation
    2. Send retry instructions
```

#### 4. Récupérer URL et ID → Mettre à jour PowerAutomateConfig.ts

---

### 🟢 WORKFLOW W4: Score >= 70 → Send Certificate Email

**Workflow final de notification**:

#### 1. Créer le Flow

```
Nom: "W4_Certificate_Ready_Send_Email"
Trigger: HTTP POST
```

#### 2. Trigger Schema

```json
{
  "type": "object",
  "properties": {
    "employeeEmail": { "type": "string" },
    "employeeName": { "type": "string" },
    "trainingTitle": { "type": "string" },
    "certificateLink": { "type": "string" },
    "congratulationsMessage": { "type": "string" }
  }
}
```

#### 3. Email Template

```html
Subject: 🎉 Certificat de Formation Obtenu!

Body:
Félicitations @{employeeName}!

Vous avez complété avec succès la formation:
📚 @{trainingTitle}

Votre certificat est disponible:
📄 @{certificateLink}

@{congratulationsMessage}

Merci d'avoir participé!
```

---

### ✅ FINALIZATION: Mettre à jour PowerAutomateConfig.ts

Une fois les 4 workflows créés:

```typescript
// src/shared/config/PowerAutomateConfig.ts

export const POWER_AUTOMATE_CONFIG = {
  environment: 'default-[REAL_ENV_ID]',
  tenantId: '[YOUR_TENANT_ID]',
  
  workflows: {
    W1_SESSION_NOTIFICATION: {
      id: '[REAL_W1_ID]',
      name: 'Session Created - Notify Formateur',
      url: 'https://prod-[REAL_REGION].logic.azure.com/workflows/shared_[REAL_W1_ID]/triggers/manual/...',
      status: 'CONFIGURED'  // Changed from TODO
    },
    W2_ATTENDANCE_REMINDER: {
      id: '[REAL_W2_ID]',
      name: 'Attendance Marked - Email to Absents',
      url: 'https://prod-[REAL_REGION].logic.azure.com/workflows/shared_[REAL_W2_ID]/triggers/manual/...',
      status: 'CONFIGURED'
    },
    W3_CERTIFICATE_GENERATION: {
      id: '[REAL_W3_ID]',
      name: 'Evaluation Complete - Generate Certificate',
      url: 'https://prod-[REAL_REGION].logic.azure.com/workflows/shared_[REAL_W3_ID]/triggers/manual/...',
      status: 'CONFIGURED'
    },
    W4_CERTIFICATE_EMAIL: {
      id: '[REAL_W4_ID]',
      name: 'Score >= 70 - Send Certificate by Email',
      url: 'https://prod-[REAL_REGION].logic.azure.com/workflows/shared_[REAL_W4_ID]/triggers/manual/...',
      status: 'CONFIGURED'
    }
  }
};
```

---

## 📌 SECTION 2: Complétion RH Access Management

### Fichier à modifier
**`src/webparts/rhPortal/GestionAcces/GestionAccesTab.tsx`**

### TODO #1: Load Employes (Line 38)

**Avant**:
```typescript
// Line 35-40
const GestionAccesTab: React.FC<IGestionAccesTabProps> = (props) => {
  const [employes, setEmployes] = useState<IEmploye[]>([]);
  
  // TODO: Load employes from SharePoint
  useEffect(() => {
    // Need to load data
  }, []);
```

**Après - Code à implémenter**:
```typescript
import { useSharePointData } from '@/shared/hooks/useSharePointData';
import { EmployeService } from '@/shared/services/EmployeService';

const GestionAccesTab: React.FC<IGestionAccesTabProps> = (props) => {
  const [employes, setEmployes] = useState<IEmploye[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  
  useEffect(() => {
    const loadEmployes = async () => {
      try {
        setLoading(true);
        const data = await EmployeService.getAll();
        setEmployes(data);
        setError(null);
      } catch (err) {
        console.error('Failed to load employes:', err);
        setError('Erreur lors du chargement des employés');
      } finally {
        setLoading(false);
      }
    };
    
    loadEmployes();
  }, []);
  
  if (loading) return <div>Chargement...</div>;
  if (error) return <div className={styles.error}>{error}</div>;
  
  return (
    // ... rest of component
  );
};
```

### TODO #2: Save Changes to Service (Line 63)

**Avant**:
```typescript
// Line 60-65
const handleSaveAccess = async (employeId: string, newRoles: string[]) => {
  // TODO: Save changes to service
  console.log('Save:', employeId, newRoles);
};
```

**Après - Code à implémenter**:
```typescript
import { AccessControlService } from '@/shared/services/AccessControlService';

const handleSaveAccess = async (employeId: string, newRoles: string[]) => {
  try {
    // 1. Validate roles
    const validRoles = ['Employee', 'Manager', 'RH', 'Admin', 'Formateur'];
    const invalidRoles = newRoles.filter(r => !validRoles.includes(r));
    
    if (invalidRoles.length > 0) {
      setError(`Rôles invalides: ${invalidRoles.join(', ')}`);
      return;
    }
    
    // 2. Update in SharePoint via service
    const result = await AccessControlService.updateEmployeeRoles(
      employeId,
      newRoles
    );
    
    // 3. Update local state
    setEmployes(prev => 
      prev.map(e => 
        e.Id === employeId 
          ? { ...e, Roles: newRoles } 
          : e
      )
    );
    
    // 4. Show success message
    setSuccess(`Accès mis à jour pour ${employeId}`);
    
    // 5. Audit logging
    await AuditService.logAccessChange({
      employeId,
      previousRoles: employes.find(e => e.Id === employeId)?.Roles || [],
      newRoles,
      changedBy: props.userId,
      timestamp: new Date()
    });
    
  } catch (err) {
    console.error('Failed to save access:', err);
    setError('Erreur lors de la sauvegarde des droits d\'accès');
  }
};
```

### Service à créer: AccessControlService

**Créer**: `src/shared/services/AccessControlService.ts`

```typescript
import { PnPService } from './PnPService';

export class AccessControlService {
  private static readonly LIST_NAME = 'AccessControl'; // À créer dans SharePoint
  
  public static async updateEmployeeRoles(
    employeId: string,
    roles: string[]
  ): Promise<any> {
    return PnPService.updateListItem(
      this.LIST_NAME,
      employeId,
      {
        EmployeeId: employeId,
        Roles: roles.join(';#'),  // Multi-select format
        LastModified: new Date(),
        ModifiedBy: PnPService.getCurrentUser()
      }
    );
  }
  
  public static async getEmployeeRoles(employeId: string): Promise<string[]> {
    const item = await PnPService.getListItemById(this.LIST_NAME, employeId);
    if (!item?.Roles) return ['Employee']; // Default role
    return item.Roles.split(';#').filter(r => r); // Parse multi-select
  }
  
  public static async getAccessAudit(employeId: string): Promise<any[]> {
    return PnPService.queryList(
      'AccessAudit',
      `EmployeeId eq '${employeId}'`,
      'Created',
      'desc'
    );
  }
}
```

### SharePoint List à créer: AccessControl

Créer une nouvelle liste SharePoint avec les colonnes:
- **EmployeeId** (Text, unique)
- **Roles** (Multiple select: Employee, Manager, RH, Admin, Formateur)
- **LastModified** (DateTime)
- **ModifiedBy** (Person/Group)
- **Status** (Choice: Active, Inactive)

---

## 📌 SECTION 3: Peuplement Données SharePoint

### Liste 1: Competences (Actuellement VIDE)

**Script PowerShell**:

```powershell
# scripts/populate-competences.ps1

$siteUrl = "https://your-sharepoint-site.sharepoint.com/sites/SkillFlow"
$listName = "Competences"

Connect-PnPOnline -Url $siteUrl -Interactive

$competences = @(
    @{ Title = "Communication"; Category = "Soft Skills"; Level = "Intermediate" },
    @{ Title = "Leadership"; Category = "Soft Skills"; Level = "Advanced" },
    @{ Title = "Project Management"; Category = "Management"; Level = "Intermediate" },
    @{ Title = "SharePoint"; Category = "Technical"; Level = "Advanced" },
    @{ Title = "Power Automate"; Category = "Technical"; Level = "Intermediate" },
    @{ Title = "Data Analysis"; Category = "Technical"; Level = "Basic" },
    @{ Title = "SQL"; Category = "Technical"; Level = "Advanced" },
    @{ Title = "Azure"; Category = "Technical"; Level = "Intermediate" },
    @{ Title = "Customer Service"; Category = "Soft Skills"; Level = "Intermediate" },
    @{ Title = "Problem Solving"; Category = "Soft Skills"; Level = "Advanced" }
)

foreach ($comp in $competences) {
    Add-PnPListItem -List $listName -Values @{
        Title = $comp.Title
        Category = $comp.Category
        Level = $comp.Level
    }
}

Write-Host "✅ $($competences.Count) competences added to SharePoint"
```

**Exécution**:
```powershell
cd scripts
.\populate-competences.ps1
```

### Liste 2: Sessions (Partiellement peuplée)

**Vérifier les données existantes**:

```typescript
// src/shared/services/SessionService.ts

public static async getSessionStats(): Promise<any> {
  const sessions = await this.getAll();
  console.log(`Total Sessions: ${sessions.length}`);
  console.log(`With Participants: ${sessions.filter(s => s.Participants?.length).length}`);
  console.log(`No Participants: ${sessions.filter(s => !s.Participants?.length).length}`);
  return { total: sessions.length };
}
```

**Script pour compléter**:

```powershell
# scripts/populate-sessions.ps1

$siteUrl = "https://your-sharepoint-site.sharepoint.com/sites/SkillFlow"

Connect-PnPOnline -Url $siteUrl -Interactive

$sessions = @(
    @{ 
        Title = "SharePoint Advanced Techniques"
        StartDate = "2026-05-15"
        EndDate = "2026-05-17"
        Formateur = "Ahmed Mohamed"
        MaxParticipants = 20
        Status = "Scheduled"
    },
    @{ 
        Title = "Power Automate Workflows"
        StartDate = "2026-06-01"
        EndDate = "2026-06-02"
        Formateur = "Sarah Chen"
        MaxParticipants = 15
        Status = "Scheduled"
    },
    # ... Add more sessions
)

foreach ($session in $sessions) {
    Add-PnPListItem -List "Sessions" -Values @{
        Title = $session.Title
        StartDate = [datetime]::Parse($session.StartDate)
        EndDate = [datetime]::Parse($session.EndDate)
        FormatorName = $session.Formateur
        MaxParticipants = $session.MaxParticipants
        Status = $session.Status
    }
}
```

### Liste 3: SessionParticipants (Sparse - ajouter plus de données)

```typescript
// Fonction pour générer sample data
export async function generateSampleSessionParticipants() {
  const sessions = await SessionService.getAll();
  const employees = await EmployeService.getAll();
  
  for (const session of sessions.slice(0, 3)) {
    // Add 5-10 random participants per session
    const participantCount = Math.floor(Math.random() * 5) + 5;
    const shuffled = employees.sort(() => Math.random() - 0.5);
    
    for (const emp of shuffled.slice(0, participantCount)) {
      await SessionParticipantService.create({
        SessionId: session.Id,
        EmployeeId: emp.Id,
        Status: 'Registered',
        JoinDate: new Date()
      });
    }
  }
}
```

---

## 📌 SECTION 4: Validation Workflows End-to-End

### Test Scenario 1: Demande Formation Complète

```
Timeline: 30 minutes

Step 1: Employee submits request (2 min)
  - Open EmployeePortal > Demandes > "Nouvelle Demande"
  - Select: Formation = "SharePoint Advanced"
  - Expected: Confirmation message ✅

Step 2: Manager approves (5 min)
  - Open ManagerPortal > Approbations
  - See demande with status "Soumise"
  - Click Approve
  - Expected: Status = "Approuvee_Manager" ✅
  - Expected: Email notification received

Step 3: RH validates (5 min)
  - Open RhPortal > Validations
  - Review budget, competence match
  - Click Approve
  - Expected: Status = "Approuvee_RH" ✅
  - Expected: Email to Admin

Step 4: Admin assigns session (5 min)
  - Open AdminPortal > Approbations
  - Select session from dropdown
  - Click Assign
  - Expected: Status = "Acceptee" ✅
  - Expected: Employee receives notification

Step 5: Verify completion (5 min)
  - Employee: Check "Mes Formations" > see assigned session
  - Admin: Check "Sessions" > see employee registered
  - DB: Verify all entries created
  - Expected: All statuses updated ✅
```

### Test Scenario 2: Proposition Catalogue

```
Timeline: 30 minutes

Step 1: Manager proposes formation (3 min)
  - ManagerPortal > Propositions > "Nouvelle Proposition"
  - Enter: Title, Duration, Skills, Budget, Justification
  - Click Submit
  - Expected: Confirmation ✅

Step 2: RH reviews (5 min)
  - RhPortal > Propositions
  - See status "EnAttente"
  - Review details
  - Click Approve
  - Expected: Status = "Approuvee" ✅

Step 3: Admin adds to catalogue (5 min)
  - AdminPortal > Catalogue > Propositions
  - See approved proposition
  - Click "Add to Catalogue"
  - Expected: Formation created in CatalogueFormations ✅

Step 4: Employees see new formation (10 min)
  - EmployeePortal > Catalogue > Refresh
  - See new formation listed
  - Can submit demande for it
  - Expected: Formation available ✅

Step 5: Analytics updated (2 min)
  - Check Dashboard KPI
  - See "New formations this month +1"
  - Expected: Analytics updated ✅
```

### Test Checklist Power Automate

```
☐ W1 - Session notification emails received
☐ W2 - Absence reminder emails sent correctly
☐ W3 - Certificate generated for score >= 70
☐ W4 - Certificate email delivery successful
☐ Email formatting looks professional
☐ All dynamic data populated correctly
☐ Error handling works (invalid data rejected)
☐ Retry logic functions properly
☐ Logging captures all attempts
```

---

## 📊 SUMMARY TABLE: Priorités Critiques

| Item | Durée | Criticité | Owner |
|------|-------|-----------|-------|
| Power Automate W1-W4 | 8 hours | 🔴 CRITICAL | DevOps |
| RH GestionAcces completion | 4 hours | 🔴 CRITICAL | Backend |
| Competences data seeding | 1 hour | 🟠 HIGH | Data |
| Sessions data completion | 2 hours | 🟠 HIGH | Data |
| E2E workflow testing | 4 hours | 🔴 CRITICAL | QA |
| Production deployment prep | 2 hours | 🟠 HIGH | DevOps |

**Total Time**: ~26 hours (3 business days)

---

**Document généré**: 2026-04-19  
**Version**: 1.0 - IMPLEMENTATION GUIDE
