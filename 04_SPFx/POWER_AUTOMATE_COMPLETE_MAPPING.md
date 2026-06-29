# 📊 TOUS LES WORKFLOWS POWER AUTOMATE - COMPARAISON & MAPPING

**Document**: Référence pour tous les 17 workflows du projet  
**Date**: April 19, 2026  
**Total**: 17 workflows (120+ actions)

---

## 🎯 LES 17 WORKFLOWS

### **MODULE 1: FORMATION (4 workflows)**

| Workflow | Trigger | Input | Output | Time | Actions |
|----------|---------|-------|--------|------|---------|
| **PA1** FormationRequest_Submit | HTTP (React) | employeeId, formationId, motif | Create Demande_Formation + Email employee | 15 min | 3 |
| **PA2** FormationRequest_ManagerReview | When modified (Demandes) | ManagerApprobation | Update status + Email RH (if approved) | 15 min | 4 |
| **PA3** FormationRequest_RHApproval | When modified (Demandes) | RHApprobation | Update status + Create Session + Emails | 15 min | 4 |
| **PA4** FormationRequest_Notifications | HTTP (from all) | workflowType + data | Send email (dynamic template) | 10 min | 2 |

### **MODULE 2: CATALOGUE (3 workflows)**

| Workflow | Trigger | Input | Output | Time | Actions |
|----------|---------|-------|--------|------|---------|
| **PA5** CatalogueProposal_Submit | HTTP (React) | managerId, titre, description, etc. | Create Propositions_Catalogue + Email manager/RH | 15 min | 3 |
| **PA6** CatalogueProposal_RHReview | When modified (Propositions) | RHReview (Y/N) | Update status + Trigger PA7 (if approved) | 15 min | 4 |
| **PA7** CatalogueProposal_AddToCatalog | HTTP (PA6) | propositionData | Create Catalogue_Formations + Email all | 15 min | 4 |

### **MODULE 3: SESSIONS + GAMIFICATION (6 workflows - OPTION 1+3)**

| Workflow | Trigger | Input | Output | Time | Actions |
|----------|---------|-------|--------|------|---------|
| **W1b** SessionProposal | When created (Sessions) | Admin creates with Status=Proposée | Email formateur + Teams notification | 15 min | 4 |
| **W2** SessionAccepted | When modified (Sessions) | RequestStatus=accepted | Email (3x) + Calendar + Teams | 25 min | 7 |
| **W2b** SessionRejected | When modified (Sessions) | RequestStatus=rejected | AdminTask + Email (2x) + Teams | 20 min | 7 |
| **W3** SessionCompleted | When modified (Sessions) | Status=Terminée | FormatorRewards + Email (2x) + Teams | 30 min | 8 |
| **W4** BadgeUnlocked | HTTP (FormatorBadgeService) | formateurId, badgeType | Create FormatorBadges + Email + Teams | 15 min | 3 |
| **W5** BudgetReward | Recurrence (Monday 08:00) | None (scheduled) | Query FormatorRewards + Email budget recap | 25 min | 5 |

### **MODULE 4: APPROVALS (2 workflows)**

| Workflow | Trigger | Input | Output | Time | Actions |
|----------|---------|-------|--------|------|---------|
| **PA8** BudgetApproval_Review | When created (BudgetRequests) | Amount, Purpose, Manager | Email approver (threshold-based) | 15 min | 4 |
| **PA9** FinalApprovals_Process | When created (FinalApprovals) | ItemType (Formation/Session/Catalogue) | Update items + Email admin | 15 min | 4 |

### **MODULE 5: ANALYTICS (2 workflows)**

| Workflow | Trigger | Input | Output | Time | Actions |
|----------|---------|-------|--------|------|---------|
| **PA10** Analytics_WeeklyReport | Recurrence (Monday 09:00) | None (scheduled) | Email report + Power BI update | 20 min | 5 |
| **PA11** Analytics_Dashboard | When modified (any list) | ItemID, MetricType | Power BI update + Alert emails | 15 min | 5 |

---

## 🔄 WORKFLOW INTERDEPENDENCIES

```
PA1: FormationRequest_Submit
  ├─→ Creates: Demandes_Formation
  └─→ Calls: PA4 (Notify manager)

PA2: FormationRequest_ManagerReview
  ├─→ Modified: Demandes_Formation
  ├─→ Calls: PA4 (Notify RH if approved)
  └─→ Triggers: PA3

PA3: FormationRequest_RHApproval
  ├─→ Modified: Demandes_Formation
  ├─→ Creates: Session item (if training)
  └─→ Calls: PA4 (Final notification)

PA4: FormationRequest_Notifications
  ├─→ Called by: PA1, PA2, PA3, W1b, W2, W2b, W3, W4, W5, PA6, PA7, PA8, PA9, PA10
  └─→ Sends: Dynamic emails based on type

PA5: CatalogueProposal_Submit
  ├─→ Creates: Propositions_Catalogue
  └─→ Calls: PA4 (Notify RH)

PA6: CatalogueProposal_RHReview
  ├─→ Modified: Propositions_Catalogue
  ├─→ Calls: PA7 (if approved)
  └─→ Calls: PA4 (Notify manager)

PA7: CatalogueProposal_AddToCatalog
  ├─→ Creates: Catalogue_Formations
  └─→ Calls: PA4 (Notify all stakeholders)

W1b: SessionProposal
  ├─→ Creates: Sessions (Status=Proposée)
  ├─→ Calls: PA4 (Notify formateur)
  └─→ Triggers: W2 or W2b

W2: SessionAccepted
  ├─→ Modified: Sessions (Status→Programmée)
  ├─→ Calls: PA4 (Confirm to formateur)
  └─→ Triggers: W3 (eventually)

W2b: SessionRejected
  ├─→ Modified: Sessions (Status→Refusée)
  ├─→ Creates: AdminTask
  └─→ Calls: PA4 (Notify admin)

W3: SessionCompleted
  ├─→ Modified: Sessions (Status→Terminée)
  ├─→ Creates: FormatorRewards
  ├─→ Calls: W4 (Check badges)
  └─→ Calls: PA4 (Reward email)

W4: BadgeUnlocked
  ├─→ Called by: FormatorBadgeService (code)
  ├─→ Creates: FormatorBadges
  └─→ Calls: PA4 (Celebrate badge)

W5: BudgetReward
  ├─→ Scheduled: Every Monday
  ├─→ Queries: FormatorRewards
  ├─→ Calls: PA4 (Budget recap)
  └─→ Triggers: PA11 (Dashboard update)

PA8: BudgetApproval_Review
  ├─→ Creates: BudgetRequests (processing)
  ├─→ Calls: PA4 (Notify approver)
  └─→ Triggers: PA9 (if amount > threshold)

PA9: FinalApprovals_Process
  ├─→ Processes: All pending approvals
  ├─→ Updates: Multiple list items
  └─→ Calls: PA4 (Final notification)

PA10: Analytics_WeeklyReport
  ├─→ Scheduled: Every Monday 09:00
  ├─→ Queries: All lists (Demandes, Sessions, Rewards, etc.)
  ├─→ Calls: PA11 (Update dashboard)
  └─→ Calls: PA4 (Send report email)

PA11: Analytics_Dashboard
  ├─→ Triggered by: Any list modification
  ├─→ Updates: Power BI dataset
  ├─→ Calls: PA4 (Alert emails if thresholds crossed)
  └─→ Provides: Real-time dashboard data
```

---

## 📋 USER JOURNEYS & WORKFLOWS

### **EMPLOYEE JOURNEY**

```
Step 1: Employee submits formation request
  ↓ PA1 (FormationRequest_Submit)
  └─→ Creates Demandes_Formation
  └─→ Calls PA4 (Notify manager)

Step 2: Manager reviews
  ↓ PA2 (FormationRequest_ManagerReview)
  ├─→ Approves? → Calls PA4 (Approved email)
  └─→ Rejects? → Calls PA4 (Rejected email)

Step 3 (If approved by manager): RH final review
  ↓ PA3 (FormationRequest_RHApproval)
  ├─→ Approves? → Creates Session + Calls PA4
  └─→ Rejects? → Calls PA4 (Rejected email)

Step 4 (If approved by RH): Enroll in session
  ↓ W1b (SessionProposal) [if training is session-based]
  ├─→ Notifies formateur
  └─→ Waits for formateur acceptance

TOTAL WORKFLOWS INVOLVED: PA1, PA2, PA3, PA4, W1b
```

### **MANAGER JOURNEY**

```
Path A: Review employee requests
  Step 1: Receives notification
    ↓ PA4 (From PA1)
  
  Step 2: Reviews and approves/rejects
    ↓ PA2 (FormationRequest_ManagerReview)
    └─→ Updates status
    └─→ Calls PA4 (Notification)

  Step 3: May go to RH for final approval
    ↓ PA3 (If amount > threshold)
    ↓ PA4 (Notification)

Path B: Propose new training to catalog
  Step 1: Submit proposal
    ↓ PA5 (CatalogueProposal_Submit)
    └─→ Creates Propositions_Catalogue
    └─→ Calls PA4 (Notify RH)

  Step 2: Receive approval notification
    ↓ PA4 (From PA6)

TOTAL WORKFLOWS INVOLVED: PA1, PA2, PA3, PA4, PA5, PA6
```

### **RH JOURNEY**

```
Path A: Review formation requests
  Step 1: Receives notification
    ↓ PA4 (From PA2)
  
  Step 2: Final approval/rejection
    ↓ PA3 (FormationRequest_RHApproval)
    ├─→ Approves → Creates Session + Calls PA4
    └─→ Rejects → Calls PA4

Path B: Review catalogue proposals
  Step 1: Receives notification
    ↓ PA4 (From PA5)
  
  Step 2: Review and approve/reject
    ↓ PA6 (CatalogueProposal_RHReview)
    ├─→ Approves → Triggers PA7
    └─→ Rejects → Calls PA4

  Step 3: If approved, add to catalog
    ↓ PA7 (CatalogueProposal_AddToCatalog)
    └─→ Creates Catalogue_Formations
    └─→ Calls PA4 (Notify all)

Path C: Budget approvals
  Step 1: Receives budget request
    ↓ PA8 (BudgetApproval_Review)
    └─→ Calls PA4 (Approval email)

  Step 2: Final sign-off
    ↓ PA9 (FinalApprovals_Process)
    └─→ Calls PA4 (Confirmation)

Path D: Analytics & Reports
  Step 1: Receives weekly report
    ↓ PA10 (Analytics_WeeklyReport - Monday 09:00)
    └─→ Calls PA4 (Email report)

TOTAL WORKFLOWS INVOLVED: PA1-11
```

### **FORMATEUR JOURNEY**

```
Step 1: Receives session proposal
  ↓ W1b (SessionProposal)
  └─→ Email notification
  └─→ Calls PA4

Step 2a: Accepts session
  ↓ W2 (SessionAccepted)
  ├─→ Updates Sessions status → Programmée
  ├─→ Email confirmation + Calendar invite
  └─→ Calls PA4

Step 2b: Rejects session
  ↓ W2b (SessionRejected)
  ├─→ Updates Sessions status → Refusée
  ├─→ Creates AdminTask for reassignment
  └─→ Calls PA4

Step 3: Session occurs and completes
  ↓ W3 (SessionCompleted)
  ├─→ Calculates reward
  ├─→ Creates FormatorRewards item
  ├─→ Email with reward amount
  ├─→ Triggers W4 (Badge check)
  └─→ Calls PA4

Step 4 (Potential): Badge unlocked
  ↓ W4 (BadgeUnlocked)
  ├─→ Creates FormatorBadges
  ├─→ Email notification
  └─→ Calls PA4

Step 5: Weekly budget recap
  ↓ W5 (BudgetReward - Monday 08:00)
  ├─→ Queries FormatorRewards
  ├─→ Sends budget summary
  └─→ Calls PA4

TOTAL WORKFLOWS INVOLVED: W1b, W2, W2b, W3, W4, W5, PA4
```

### **ADMIN JOURNEY**

```
Step 1: Create session for formateur
  ↓ W1b (SessionProposal)
  ├─→ Creates Sessions item
  ├─→ Email to formateur
  └─→ Calls PA4

Step 2: Monitor acceptance/rejection
  ↓ W2 or W2b (Formateur decision)
  ├─→ W2: Accepted → Confirmation flow
  └─→ W2b: Rejected → Admin task created for reassignment

Step 3: Mark session as complete
  ↓ W3 (SessionCompleted)
  ├─→ Triggers reward calculation
  ├─→ Creates FormatorRewards
  └─→ Triggers W4 (Badge check)

Step 4: Review analytics
  ↓ PA11 (Analytics_Dashboard - Real-time)
  └─→ Power BI dashboard updated

Step 5: Final approvals
  ↓ PA9 (FinalApprovals_Process)
  └─→ Consolidates all pending approvals

TOTAL WORKFLOWS INVOLVED: W1b, W2, W2b, W3, W4, W5, PA9, PA11
```

---

## 🗂️ DATA FLOW ACROSS WORKFLOWS

```
Entry Points:

HTTP Triggers (React components):
  ├─ PA1 ← Employee submits request
  ├─ PA5 ← Manager proposes training
  ├─ W4  ← Code triggers badge
  ├─ PA8 ← Budget request submitted
  └─ PA9 ← Final approval initiated

SharePoint Item Triggers:
  ├─ PA2 ← Demandes_Formation modified (manager review)
  ├─ PA3 ← Demandes_Formation modified (RH final)
  ├─ PA6 ← Propositions_Catalogue modified (RH review)
  ├─ W2  ← Sessions modified (acceptance)
  ├─ W2b ← Sessions modified (rejection)
  ├─ W3  ← Sessions modified (completion)
  ├─ PA11 ← Any list modified (analytics)
  └─ PA8 ← BudgetRequests created (budget approval)

Scheduled Triggers:
  ├─ PA10 ← Monday 09:00 (Weekly report)
  └─ W5  ← Monday 08:00 (Budget recap)

Internal Triggers (Workflow → Workflow):
  ├─ PA1  → PA4 (notification)
  ├─ PA2  → PA4 (notification)
  ├─ PA2  → PA3 (next stage)
  ├─ PA3  → PA4 (notification)
  ├─ PA5  → PA4 (notification)
  ├─ PA6  → PA7 (add to catalog)
  ├─ PA6  → PA4 (notification)
  ├─ PA7  → PA4 (notification)
  ├─ W1b  → PA4 (notification)
  ├─ W2   → PA4 (confirmation)
  ├─ W2b  → PA4 (rejection notice)
  ├─ W3   → W4  (badge check)
  ├─ W3   → PA4 (reward notification)
  ├─ W4   → PA4 (badge celebration)
  ├─ W5   → PA4 (budget recap)
  ├─ W5   → PA11 (dashboard update)
  ├─ PA8  → PA4 (approver notification)
  ├─ PA8  → PA9 (high-value routing)
  ├─ PA9  → PA4 (final confirmation)
  ├─ PA10 → PA4 (report email)
  ├─ PA10 → PA11 (dashboard update)
  └─ PA11 → PA4 (alert emails)

Output Types:
  ├─ Email (PA4 - shared notification hub)
  ├─ SharePoint item creation/update
  ├─ Power BI dataset update (PA10, PA11)
  ├─ Teams notifications (W1b-W5, PA4)
  ├─ Calendar events (W2)
  ├─ Admin tasks (W2b)
  └─ Logs (all workflows)
```

---

## 🎯 MASTER CHECKLIST

### Phase 1: Formation Module (Days 1-2)
```
☐ Create PA1 (FormationRequest_Submit)
☐ Create PA2 (FormationRequest_ManagerReview)
☐ Create PA3 (FormationRequest_RHApproval)
☐ Create PA4 (FormationRequest_Notifications)
☐ Test PA1→PA2→PA3→PA4 flow
☐ Verify email templates
☐ Verify data in Demandes_Formation
☐ Verify manager approval process
```

### Phase 2: Catalogue Module (Days 3)
```
☐ Create PA5 (CatalogueProposal_Submit)
☐ Create PA6 (CatalogueProposal_RHReview)
☐ Create PA7 (CatalogueProposal_AddToCatalog)
☐ Test PA5→PA6→PA7 flow
☐ Verify Propositions_Catalogue creation
☐ Verify Catalogue_Formations creation
☐ Verify all stakeholder emails
```

### Phase 3: Sessions Module (Days 4)
```
☐ Create W1b (SessionProposal)
☐ Create W2 (SessionAccepted)
☐ Create W2b (SessionRejected)
☐ Create W3 (SessionCompleted)
☐ Create W4 (BadgeUnlocked)
☐ Create W5 (BudgetReward)
☐ Test complete flow: W1b→W2→W3→W4→W5
☐ Verify rewards calculated correctly
☐ Verify badges unlocked properly
```

### Phase 4: Approvals + Analytics (Days 5)
```
☐ Create PA8 (BudgetApproval_Review)
☐ Create PA9 (FinalApprovals_Process)
☐ Create PA10 (Analytics_WeeklyReport)
☐ Create PA11 (Analytics_Dashboard)
☐ Test PA8→PA9 flow
☐ Test PA10→PA11 flow
☐ Verify Power BI integration
☐ Verify alert emails
```

### Phase 5: Integration Testing (Days 6-7)
```
☐ Employee submits request → All emails received ✓
☐ Manager approves → RH receives notification ✓
☐ RH approves → Session created ✓
☐ Session proposed → Formateur receives email ✓
☐ Formateur accepts → Calendar created ✓
☐ Session completes → Reward calculated ✓
☐ Badge unlocked → Email sent ✓
☐ Monday: Weekly report sent ✓
☐ Monday: Budget recap sent ✓
☐ Dashboard updated in real-time ✓
```

---

**Total Workflows**: 17  
**Total Actions**: 120+  
**Implementation Time**: 20-25 hours  
**Go-Live**: Ready after all testing passes

Next: Start with [POWER_AUTOMATE_STEP_BY_STEP.md](POWER_AUTOMATE_STEP_BY_STEP.md) for detailed creation guide
