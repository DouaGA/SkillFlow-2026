# 🏗️ SPRINT 2 - ARCHITECTURE FONCTIONNELLE
## Acteurs → Services → Fonctionnalités

**Date**: 21 Avril 2026  
**Projet**: SkillFlow Formation Management  
**Version**: 1.0  

---

## 📊 DIAGRAMME FLUX COMPLET

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              ACTEURS UTILISATEURS                           │
├──────────────────┬──────────────────┬──────────────────┬────────────────────┤
│  👤 EMPLOYÉ      │  👨‍💼 MANAGER      │  👩‍💼 RH / ADMIN    │  🔐 ADMINISTRATEUR  │
└──────────────────┴──────────────────┴──────────────────┴────────────────────┘
         ↓                   ↓                   ↓                   ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                           COUCHE CONTRÔLE (Services)                        │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  💰 BUDGET SERVICES          📅 SESSION SERVICES      🎓 CERTIFICAT SERVICES│
│  ├─ BudgetService            ├─ SessionService        ├─ CertificatService │
│  ├─ BudgetManagementService  ├─ EmployeService       ├─ ApprobationService│
│  └─ PnPService               ├─ DepartementService    └─ AuditService      │
│                              └─ FormationService                            │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
         ↓                   ↓                   ↓                   ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                           COUCHE DONNÉES (SharePoint)                       │
├──────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  Budgets (Departements)    Sessions              Certifications            │
│  ├─ AnnualBudget           ├─ FormationId        ├─ EmployeId             │
│  ├─ Spent                  ├─ DateDebut          ├─ DateObtention         │
│  ├─ Forecast               ├─ DateFin            ├─ Verifie               │
│  └─ AlertThreshold         ├─ PlacesMax          ├─ Statut                │
│                            └─ Participants       └─ Competences          │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 👥 ACTEURS ET LEURS PERMISSIONS

### 1️⃣ **EMPLOYÉ** (Acteur Principal - Consommateur)

```
┌─────────────────────────────────────────────────────────────┐
│ EMPLOYÉ - Consultation & Participation                      │
├─────────────────────────────────────────────────────────────┤
│ Classe Interface: IEmploye                                  │
│ Service Principal: EmployeService                           │
│ Relations avec:                                             │
│   ├─ BudgetService (Lecture seule)                          │
│   ├─ SessionService (Consultation)                          │
│   └─ CertificatService (Consultation)                       │
└─────────────────────────────────────────────────────────────┘

FONCTIONNALITÉS:
┌──────────────────────────────────────────────┐
│ 💰 BUDGET                                    │
├──────────────────────────────────────────────┤
│ ✓ Consulter allocation budget personnel      │
│   └─ BudgetService.getBudgetById()           │
│   └─ IEmploye.BudgetAnnuel                   │
│   └─ Affiche: Budget total, Consumé, Restant│
│                                              │
│ ✓ Voir prévisions budget (forecast)          │
│   └─ IBudget.Forecast                        │
│                                              │
│ ✗ IMPOSSIBLE: Modifier, Valider, Approuver  │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 📅 SESSIONS                                  │
├──────────────────────────────────────────────┤
│ ✓ Consulter catalogue sessions               │
│   └─ SessionService.getAllSessions()         │
│   └─ ISession.FormationId, DateDebut, etc.   │
│                                              │
│ ✓ S'inscrire à une session                   │
│   └─ SessionService.addParticipant()         │
│   └─ ISession.Participants +1                │
│                                              │
│ ✓ Voir son calendrier personnel              │
│   └─ SessionService.getSessionsByEmploye()   │
│                                              │
│ ✓ Consulter détails session                  │
│   └─ SessionService.getSessionById()         │
│                                              │
│ ✗ IMPOSSIBLE: Créer, Modifier, Évaluer      │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 🎓 CERTIFICATS                               │
├──────────────────────────────────────────────┤
│ ✓ Consulter ses certificats                  │
│   └─ CertificatService.getCertificatsByEmploye() │
│   └─ ICertificat.Statut = 'Approuve'         │
│                                              │
│ ✓ Télécharger certificat                     │
│   └─ ICertificat.LienCertificat (PDF)        │
│                                              │
│ ✓ Voir historique certifications             │
│   └─ CertificatService.getCertificatsByEmploye() │
│                                              │
│ ✗ IMPOSSIBLE: Générer, Valider, Modifier    │
└──────────────────────────────────────────────┘

CODE EXEMPLE:
  // Employé consulte son budget
  const employe = await EmployeService.getById(employeId);
  const budget = await BudgetService.getBudgetById(employe.DepartementId);
  
  // Employé consulte sessions disponibles
  const sessions = await SessionService.getAllSessions();
  
  // Employé s'inscrit
  await SessionService.addParticipant(sessionId, employeId);
  
  // Employé consulte certificats
  const certs = await CertificatService.getCertificatsByEmploye(employeId);
```

---

### 2️⃣ **MANAGER** (Approbateur Niveau 1)

```
┌─────────────────────────────────────────────────────────────┐
│ MANAGER - Supervision & Approbation                         │
├─────────────────────────────────────────────────────────────┤
│ Classe Interface: IEmploye + ManagerId                      │
│ Service Principal: ApprobationService                       │
│ Relations avec:                                             │
│   ├─ BudgetService (Lecture seule)                          │
│   ├─ SessionService (Supervision)                           │
│   ├─ ApprobationService (Approbation)                       │
│   └─ EmployeService (Voir équipe)                           │
└─────────────────────────────────────────────────────────────┘

FONCTIONNALITÉS:
┌──────────────────────────────────────────────┐
│ 💰 BUDGET                                    │
├──────────────────────────────────────────────┤
│ ✓ Consulter budget équipe/département        │
│   └─ BudgetService.getBudgetByDepartmentName()│
│   └─ Voir: Total, Consomé, Restant, Forecast │
│                                              │
│ ✓ Voir dépenses par employé                  │
│   └─ EmployeService.getAll() + BudgetConsomme│
│                                              │
│ ✗ IMPOSSIBLE: Modifier allocation            │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 📅 SESSIONS                                  │
├──────────────────────────────────────────────┤
│ ✓ Voir sessions de son équipe                │
│   └─ SessionService.getSessionsByDepartment()│
│                                              │
│ ✓ Consulter détails participants            │
│   └─ SessionService.getSessionById()         │
│   └─ ISession.Participants list              │
│                                              │
│ ✓ Voir attendance/taux de participation      │
│   └─ SessionService.getAttendanceStats()     │
│                                              │
│ ✗ IMPOSSIBLE: Créer, Modifier, Clôturer     │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 📋 APPROBATIONS (CLÉS)                       │
├──────────────────────────────────────────────┤
│ ✓ APPROUVER demande de formation             │
│   └─ ApprobationService.approveByManager()   │
│   └─ IApprobation.EtapeCourante = "RH"       │
│   └─ Ajouter commentaire optionnel           │
│                                              │
│ ✓ REJETER demande avec justification         │
│   └─ ApprobationService.rejectByManager()    │
│   └─ IApprobation.Statut = "Rejetee"         │
│   └─ Raison: obligatoire dans commentaire    │
│                                              │
│ ✓ Voir toutes approbations (à lui)           │
│   └─ ApprobationService.getByEtape('Manager')│
│   └─ Filtrer par: Statut, Priorité, Employe │
│                                              │
│ ✓ Ajouter commentaire                        │
│   └─ IApprobation.CommentaireManager         │
│                                              │
│ ✗ IMPOSSIBLE: Approuver comme RH/Admin      │
└──────────────────────────────────────────────┘

CODE EXEMPLE:
  // Manager approuve demande
  const approbation = await ApprobationService.getById(approId);
  await ApprobationService.approveByManager({
    id: approId,
    managerId: managerId,
    commentaire: "Formation pertinente pour le projet"
  });
  
  // Manager rejette demande
  await ApprobationService.rejectByManager({
    id: approId,
    managerId: managerId,
    raison: "Budget insuffisant ce trimestre"
  });
  
  // Manager consulte budget équipe
  const budget = await BudgetService.getBudgetByDepartmentName("IT");
```

---

### 3️⃣ **RESPONSABLE RH** (Approbateur Niveau 2 + Gestionnaire)

```
┌─────────────────────────────────────────────────────────────┐
│ RH - Gestion Complète (Budget, Sessions, Certificats)       │
├─────────────────────────────────────────────────────────────┤
│ Classe Interface: IEmploye + RHId                           │
│ Services Principaux:                                        │
│   ├─ ApprobationService (Approbation)                       │
│   ├─ BudgetManagementService (Gestion budget)               │
│   ├─ SessionService (Création/Gestion)                      │
│   ├─ CertificatService (Validation/Distribution)            │
│   └─ AuditService (Traçabilité)                             │
└─────────────────────────────────────────────────────────────┘

FONCTIONNALITÉS:
┌──────────────────────────────────────────────┐
│ 💰 BUDGET (Gestion Complète)                 │
├──────────────────────────────────────────────┤
│ ✓ MODIFIER allocation budget                 │
│   └─ BudgetService.updateBudget()            │
│   └─ IBudget.AnnualBudget, AlertThreshold    │
│   └─ Audit log: qui, quand, avant/après      │
│                                              │
│ ✓ VÉRIFIER contraintes budget                │
│   └─ BudgetManagementService.checkConstraints()│
│   └─ Règles: Dépense <= Allocation           │
│   └─ Alerte si seuil atteint (80% par défaut)│
│                                              │
│ ✓ GÉNÉRER rapports budget                    │
│   └─ BudgetManagementService.generateReport()│
│   └─ Format: PDF, Excel, Power BI            │
│   └─ Contient: Dépenses, ROI, Tendances      │
│                                              │
│ ✓ ANALYSER ROI formations                    │
│   └─ BudgetManagementService.analyzeROI()    │
│   └─ Calcul: Impact Compétences / Budget     │
│                                              │
│ ✓ CONSOLIDER dépenses réelles                │
│   └─ SessionService.recordAttendance()       │
│   └─ Auto-déduit du budget                   │
│                                              │
│ ✗ IMPOSSIBLE: Déverrouiller approvals Admin  │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 📅 SESSIONS (Gestion Complète)               │
├──────────────────────────────────────────────┤
│ ✓ CRÉER session                              │
│   └─ SessionService.createSession()          │
│   └─ ISession: FormationId, DateDebut/Fin    │
│   └─ PlacesMax, Formateur, Lieu              │
│   └─ Appelle: BudgetService.checkConstraints()│
│                                              │
│ ✓ MODIFIER session                           │
│   └─ SessionService.updateSession()          │
│   └─ Avant 24h avant: avertir participants   │
│                                              │
│ ✓ GÉRER participants                         │
│   └─ SessionService.addParticipant()         │
│   └─ SessionService.removeParticipant()      │
│   └─ Confirmations automatiques par email     │
│                                              │
│ ✓ ENREGISTRER présence                       │
│   └─ SessionService.recordAttendance()       │
│   └─ Marquer: Présent, Absent, Justifié      │
│   └─ Déclenche: Génération certificat auto   │
│                                              │
│ ✓ ÉVALUER session                            │
│   └─ SessionService.evaluateSession()        │
│   └─ Saisir: Note (1-5), Feedback, Reco      │
│   └─ Critères: >=80% présence, >=12/20 note  │
│                                              │
│ ✓ PUBLIER calendrier                         │
│   └─ SessionService.publishCalendar()        │
│   └─ Accessible: Tous employés, iCal, Email  │
│                                              │
│ ✗ IMPOSSIBLE: Supprimer sessions clôturées   │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 🎓 CERTIFICATS (Validation + Distribution)   │
├──────────────────────────────────────────────┤
│ ✓ GÉNÉRER certificat (Auto ou Manuel)        │
│   └─ CertificatService.generateCertificate() │
│   └─ Trigger: SessionService.recordAttendance()│
│   └─ Critères: >=80% + >=12/20 notes         │
│                                              │
│ ✓ VALIDER certificat                         │
│   └─ CertificatService.validateCertificate() │
│   └─ ICertificat.Statut = "Approuve"         │
│   └─ Signature numérique RH                  │
│   └─ Rejet possible (Statut = "Rejete")      │
│                                              │
│ ✓ DISTRIBUER certificat                      │
│   └─ CertificatService.distributeCertificate()│
│   └─ Canaux: Email, Portail, PDF             │
│   └─ Auto-notification participant           │
│                                              │
│ ✓ CONSULTER certificats                      │
│   └─ CertificatService.getCertificates()     │
│   └─ Filtrer par: Statut, Employe, Formation │
│                                              │
│ ✗ IMPOSSIBLE: Supprimer certificats validés  │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 📋 APPROBATIONS (Niveau 2)                   │
├──────────────────────────────────────────────┤
│ ✓ APPROUVER demande                          │
│   └─ ApprobationService.approveByRH()        │
│   └─ IApprobation.EtapeCourante = "Admin"    │
│                                              │
│ ✓ REJETER demande                            │
│   └─ ApprobationService.rejectByRH()         │
│   └─ Notification automatique Manager + Employe│
│                                              │
│ ✓ MODIFIER allocation budget approuvée       │
│   └─ BudgetManagementService.updateAllocated()│
│   └─ IApprobation.BudgetApprouve             │
│                                              │
│ ✓ Consulter tous workflows en cours          │
│   └─ ApprobationService.getByEtape('RH')     │
│   └─ Statistiques: En attente, Approuvées, Rejetées│
│                                              │
│ ✗ IMPOSSIBLE: Approuver comme Admin          │
└──────────────────────────────────────────────┘

CODE EXEMPLE:
  // RH crée session
  const session = await SessionService.createSession({
    FormationId: 5,
    DateDebut: "2026-05-01",
    DateFin: "2026-05-03",
    PlacesMax: 20,
    FormateurId: 3,
    Lieu: "Salle A123"
  });
  
  // RH ajoute participants
  await SessionService.addParticipant(sessionId, employeId1);
  await SessionService.addParticipant(sessionId, employeId2);
  
  // RH enregistre présence (fin de session)
  await SessionService.recordAttendance({
    sessionId: sessionId,
    attendances: [
      { employeId: 1, status: "Present", duration: 16 },
      { employeId: 2, status: "Absent", justification: "Malade" }
    ]
  });
  // Auto-génère certificats pour taux >= 80%
  
  // RH valide certificats
  const certs = await CertificatService.getCertificates({ status: "En_Attente_Validation" });
  for (const cert of certs) {
    await CertificatService.validateCertificate(cert.Id, rhId);
  }
  
  // RH génère rapport budget
  const report = await BudgetManagementService.generateReport({
    year: 2026,
    format: "PDF"
  });
```

---

### 4️⃣ **ADMINISTRATEUR** (Super-utilisateur)

```
┌─────────────────────────────────────────────────────────────┐
│ ADMINISTRATEUR - Supervision & Exceptionnelle               │
├─────────────────────────────────────────────────────────────┤
│ Classe Interface: IEmploye + AdminId                        │
│ Services Principaux: Tous les services                      │
│ Permissions: Sur-ensemble de RH + Archivage + Auditant      │
└─────────────────────────────────────────────────────────────┘

FONCTIONNALITÉS:
┌──────────────────────────────────────────────┐
│ 💰 BUDGET                                    │
├──────────────────────────────────────────────┤
│ ✓ Toutes opérations RH +                     │
│ ✓ MODIFIER budget post-approbation (exception)│
│   └─ BudgetService.overrideAllocation()      │
│   └─ Traçabilité complète (qui, quand, raison)│
│                                              │
│ ✗ Pas de suppression définitive               │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 📅 SESSIONS                                  │
├──────────────────────────────────────────────┤
│ ✓ Toutes opérations RH +                     │
│ ✓ ÉVALUER comme administrateur               │
│   └─ Accès complet au détail évaluations     │
│                                              │
│ ✓ ARCHIVER sessions                          │
│   └─ SessionService.archiveSession()         │
│   └─ Conservation 5+ ans légalement          │
│                                              │
│ ✗ Pas de suppression définitive               │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 🎓 CERTIFICATS                               │
├──────────────────────────────────────────────┤
│ ✓ Toutes opérations RH +                     │
│ ✓ MODIFIER certificat (exception)            │
│   └─ CertificatService.modifyCertificate()   │
│   └─ Corrections de données avant validation │
│                                              │
│ ✓ ARCHIVER certificats                       │
│   └─ CertificatService.archiveCertificate()  │
│   └─ Dossier légal/conformité                │
│                                              │
│ ✓ RÉVOQUER certificat                        │
│   └─ CertificatService.revokeCertificate()   │
│   └─ ICertificat.Statut = "Revoque"          │
│                                              │
│ ✗ Pas de suppression définitive               │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 📋 APPROBATIONS (Niveau 3 - Final)           │
├──────────────────────────────────────────────┤
│ ✓ APPROUVER au niveau Admin                  │
│   └─ ApprobationService.approveByAdmin()     │
│   └─ IApprobation.EtapeCourante = "Employe"  │
│                                              │
│ ✓ REJETER avec raison de sécurité/légale     │
│   └─ ApprobationService.rejectByAdmin()      │
│                                              │
│ ✓ Voir ALL approbations (tous statuts)       │
│   └─ Filtre par date, utilisateur, projet    │
│                                              │
│ ✗ IMPOSSIBLE: Approuver comme quelqu'un d'autre│
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│ 🔍 AUDIT & TRAÇABILITÉ                       │
├──────────────────────────────────────────────┤
│ ✓ CONSULTER audit logs complets              │
│   └─ AuditService.getAllLogs()               │
│   └─ Chaque action: Qui, Quand, Avant, Après │
│                                              │
│ ✓ EXPORTER audit trail                       │
│   └─ Conformité légale/RGPD                  │
│                                              │
│ ✓ MONITORER anomalies                        │
│   └─ Alertes sur: Modifications rapides,     │
│   └─ Revenus inhabituels, Accès non autorisés│
│                                              │
│ ✗ IMPOSSIBLE: Supprimer logs                 │
└──────────────────────────────────────────────┘

CODE EXEMPLE:
  // Admin approuve au niveau final
  await ApprobationService.approveByAdmin({
    id: approId,
    adminId: adminId,
    raison: "Conforme à la stratégie RH"
  });
  
  // Admin archive session
  await SessionService.archiveSession(sessionId, adminId);
  
  // Admin consulte logs
  const logs = await AuditService.getLogsByEntity("CertificatService", {
    startDate: "2026-01-01",
    endDate: "2026-04-21"
  });
  
  // Admin exporte audit trail
  const trail = await AuditService.exportTrail({
    format: "CSV",
    filters: { action: "create", entity: "CertificatService" }
  });
```

---

## 📦 CLASSES CLÉS & RESPONSABILITÉS

### **BudgetService**

```typescript
RESPONSABILITÉ: Gestion allocation budgétaire départements

INTERFACE PRINCIPALE:
interface IBudget {
  Id?: number;                 // Identifiant unique
  Title?: string;              // Nom département
  DepartmentId?: number;       // Lien département
  AnnualBudget?: number;       // Budget annuel alloué
  Spent?: number;              // Dépensé à date
  Forecast?: number;           // Prévisions
  FiscalYear?: number;         // Année fiscale
  AlertThreshold?: number;     // Seuil alerte (%)
}

MÉTHODES CLÉS:
  ✓ getAllBudgets()            → Liste tous budgets
  ✓ getBudgetById(id)          → Charge un budget
  ✓ getBudgetByDepartmentName()→ Par dept (nom)
  ✓ getBudgetByDepartmentAndYear()→ Par dept+année
  
  ✓ UTILISATEURS:
    - Employé: lecture getAllBudgets()
    - Manager: getBudgetByDepartmentName()
    - RH: Toutes opérations + gestion

DÉPENDANCES:
  → PnPService (accès SharePoint)
  → Liste SharePoint: "Departements"
```

### **SessionService**

```typescript
RESPONSABILITÉ: CRUD sessions + gestion participants + présence

INTERFACE PRINCIPALE:
interface ISession {
  Id?: number;                 // Identifiant
  FormationId: number;         // Formation associée
  FormateurId: number;         // Formateur responsable
  DateDebut: string;           // ISO 8601: "2026-05-01T09:00"
  DateFin: string;             // ISO 8601: "2026-05-03T17:00"
  PlacesMax: number;           // Capacité max
  Participants: number[];      // List EmployeIds inscrits
  Lieu: string;                // Salle/Virtuel
  Statut: 'Planifiee' | 'En_Cours' | 'Terminees';
  DateCreation: string;
  DateModification: string;
  Attendances: {               // Présences
    [employeId: number]: 'Present' | 'Absent' | 'Justifie'
  };
  EvaluationNote?: number;     // 1-5 étoiles
  EvaluationFeedback?: string;
}

MÉTHODES CLÉS:
  ✓ getAllSessions()           → Calendrier public
  ✓ getSessionById(id)         → Détails session
  ✓ getSessionsByEmploye(empId)→ Sessions participant
  ✓ getSessionsByFormation(formId)→ Par formation
  ✓ getSessionsByDepartment(deptId)→ Par département
  
  ✓ createSession(data)        → Créer (validation budget!)
  ✓ updateSession(id, data)    → Modifier
  ✓ addParticipant(sessionId, employeId)  → Inscrire
  ✓ removeParticipant(sessionId, employeId)→ Retirer
  
  ✓ recordAttendance(data)     → Marquer présence
  ✓ evaluateSession(id, note, feedback)   → Noter
  ✓ publishCalendar()          → Publier iCal + Email
  
  ✓ UTILISATEURS:
    - Employé: read getAllSessions, addParticipant(self)
    - Manager: read + getSessionsByDepartment()
    - RH: Toutes opérations
    - Admin: Toutes opérations + archivage

DÉPENDANCES:
  → PnPService (SharePoint)
  → BudgetService (check constraints créer session)
  → FormationService (validation FormationId)
  → EmployeService (validation participants)
  → CertificatService (trigger certificat sur présence)
```

### **CertificatService**

```typescript
RESPONSABILITÉ: Gestion certificats + validation + distribution

INTERFACE PRINCIPALE:
interface ICertificat {
  Id?: number;
  Title: string;               // Identifiant unique
  FormationTitle: string;      // Titre formation
  EmployeId: number;           // Participant
  EmployeNom: string;
  EmployeEmail: string;
  OrganismeEmetteur: string;   // Organisme qui émet
  DateObtention: string;       // Date délivrance
  DateExpiration?: string;     // Expiration (opt)
  LienCertificat?: string;     // URL/chemin PDF
  NumeroCertificat?: string;   // Numéro unique
  ConfianceIA?: number;        // Score qualité IA
  Verifie: boolean;            // Validé par RH
  Competences?: string;        // Compétences acquises
  Statut: 'Approuve'           // Statut principal
         | 'En_Attente_Validation'
         | 'Rejete'
         | 'Expire'
         | 'Revoque';
}

MÉTHODES CLÉS:
  ✓ generateCertificate(sessionId)→ Créer (auto après session)
  ✓ validateCertificate(id, rhId)→ Approuver (RH)
  ✓ rejectCertificate(id, reason)→ Rejeter
  ✓ distributeCertificate(id)     → Envoyer
  
  ✓ getCertificatesByEmploye(empId)→ Pour employé
  ✓ getCertificates(filters)       → Requête avancée
  ✓ getCertificateById(id)         → Détail
  
  ✓ modifyCertificate(id, data)   → Corriger (Admin)
  ✓ archiveCertificate(id)         → Archiver (Admin)
  ✓ revokeCertificate(id, reason)  → Révoquer (Admin)
  
  ✓ UTILISATEURS:
    - Employé: getCertificatesByEmploye(self)
    - RH: generateCertificate + validateCertificate + distributeCertificate
    - Admin: Toutes + modifyCertificate + archivage + révocation

TRIGGERS:
  ← SessionService.recordAttendance() (auto-génération si critères OK)
  → ApprobationService.notifyEmployee() (distribution)
  → AuditService.logAction() (traçabilité)

DÉPENDANCES:
  → PnPService (SharePoint "Certifications")
  → SessionService (données évaluation)
  → EmployeService (données participant)
  → PowerAutomateIntegrationService (Email distribution)
```

### **ApprobationService**

```typescript
RESPONSABILITÉ: Workflow approbation: Manager → RH → Admin → Employé

INTERFACE PRINCIPALE:
interface IApprobation {
  Id?: number;
  Title: string;
  DemandeFormationId: number;  // Lien demande originale
  FormationId: number;
  EmployeId: number;           // Demandeur
  ManagerId?: number;          // Approbateur niveau 1
  RHId?: number;               // Approbateur niveau 2
  AdminId?: number;            // Approbateur niveau 3
  
  EtapeCourante: 'Manager' | 'RH' | 'Admin' | 'Employe';
  Statut: 'EnAttente' | 'Approuvee' | 'Rejetee' | 'Modifiee';
  
  DateCreation: string;
  DateModification: string;
  DateApprobationManager?: string;
  DateApprobationRH?: string;
  DateApprobationAdmin?: string;
  DateNotificationEmploye?: string;
  
  CommentaireManager?: string;
  CommentaireRH?: string;
  CommentaireAdmin?: string;
  CommentaireEmploye?: string;
  
  BudgetDemande: number;       // Budget demandé
  BudgetApprouve?: number;     // Budget alloué
  Priorite: 'Basse' | 'Normale' | 'Haute' | 'Critique';
}

FLUX COMPLET:
  1. Employé crée demande → IApprobation créée
  2. Étape MANAGER:
     - Manager consulte (getByEtape('Manager'))
     - Manager approuve (approveByManager) ou rejette (rejectByManager)
     - Si approuvée → EtapeCourante = "RH"
     - Si rejetée → Statut = "Rejetee", notification employé
  
  3. Étape RH:
     - RH consulte (getByEtape('RH'))
     - RH approuve (approveByRH) ou rejette (rejectByRH)
     - RH peut modifier BudgetApprouve
     - Si approuvée → EtapeCourante = "Admin"
  
  4. Étape ADMIN:
     - Admin consult (getByEtape('Admin'))
     - Admin approuve (approveByAdmin) final
     - Si approuvée → EtapeCourante = "Employe", Statut = "Approuvee"
     - Notification auto employé + création budget allocation

MÉTHODES CLÉS:
  ✓ getByEtape(etape)          → Toutes aprobations étape
  ✓ getByStatut(statut)        → Filtrer par statut
  ✓ getById(id)                → Détail approbation
  
  ✓ approveByManager(id, data)
  ✓ rejectByManager(id, data)
  
  ✓ approveByRH(id, data)
  ✓ rejectByRH(id, data)
  
  ✓ approveByAdmin(id, data)
  ✓ rejectByAdmin(id, data)
  
  ✓ UTILISATEURS:
    - Employé: voir ses approbations (consult only)
    - Manager: getByEtape('Manager') + approve/reject
    - RH: getByEtape('RH') + approve/reject + modifier budget
    - Admin: getByEtape('Admin') + approve/reject + all stats

DÉPENDANCES:
  → BudgetService (validation allocation)
  → EmployeService (données demandeur)
  → PowerAutomateIntegrationService (Notifications email)
  → AuditService (Traçabilité complète)
```

---

## 🔄 FLUX COMPLET FONCTIONNEL

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                  SCÉNARIO: De la Demande au Certificat                      │
└─────────────────────────────────────────────────────────────────────────────┘

JOUR 1: DEMANDE & APPROBATIONS
┌──────────────────────────────────────────────────────────────┐
│ 1. EMPLOYÉ crée demande formation                            │
│    - Classe: EmployeService.getById(employeId)              │
│    - Crée: DemandeFormation + IApprobation                  │
│    - IApprobation.EtapeCourante = "Manager"                 │
│                                                              │
│ 2. MANAGER reçoit notification                               │
│    - ApprobationService.getByEtape('Manager')               │
│    - Consulte budget dept:                                  │
│      BudgetService.getBudgetByDepartmentName(deptName)      │
│    - Action: APPROUVE ou REJETTE                            │
│      approveByManager() → EtapeCourante = "RH"              │
│      rejectByManager() → Statut = "Rejetee", fin            │
│                                                              │
│ 3. RH reçoit notification                                    │
│    - ApprobationService.getByEtape('RH')                    │
│    - Ajuste BudgetApprouve si besoin                        │
│    - Vérifie: BudgetService.checkConstraints()              │
│    - Action: APPROUVE → EtapeCourante = "Admin"             │
│    - Ou REJETTE → Statut = "Rejetee"                        │
│                                                              │
│ 4. ADMIN valide au niveau légal/stratégique                  │
│    - ApprobationService.getByEtape('Admin')                 │
│    - Consult logs: AuditService.getLogsByEntity()           │
│    - Action: APPROUVE → Statut = "Approuvee"                │
│    - Allocation budget créée                                │
│    - NOTIFICATION automatique: Employé + RH                 │
└──────────────────────────────────────────────────────────────┘

JOUR 2-30: CRÉATION SESSION (RH)
┌──────────────────────────────────────────────────────────────┐
│ 5. RH CRÉE SESSION                                           │
│    - SessionService.createSession({                          │
│        FormationId: approvedFormationId,                     │
│        DateDebut: "2026-05-01",                              │
│        PlacesMax: 20                                         │
│      })                                                      │
│    - Système appelle:                                        │
│      BudgetService.checkConstraints() → Vérifie budget OK   │
│      FormationService.getById() → Valide formation          │
│    - Session créée, ISession.Statut = "Planifiee"           │
│                                                              │
│ 6. RH PUBLIE CALENDRIER                                     │
│    - SessionService.publishCalendar()                        │
│    - Disponible: Tous employés + iCal + Email              │
│                                                              │
│ 7. EMPLOYÉ S'INSCRIT                                        │
│    - SessionService.addParticipant(sessionId, employeId)    │
│    - Confirmation email auto                                │
│    - ISession.Participants += employeId                     │
│                                                              │
│ 8. RH CONFIRME PARTICIPANTS                                 │
│    - SessionService.getSessionById(sessionId)               │
│    - Vérifie liste finale (capacité OK)                     │
│    - Prépare documentation                                  │
└──────────────────────────────────────────────────────────────┘

JOUR 31+: EXÉCUTION SESSION
┌──────────────────────────────────────────────────────────────┐
│ 9. FORMATEUR DISPENSE SESSION                                │
│    - Sessions s'exécutent (dates DateDebut à DateFin)       │
│    - ISession.Statut = "En_Cours"                           │
│                                                              │
│ 10. RH ENREGISTRE PRÉSENCE (fin session)                     │
│     - SessionService.recordAttendance({                      │
│         sessionId: sessionId,                                │
│         attendances: [                                       │
│           { employeId: 1, status: "Present", duration: 16h }│
│           { employeId: 2, status: "Absent", justif: "..." } │
│         ]                                                    │
│       })                                                     │
│     - Critères vérifiés: Présence >= 80%                    │
│     - SYSTÈME TRIGGER AUTOMATIQUEMENT:                      │
│       CertificatService.generateCertificate(sessionId)      │
│       → Pour chaque participant: Présence >= 80%            │
│       → ICertificat créé                                    │
│       → Statut: "En_Attente_Validation"                     │
│                                                              │
│ 11. RH ÉVALUE SESSION                                       │
│     - SessionService.evaluateSession({                      │
│         id: sessionId,                                      │
│         note: 4,                                            │
│         feedback: "Formation très complète"                 │
│       })                                                    │
│     - Score sauvegardé dans certificats                    │
└──────────────────────────────────────────────────────────────┘

JOUR 32: CERTIFICATION
┌──────────────────────────────────────────────────────────────┐
│ 12. RH VALIDE CERTIFICATS (manuellement)                    │
│     - CertificatService.getCertificates({                   │
│         status: "En_Attente_Validation"                     │
│       })                                                    │
│     - Pour chaque certificat:                               │
│       CertificatService.validateCertificate(certId, rhId)   │
│       → ICertificat.Verifie = true                          │
│       → Signature numérique RH                              │
│       → Statut: "Approuve"                                  │
│       → TRIGGER: Distribution auto                          │
│                                                              │
│ 13. RH DISTRIBUE CERTIFICATS                                │
│     - CertificatService.distributeCertificate(certId)       │
│     - Canaux: Email + Portail employé + PDF                 │
│     - NOTIFICATION auto: Employé reçoit certificat          │
│                                                              │
│ 14. EMPLOYÉ CONSULTE CERTIFICAT                             │
│     - CertificatService.getCertificatesByEmploye(empId)     │
│     - Affichage: Titre, Formation, Date, Note, Compétences │
│     - Télécharge: LienCertificat (PDF signé)                │
│     - Partage: Vers LinkedIn, Email, etc.                   │
│                                                              │
│ 15. MISE À JOUR BUDGET                                      │
│     - Dépense réelle enregistrée:                           │
│       IBudget.Spent += (Coût formation * Participants)      │
│     - IBudget.Forecast actualisé                            │
│     - Alerte si IBudget.Spent >= IBudget.AlertThreshold     │
└──────────────────────────────────────────────────────────────┘

POST-FORMATION: ARCHIVAGE (ADMIN)
┌──────────────────────────────────────────────────────────────┐
│ 16. ADMIN ARCHIVE DONNÉES                                    │
│     - SessionService.archiveSession(sessionId)               │
│     - CertificatService.archiveCertificate(certId)           │
│     - Conservation: 5+ ans conformément légal                │
│     - AuditService.exportTrail() pour compliance            │
└──────────────────────────────────────────────────────────────┘
```

---

## 📊 MATRICE COMPLÈTE FONCTIONNALITÉS

| Service | Employé | Manager | RH | Admin |
|---------|---------|---------|----|----|
| **BudgetService** | | | | |
| getAllBudgets() | ✓ | ✓ | ✓ | ✓ |
| getBudgetById() | ✓ | ✓ | ✓ | ✓ |
| getBudgetByDepartmentName() | - | ✓ | ✓ | ✓ |
| **updateBudget()** | - | - | ✓ | ✓ |
| **BudgetManagementService** | | | | |
| **checkConstraints()** | - | - | ✓ | ✓ |
| **generateReport()** | - | - | ✓ | ✓ |
| **analyzeROI()** | - | - | ✓ | ✓ |
| **SessionService** | | | | |
| getAllSessions() | ✓ | ✓ | ✓ | ✓ |
| getSessionById() | ✓ | ✓ | ✓ | ✓ |
| getSessionsByEmploye() | ✓ | ✓ | ✓ | ✓ |
| **createSession()** | - | - | ✓ | ✓ |
| **updateSession()** | - | - | ✓ | ✓ |
| **addParticipant()** | ✓ | - | ✓ | ✓ |
| **recordAttendance()** | - | - | ✓ | ✓ |
| **evaluateSession()** | - | - | ✓ | ✓ |
| **publishCalendar()** | - | - | ✓ | ✓ |
| **CertificatService** | | | | |
| getCertificatesByEmploye() | ✓ | - | ✓ | ✓ |
| getCertificates() | - | - | ✓ | ✓ |
| **generateCertificate()** | - | - | ✓(auto) | ✓ |
| **validateCertificate()** | - | - | ✓ | ✓ |
| **distributeCertificate()** | - | - | ✓ | ✓ |
| **modifyCertificate()** | - | - | - | ✓ |
| **ApprobationService** | | | | |
| getByEtape() | - | ✓ | ✓ | ✓ |
| **approveByManager()** | - | ✓ | - | - |
| **approveByRH()** | - | - | ✓ | - |
| **approveByAdmin()** | - | - | - | ✓ |
| **AuditService** | | | | |
| getAllLogs() | - | - | - | ✓ |
| getLogsByEntity() | - | - | - | ✓ |
| **exportTrail()** | - | - | - | ✓ |

**Légende**:
- ✓ = Accès complet
- ✓(auto) = Automatique, peut être supervisé
- \- = Aucun accès

---

## 🎯 RÉSUMÉ ARCHITECTURE

**3 niveaux d'interaction**:

1. **NIVEAU EMPLOYÉ** (Consommateur)
   - Consulte: Budget, Sessions, Certificats
   - Agit: S'inscrit, Télécharge

2. **NIVEAU MANAGER** (Superviseur)
   - Approuve: Demandes formations
   - Consulte: Budget équipe, Attendance

3. **NIVEAU RH** (Gestionnaire Complet)
   - Gère: Budget, Sessions, Participants, Présence, Certificats
   - Valide: Certificats, Approbations
   - Génère: Rapports, ROI

4. **NIVEAU ADMIN** (Super-utilisateur)
   - Supervise: Toutes opérations
   - Archive: Sessions, Certificats
   - Auditent: Logs complets

---

**Créé par**: Système d'Analyse SkillFlow  
**Version**: 1.0  
**Date**: 21 Avril 2026