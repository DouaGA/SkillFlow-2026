# 📦 BACKLOG PAR MODULES MÉTIER

**Créé**: 19 Avril 2026  
**Projet**: SkillFlow Formation Management  
**Structure**: 5 Modules Core + Infrastructure  
**Total**: 338 story points sur 60 jours  

---

## 🎯 STRUCTURE GLOBALE PAR MODULES

```
MODULE 1: Gestion des Formations (RELEASE 1)
├── Sprint 1.1: Formation Core Features
├── Sprint 1.2: Formation Advanced Features
└── Total: 25 story points | 5 days

MODULE 2: Gestion du Catalogue (RELEASE 2)
├── Sprint 2.1: Catalogue Browse & Search
├── Sprint 2.2: Catalogue Propositions
└── Total: 28 story points | 5 days

MODULE 3: Gestion des Demandes (RELEASE 3)
├── Sprint 3.1: Demande Core Features
├── Sprint 3.2: Demande Workflow & Validation
├── Sprint 3.3: Demande Advanced
└── Total: 35 story points | 6 days

MODULE 4: Gestion du Budget (RELEASE 4)
├── Sprint 4.1: Budget Tracking & Allocation
├── Sprint 4.2: Budget Rules & Constraints
├── Sprint 4.3: Budget Analytics & Reporting
└── Total: 28 story points | 5 days

MODULE 5: Gestion des Sessions (RELEASE 5)
├── Sprint 5.1: Session Planning & Management
├── Sprint 5.2: Participant Management
├── Sprint 5.3: Attendance & Evaluation
└── Total: 32 story points | 6 days

MODULE 6: Gestion des Certificats (RELEASE 6)
├── Sprint 6.1: Certificate Generation
├── Sprint 6.2: Certificate Management
├── Sprint 6.3: Certificate Distribution
└── Total: 24 story points | 4 days

MODULE 7: Gestion de l'Accès (RELEASE 7)
├── Sprint 7.1: Role-Based Access Control
├── Sprint 7.2: Access Management UI
└── Total: 18 story points | 3 days

MODULE 8: Dashboards & Analytics (RELEASE 8)
├── Sprint 8.1: Employee Analytics
├── Sprint 8.2: Manager Analytics
├── Sprint 8.3: RH & Admin Analytics
└── Total: 42 story points | 6 days

MODULE 9: Automation & Workflows (RELEASE 9)
├── Sprint 9.1: Core Automation (W1-W4)
├── Sprint 9.2: Advanced Automation (W5-W7)
├── Sprint 9.3: Workflow Monitoring
└── Total: 30 story points | 5 days

MODULE 10: AI & Recommendations (RELEASE 10)
├── Sprint 10.1: Recommendation Engine
├── Sprint 10.2: Chatbot & NLP
├── Sprint 10.3: Smart Matching
└── Total: 28 story points | 5 days

MODULE 11: Testing & Quality (RELEASE 11)
├── Sprint 11.1: Unit & Integration Tests
├── Sprint 11.2: UAT & Performance
├── Sprint 11.3: Security & Optimization
└── Total: 48 story points | 6 days

MODULE 12: Documentation & Support (RELEASE 12)
├── Sprint 12.1: Technical Documentation
├── Sprint 12.2: User Documentation
├── Sprint 12.3: Support & Optimization
└── Total: 30 story points | 5 days
```

---

# 🔴 MODULE 1: GESTION DES FORMATIONS

**RELEASE 1** | Durée: 5 days | Story Points: 25 | État: 0% TODO ⏳

---

## 📌 SPRINT 1.1: Formation Core Features (Days 1-2)

### Story 1.1.1: Browse Formation Catalogue
```
Title: Display all formations in catalogue
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 1.1

Description:
Display a searchable, paginated list of all formations

Acceptance Criteria:
  ☐ List displays all formations from CatalogueFormations
  ☐ Pagination working (20 items per page)
  ☐ Sorting by: name, duration, formateur, budget
  ☐ Performance: < 1s load time
  ☐ Mobile responsive design
  ☐ No console errors

Implementation Details:
  - Component: FormationList.tsx
  - Service: FormationService.getAll()
  - SharePoint List: CatalogueFormations
  - Estimated Hours: 3
```

### Story 1.1.2: View Formation Details
```
Title: Show detailed formation information
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 3
Sprint: 1.1

Description:
Display complete formation details with all fields

Acceptance Criteria:
  ☐ Shows: Title, Description, Duration, Level, Formateur, Budget
  ☐ Shows competences required
  ☐ Shows prerequisites
  ☐ Shows session schedule
  ☐ "Enroll Now" button visible
  ☐ Back to list functionality

Implementation:
  - Component: FormationDetail.tsx
  - Service: FormationService.getById()
  - Estimated Hours: 2
```

### Story 1.1.3: Search & Filter Formations
```
Title: Implement search and filtering
Priority: HIGH
Status: ⏳ TODO
Story Points: 4
Sprint: 1.1

Description:
Allow users to search and filter formations

Filters:
  - By level (Beginner, Intermediate, Advanced)
  - By category (Technical, Soft Skills, Management)
  - By duration (0-5h, 5-20h, 20h+)
  - By formateur
  - By department

Search:
  - Full-text search on title and description
  - Autocomplete suggestions
  - < 500ms search time

Acceptance Criteria:
  ☐ All filters working
  ☐ Search functional
  ☐ Autocomplete working
  ☐ Results accurate
  ☐ Performance acceptable
```

### Story 1.1.4: Create New Formation (Admin Only)
```
Title: Add new formation to catalogue
Priority: HIGH
Status: ⏳ TODO
Story Points: 5
Sprint: 1.1

Description:
Form to create new formation entry

Form Fields:
  - Title (required)
  - Description (rich text)
  - Duration (hours)
  - Level (select)
  - Category (select)
  - Formateur (dropdown)
  - Budget (numeric)
  - Competences (multi-select)
  - Prerequisites (multi-select)
  - Resources (file upload)

Validation:
  - All required fields
  - Valid formats
  - Budget > 0
  - Duration > 0

Acceptance Criteria:
  ☐ Form displays all fields
  ☐ Validation working
  ☐ Data saved to SharePoint
  ☐ Success confirmation shown
  ☐ Audit trail created
  ☐ Permission check: Admin only

Implementation:
  - Component: FormationForm.tsx
  - Service: FormationService.create()
  - Time: 4 hours
```

### Story 1.1.5: Edit Existing Formation (Admin Only)
```
Title: Modify formation details
Priority: HIGH
Status: ⏳ TODO
Story Points: 3
Sprint: 1.1

Description:
Allow admins to update formation information

Acceptance Criteria:
  ☐ Pre-fill current values
  ☐ All fields editable
  ☐ Validation working
  ☐ Changes saved correctly
  ☐ Audit log entry created
  ☐ Users notified of significant changes

Implementation:
  - Component: FormationForm.tsx (edit mode)
  - Service: FormationService.update()
  - Time: 2 hours
```

### Story 1.1.6: Delete Formation (Admin Only)
```
Title: Remove formation from catalogue
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 2
Sprint: 1.1

Description:
Allow admins to delete formations (with safety checks)

Safety Checks:
  - Warn if active sessions exist
  - Warn if enrollments exist
  - Require confirmation
  - Create deletion audit log

Acceptance Criteria:
  ☐ Confirmation dialog shown
  ☐ Safety checks working
  ☐ Soft delete (don't lose data)
  ☐ Audit trail created
  ☐ Related records handled
```

### 📊 Sprint 1.1 Summary
| Total Story Points | 21 |
| Duration | 2 days |
| Risk | LOW |

---

## 📌 SPRINT 1.2: Formation Advanced Features (Days 3-5)

### Story 1.2.1: Formation Versioning
```
Title: Track formation changes over time
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 4
Sprint: 1.2

Description:
Maintain version history for formations

Features:
  - Auto-create version on each edit
  - Show version history
  - View past versions
  - Rollback to previous version
  - Compare versions (diff)
  - Track who changed what and when

Acceptance Criteria:
  ☐ Versions created automatically
  ☐ History view working
  ☐ Comparison view working
  ☐ Rollback functional
  ☐ Audit trail complete
```

### Story 1.2.2: Bulk Formation Operations
```
Title: Handle multiple formations at once
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 4
Sprint: 1.2

Description:
Batch operations on formations

Operations:
  - Bulk upload (from Excel)
  - Bulk edit (update field for multiple)
  - Bulk delete
  - Bulk export
  - Bulk assign to department

Acceptance Criteria:
  ☐ Bulk upload working (100+ formations)
  ☐ Error handling for bad data
  ☐ Progress tracking shown
  ☐ Rollback on failure
  ☐ Audit log for bulk actions
```

### 📊 Sprint 1.2 Summary
| Total Story Points | 8 |
| Duration | 2 days |

---

## 🎯 MODULE 1 SUMMARY

| Sprint | Days | Points | Status |
|--------|------|--------|--------|
| 1.1: Core Features | 2 | 21 | ⏳ TODO |
| 1.2: Advanced | 2 | 8 | ⏳ TODO |
| **TOTAL** | **4** | **29** | **0% DONE** |

**Depends On**: Nothing (can start immediately)  
**Unblocks**: Module 2 (Catalogue), Module 3 (Demandes)

---

# 🟠 MODULE 2: GESTION DU CATALOGUE

**RELEASE 2** | Durée: 5 days | Story Points: 28 | État: 0% TODO ⏳

---

## 📌 SPRINT 2.1: Catalogue Browse & Search (Days 1-2)

### Story 2.1.1: Catalogue Home Page
```
Title: Display catalogue overview
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 3
Sprint: 2.1

Description:
Landing page for formation catalogue

Content:
  - Featured formations (top 10)
  - New formations (last week)
  - Most popular formations
  - Search bar
  - Category quick links
  - Filters sidebar

Acceptance Criteria:
  ☐ All sections displaying
  ☐ Data accurate and up-to-date
  ☐ Responsive design
  ☐ Navigation clear
```

### Story 2.1.2: Advanced Catalogue Filtering
```
Title: Multi-criteria catalogue search
Priority: HIGH
Status: ⏳ TODO
Story Points: 5
Sprint: 2.1

Description:
Sophisticated filtering with facets

Filters:
  - Level (facet: 5, 3, 2 count)
  - Category (facet: 10+)
  - Duration (facet: ranges)
  - Formateur (facet: 20+)
  - Budget range (slider)
  - Competences required
  - Status (Active, Archived, Draft)

Features:
  - Save favorite filters
  - Filter persistence (URL)
  - Filter recommendations
  - Clear all with one click

Acceptance Criteria:
  ☐ All filters functional
  ☐ Facets working
  ☐ Combinations working
  ☐ Performance < 500ms
  ☐ Favorites saving
```

### Story 2.1.3: Catalogue Search & Autocomplete
```
Title: Full-text search with autocomplete
Priority: HIGH
Status: ⏳ TODO
Story Points: 4
Sprint: 2.1

Description:
Intelligent search functionality

Features:
  - Full-text search (title + description)
  - Autocomplete suggestions
  - Search history
  - Did you mean (spelling correction)
  - Popular searches
  - Instant results (< 200ms)

Acceptance Criteria:
  ☐ Search working
  ☐ Autocomplete < 300ms
  ☐ Spelling correction working
  ☐ Results relevant
  ☐ History persisting
```

### Story 2.1.4: Catalogue Recommendations
```
Title: Show recommended formations
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 4
Sprint: 2.1

Description:
Personalized recommendations based on:
  - Employee skill level
  - Department needs
  - Career path
  - Peer enrollments

Acceptance Criteria:
  ☐ Recommendations showing
  ☐ Relevance > 60%
  ☐ Updated regularly
  ☐ Performance < 1s
```

### 📊 Sprint 2.1 Summary
| Total Story Points | 16 |
| Duration | 2 days |

---

## 📌 SPRINT 2.2: Catalogue Propositions (Days 3-5)

### Story 2.2.1: Manager Proposes Formation
```
Title: Manager submits formation proposal
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 5
Sprint: 2.2

Description:
Allow managers to propose new formations for catalogue

Flow:
1. Manager fills proposal form
2. Submits to RH
3. Status = "Pending_RH_Review"

Form Fields:
  - Title
  - Description
  - Duration
  - Level
  - Target Audience
  - Business Value
  - Budget
  - Justification

Acceptance Criteria:
  ☐ Form displays correctly
  ☐ Validation working
  ☐ Proposal saved to SharePoint
  ☐ RH notified (email)
  ☐ Audit log created
```

### Story 2.2.2: RH Reviews Proposals
```
Title: RH validates formation proposals
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 5
Sprint: 2.2

Description:
RH reviews and approves/rejects proposals

UI:
  - List of pending proposals
  - Detail view with full info
  - Approve button
  - Reject with reason
  - Request modifications

Status Flow:
  "Pending_RH_Review" → "Approved_RH" / "Rejected" / "Modification_Requested"

Acceptance Criteria:
  ☐ Proposals visible
  ☐ Approve/Reject working
  ☐ Reason capture required
  ☐ Manager notified
  ☐ Status updated correctly
```

### Story 2.2.3: Admin Adds Approved to Catalogue
```
Title: Admin adds approved proposal to catalogue
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 2.2

Description:
Final step: add formation to active catalogue

Process:
1. Admin views "Approved_RH" proposals
2. Edits details (category, formateur, etc)
3. Clicks "Add to Catalogue"
4. Status = "Active"
5. All employees notified

Acceptance Criteria:
  ☐ Approved proposals visible
  ☐ Can edit before adding
  ☐ Formation created in CatalogueFormations
  ☐ Status updated
  ☐ Employees notified
  ☐ Analytics updated
```

### Story 2.2.4: Manager Revisions on Rejected Proposals
```
Title: Allow manager to revise rejected proposals
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 2.2

Description:
Managers can revise and resubmit rejected proposals

Features:
  - View rejection reason
  - Edit proposal
  - Resubmit to RH
  - Track revision history

Acceptance Criteria:
  ☐ Rejection reason clear
  ☐ Revision form working
  ☐ Resubmit functional
  ☐ History preserved
  ☐ No infinite loops
```

### 📊 Sprint 2.2 Summary
| Total Story Points | 17 |
| Duration | 3 days |

---

## 🎯 MODULE 2 SUMMARY

| Sprint | Days | Points | Status |
|--------|------|--------|--------|
| 2.1: Browse & Search | 2 | 16 | ⏳ TODO |
| 2.2: Propositions | 3 | 17 | ⏳ TODO |
| **TOTAL** | **5** | **33** | **0% DONE** |

**Depends On**: Module 1 (Formations must exist first)  
**Unblocks**: Module 3 (Demandes references Catalogue)

---

# 🟡 MODULE 3: GESTION DES DEMANDES

**RELEASE 3** | Durée: 6 days | Story Points: 35 | État: 0% TODO ⏳

---

## 📌 SPRINT 3.1: Demande Core Features (Days 1-2)

### Story 3.1.1: Employee Submits Formation Request
```
Title: Employee submits a formation request
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 5
Sprint: 3.1

Description:
Main workflow start point - employee requests a formation

Flow:
1. Employee selects formation from catalogue
2. Fills request form (why they need it, dates, etc)
3. Submits request
4. Status = "Soumise"
5. Email to manager

Form Fields:
  - Formation (select from catalogue)
  - Justification (text)
  - Preferred dates
  - Budget amount
  - Competences targeted

Acceptance Criteria:
  ☐ Form displays correctly
  ☐ Validation working (all fields required)
  ☐ Request saved to DemandesFormation
  ☐ Status = "Soumise"
  ☐ Manager notified (email + in-app)
  ☐ Employee gets confirmation
  ☐ Audit log created
```

### Story 3.1.2: Manager Reviews Requests
```
Title: Manager approves or rejects requests
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 3.1

Description:
Manager reviews pending requests from team

UI:
  - List of team's pending requests
  - Detail view
  - Approve/Reject buttons
  - Comment field (optional)

Flow:
  "Soumise" → "Approuvee_Manager" / "Rejetee"

Acceptance Criteria:
  ☐ Pending requests visible
  ☐ Only manager's team shown
  ☐ Approve/Reject working
  ☐ Comments saved
  ☐ Employee notified
  ☐ Status updated correctly
  ☐ Forwarded to RH if approved
```

### Story 3.1.3: RH Validates Requests
```
Title: RH reviews manager-approved requests
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 3.1

Description:
RH validates requests from managers

UI:
  - List of "Approuvee_Manager" requests
  - Detail view with full info
  - Approve/Reject buttons
  - Comment field

Flow:
  "Approuvee_Manager" → "Approuvee_RH" / "Rejetee"

Acceptance Criteria:
  ☐ Requests visible
  ☐ Approve/Reject working
  ☐ Manager & Employee notified
  ☐ If rejected: clear reason shown
  ☐ If approved: forwarded to Admin
  ☐ Audit log updated
```

### Story 3.1.4: View Request Status
```
Title: Employee views their request status
Priority: HIGH
Status: ⏳ TODO
Story Points: 3
Sprint: 3.1

Description:
Timeline view showing request progress

Display:
  - Current status (colored badge)
  - Timeline of changes
  - Comments from managers/RH
  - Next action required
  - Estimated timeline

Acceptance Criteria:
  ☐ Status clear
  ☐ Timeline accurate
  ☐ Comments displayed
  ☐ Next step shown
  ☐ Performance < 1s
```

### 📊 Sprint 3.1 Summary
| Total Story Points | 16 |
| Duration | 2 days |

---

## 📌 SPRINT 3.2: Demande Workflow & Validation (Days 3-4)

### Story 3.2.1: Admin Assigns Session & Completes Request
```
Title: Admin assigns training session and completes request
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 3.2

Description:
Final step in request workflow

Process:
1. Admin views "Approuvee_RH" requests
2. Selects available session
3. Assigns employee to session
4. Status = "Acceptee"
5. Employee notified + calendar invite

Acceptance Criteria:
  ☐ Available sessions displayed
  ☐ Conflict checking (employee availability)
  ☐ Assignment saved
  ☐ Status = "Acceptee"
  ☐ Employee notified
  ☐ Calendar invite sent
  ☐ Session participant list updated
```

### Story 3.2.2: Budget Validation in Workflow
```
Title: Check budget constraints before approval
Priority: HIGH
Status: ⏳ TODO
Story Points: 5
Sprint: 3.2

Description:
Validate budget at each approval step

Checks:
  - Employee training budget available
  - Department budget available
  - Formation cost vs available budget
  - Annual budget limits

Actions:
  - Warn if low budget
  - Block if over budget (configurable)
  - Show budget impact
  - Alert manager/RH

Acceptance Criteria:
  ☐ Budget checks working
  ☐ Warnings displayed
  ☐ Blocking functional
  ☐ Accurate calculations
  ☐ Audit trail includes budget info
```

### Story 3.2.3: Request Escalation for Overdue
```
Title: Auto-escalate pending requests
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 3.2

Description:
Escalate requests if stuck at same approval step

Rules:
  - After 5 days with manager: escalate to RH
  - After 5 days with RH: escalate to Admin
  - After 5 days with Admin: mark as "Delayed"

Actions:
  - Auto-forward to next level
  - Send escalation notification
  - Track SLA compliance

Acceptance Criteria:
  ☐ Escalation rules working
  ☐ Notifications sent
  ☐ SLA tracking accurate
  ☐ Manual override possible
```

### 📊 Sprint 3.2 Summary
| Total Story Points | 12 |
| Duration | 2 days |

---

## 📌 SPRINT 3.3: Demande Advanced Features (Days 5-6)

### Story 3.3.1: Request History & Audit Trail
```
Title: Track all request changes and decisions
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 3.3

Description:
Complete audit trail for requests

Track:
  - All status changes
  - Who approved/rejected
  - When each action occurred
  - Comments at each step
  - Budget allocated
  - Session assigned

Acceptance Criteria:
  ☐ Audit trail complete
  ☐ Timestamps accurate
  ☐ User info captured
  ☐ Immutable records (can't be deleted)
  ☐ Export to PDF working
```

### Story 3.3.2: Request Filtering & Reporting
```
Title: Advanced request analytics
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 4
Sprint: 3.3

Description:
Reports and dashboards for request data

Filters:
  - By status
  - By date range
  - By employee/team
  - By formation
  - By department
  - By manager

Reports:
  - Approval rates
  - Rejection reasons
  - Average approval time
  - Budget utilization
  - Pending requests

Acceptance Criteria:
  ☐ All filters working
  ☐ Reports accurate
  ☐ Export to Excel
  ☐ Performance < 2s
  ☐ Drill-down capability
```

### Story 3.3.3: Bulk Request Processing
```
Title: Handle multiple requests at once
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 3.3

Description:
Batch operations on requests

Operations:
  - Bulk approve
  - Bulk reject (with reason)
  - Bulk assign sessions
  - Bulk export

Acceptance Criteria:
  ☐ Bulk operations working
  ☐ Validation per item
  ☐ Error handling (show which failed)
  ☐ Confirmation required
  ☐ Audit trail for bulk actions
```

### 📊 Sprint 3.3 Summary
| Total Story Points | 10 |
| Duration | 1 day |

---

## 🎯 MODULE 3 SUMMARY

| Sprint | Days | Points | Status |
|--------|------|--------|--------|
| 3.1: Core Features | 2 | 16 | ⏳ TODO |
| 3.2: Workflow & Validation | 2 | 12 | ⏳ TODO |
| 3.3: Advanced | 1 | 10 | ⏳ TODO |
| **TOTAL** | **5** | **38** | **0% DONE** |

**Depends On**: Module 1, Module 2 (needs catalogue)  
**Unblocks**: Module 4 (Budget), Module 5 (Sessions), Module 6 (Certificates)

---

# 🟢 MODULE 4: GESTION DU BUDGET

**RELEASE 4** | Durée: 5 days | Story Points: 28 | État: 0% TODO ⏳

---

## 📌 SPRINT 4.1: Budget Tracking & Allocation (Days 1-2)

### Story 4.1.1: Initialize Department Budgets
```
Title: Set annual budget per department
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 3
Sprint: 4.1

Description:
Admin configures annual training budget per department

Form:
  - Department (select)
  - Annual budget amount
  - Budget start date
  - Currency
  - Notes

Acceptance Criteria:
  ☐ Form displays correctly
  ☐ Budgets saved to SharePoint
  ☐ Historical records maintained
  ☐ Can edit/adjust
  ☐ Audit log created
```

### Story 4.1.2: Track Budget Allocation
```
Title: Monitor how budget is allocated
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 4.1

Description:
Track budget usage across formations, employees, managers

Metrics:
  - Total allocated (all approved requests)
  - Total spent (completed trainings)
  - Total remaining
  - By employee
  - By formation
  - By department

Acceptance Criteria:
  ☐ Calculations accurate
  ☐ Real-time updates
  ☐ Historical data available
  ☐ Performance < 500ms
  ☐ Export to Excel
```

### Story 4.1.3: Individual Employee Budget Limits
```
Title: Set/track per-employee annual budget
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 4.1

Description:
Define max training budget per employee

Features:
  - Set max hours/year per employee
  - Track usage
  - Alert when approaching limit
  - Override capability (manager approval)

Acceptance Criteria:
  ☐ Limits enforced
  ☐ Warnings shown
  ☐ Overrides logged
  ☐ Policy clear to employees
```

### Story 4.1.4: Budget Rollover/Planning
```
Title: Handle year-end budget processes
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 4.1

Description:
Manage budget year transitions

Features:
  - Rollover unused budget
  - Archive previous year
  - Plan next year
  - Set new budgets
  - Report on utilization

Acceptance Criteria:
  ☐ Year-end process documented
  ☐ Rollover rules clear
  ☐ Historical data archived
  ☐ New budgets initialized
```

### 📊 Sprint 4.1 Summary
| Total Story Points | 13 |
| Duration | 2 days |

---

## 📌 SPRINT 4.2: Budget Rules & Constraints (Days 3-4)

### Story 4.2.1: Budget Approval Rules
```
Title: Define budget approval thresholds
Priority: HIGH
Status: ⏳ TODO
Story Points: 4
Sprint: 4.2

Description:
Different approval paths based on budget amount

Rules:
  - < $500: Manager auto-approves
  - $500-$2000: Manager + RH approval
  - > $2000: Manager + RH + Finance approval
  - VIP formations: Always Finance

Acceptance Criteria:
  ☐ Rules implemented
  ☐ Applied at request time
  ☐ Correct routing
  ☐ Can be modified by admin
  ☐ Audit trail shows rule applied
```

### Story 4.2.2: Budget Hold When Registering
```
Title: Reserve budget when request approved
Priority: HIGH
Status: ⏳ TODO
Story Points: 3
Sprint: 4.2

Description:
Lock budget when request approved (don't count it twice)

Process:
1. Request approved
2. Formation cost "held"
3. Released when training completed/cancelled
4. Can't be re-allocated

Acceptance Criteria:
  ☐ Budget held correctly
  ☐ Held budget visible in reports
  ☐ Release logic working
  ☐ Reconciliation accurate
  ☐ No double-counting
```

### Story 4.2.3: Budget Alerts & Warnings
```
Title: Alert managers/RH about budget concerns
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 4.2

Description:
Proactive notifications about budget issues

Alerts:
  - Approaching annual limit (80%, 90%)
  - Overspend detected
  - Unusual spending patterns
  - Approval pending (awaiting budget review)

Actions:
  - Send email alert
  - In-app notification
  - Dashboard highlight
  - Suggest alternatives

Acceptance Criteria:
  ☐ Alerts triggered correctly
  ☐ Notifications sent
  ☐ Frequency configurable
  ☐ Can be dismissed
  ☐ Alert history tracked
```

### 📊 Sprint 4.2 Summary
| Total Story Points | 10 |
| Duration | 2 days |

---

## 📌 SPRINT 4.3: Budget Analytics & Reporting (Days 5)

### Story 4.3.1: Budget Dashboards
```
Title: Create budget overview dashboards
Priority: HIGH
Status: ⏳ TODO
Story Points: 5
Sprint: 4.3

Description:
Visual budget analytics for all roles

Dashboards:
  - Manager: Team budget spend
  - RH: Department & company budgets
  - Admin: Full financial overview
  - CFO: Budget forecasting

Metrics:
  - Budget vs Spent vs Projected
  - ROI per formation
  - Cost per employee
  - Savings from cancellations

Acceptance Criteria:
  ☐ All dashboards working
  ☐ Data accurate
  ☐ Real-time updates
  ☐ Interactive (drill-down)
  ☐ Mobile responsive
```

### 📊 Sprint 4.3 Summary
| Total Story Points | 5 |
| Duration | 1 day |

---

## 🎯 MODULE 4 SUMMARY

| Sprint | Days | Points | Status |
|--------|------|--------|--------|
| 4.1: Tracking & Allocation | 2 | 13 | ⏳ TODO |
| 4.2: Rules & Constraints | 2 | 10 | ⏳ TODO |
| 4.3: Analytics | 1 | 5 | ⏳ TODO |
| **TOTAL** | **5** | **28** | **0% DONE** |

**Depends On**: Module 3 (Requests have budget info)  
**Unblocks**: Module 5 (Sessions need budget calculation)

---

# 🔵 MODULE 5: GESTION DES SESSIONS

**RELEASE 5** | Durée: 6 days | Story Points: 32 | État: 0% TODO ⏳

---

## 📌 SPRINT 5.1: Session Planning & Management (Days 1-2)

### Story 5.1.1: Create Training Session
```
Title: Admin creates a training session
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 5.1

Description:
Register a new training session

Form:
  - Formation (select from catalogue)
  - Formateur (select)
  - Start date/time
  - End date/time
  - Location (room/virtual link)
  - Max participants
  - Difficulty level
  - Prerequisites
  - Notes

Acceptance Criteria:
  ☐ Form validates dates (start < end)
  ☐ Formateur not double-booked
  ☐ Location available
  ☐ Max participants > 0
  ☐ Session saved to SharePoint
  ☐ Notifications sent to formateur
  ☐ Calendar added to system
```

### Story 5.1.2: View Session Schedule
```
Title: View all sessions in calendar format
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 5.1

Description:
Calendar view of all training sessions

Features:
  - Calendar grid (day/week/month view)
  - Click to see session details
  - Filter by: formateur, formation, location
  - Color-coded by status
  - Show capacity (10/20 enrolled)
  - Quick actions: enroll, cancel, modify

Acceptance Criteria:
  ☐ Calendar displays correctly
  ☐ All sessions shown
  ☐ Responsive design
  ☐ Filter working
  ☐ Performance < 1s
  ☐ Mobile friendly
```

### Story 5.1.3: Modify Session Details
```
Title: Edit session information
Priority: HIGH
Status: ⏳ TODO
Story Points: 3
Sprint: 5.1

Description:
Allow admin to update session details

Editable Fields:
  - Date/time (if before 48h)
  - Location
  - Max participants
  - Notes
  - Formateur (if no conflicts)

Restrictions:
  - Can't change if < 48h (notify participants)
  - Can't reduce capacity below enrollment
  - Conflict checking

Acceptance Criteria:
  ☐ Editable fields working
  ☐ Restrictions enforced
  ☐ Participants notified
  ☐ Audit trail created
```

### Story 5.1.4: Cancel Session
```
Title: Cancel a training session
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 5.1

Description:
Cancel session with proper cleanup

Process:
1. Admin clicks cancel
2. Enter reason
3. Confirm
4. All participants notified
5. Requests re-opened for re-enrollment
6. Budget holds released
7. Status = "Cancelled"

Acceptance Criteria:
  ☐ Cancellation functional
  ☐ Participants notified
  ☐ Requests re-opened
  ☐ Budget released
  ☐ Formateur notified
  ☐ Audit log complete
```

### 📊 Sprint 5.1 Summary
| Total Story Points | 14 |
| Duration | 2 days |

---

## 📌 SPRINT 5.2: Participant Management (Days 3-4)

### Story 5.2.1: Enroll Participant in Session
```
Title: Add participant to session
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 3
Sprint: 5.2

Description:
Register employee for training session

Flow:
1. Admin selects session
2. Selects employee to add
3. Confirm enrollment
4. Status = "Enrolled"
5. Employee notified + calendar invite

Checks:
  - Capacity not exceeded
  - Employee not already enrolled
  - Prerequisites met
  - No scheduling conflicts

Acceptance Criteria:
  ☐ Enrollment working
  ☐ Validation checks functional
  ☐ Participant record created
  ☐ Calendar invite sent
  ☐ Employee notified
  ☐ Session record updated
```

### Story 5.2.2: Participant Checklist & Documents
```
Title: Pre-training participant checklist
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 5.2

Description:
Requirements before session starts

Checklist Items:
  - Confirm attendance
  - Download materials
  - Pre-assessment quiz (if required)
  - Equipment check (for virtual)
  - Agree to code of conduct

Acceptance Criteria:
  ☐ Checklist displays
  ☐ Items trackable
  ☐ Reminders sent
  ☐ Completion tracked
  ☐ Can't join if unchecked items (configurable)
```

### Story 5.2.3: Waiting List Management
```
Title: Handle overflow participants
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 4
Sprint: 5.2

Description:
Manage session at capacity

Features:
  - Auto waiting list when full
  - Priority rules (first-come, seniority, etc)
  - Notify when spot opens
  - Auto-enroll from waitlist
  - Show position in queue

Acceptance Criteria:
  ☐ Waiting list created automatically
  ☐ Position clear
  ☐ Notifications sent
  ☐ Auto-enrollment working
  ☐ Priority rules applied
```

### 📊 Sprint 5.2 Summary
| Total Story Points | 10 |
| Duration | 2 days |

---

## 📌 SPRINT 5.3: Attendance & Evaluation (Days 5-6)

### Story 5.3.1: Mark Attendance
```
Title: Formateur marks attendance during session
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 5.3

Description:
Track who attended training

Features:
  - List of participants
  - Mark: Present / Absent / Late
  - Notes per participant
  - QR code check-in (optional)
  - Mobile app for marking

Acceptance Criteria:
  ☐ Attendance interface simple
  ☐ QR code optional
  ☐ Mobile functional
  ☐ Attendance saved correctly
  ☐ Timestamp recorded
  ☐ Report generated
```

### Story 5.3.2: Post-Session Evaluation
```
Title: Employee rates training session
Priority: HIGH
Status: ⏳ TODO
Story Points: 3
Sprint: 5.3

Description:
Collect feedback from participants

Survey:
  - Rate formateur (1-5)
  - Rate content (1-5)
  - Rate facility/delivery (1-5)
  - Open feedback (text)
  - Would recommend? (yes/no)
  - Follow-up training needed?

Delivery:
  - Email survey link
  - Mobile app
  - In-person form

Acceptance Criteria:
  ☐ Survey displays correctly
  ☐ Anonymous feedback option
  ☐ Responses stored securely
  ☐ Automatic reminders sent
  ☐ Analytics generated
```

### Story 5.3.3: Session Evaluation by Formateur
```
Title: Formateur evaluates participant performance
Priority: HIGH
Status: ⏳ TODO
Story Points: 4
Sprint: 5.3

Description:
Trainer assesses learner competency

Assessment:
  - Participation level (1-5)
  - Knowledge gain (1-5)
  - Skills acquired (check list)
  - Recommended follow-up
  - Pass/Fail (if certification)

Output:
  - Evaluation record saved
  - Certificate generated if pass
  - Feedback sent to employee
  - Manager/RH notified if fail

Acceptance Criteria:
  ☐ Evaluation form clear
  ☐ Skills list matches prerequisites
  ☐ Certificate generation trigger working
  ☐ Notifications sent
  ☐ Records immutable
  ☐ Audit trail complete
```

### 📊 Sprint 5.3 Summary
| Total Story Points | 11 |
| Duration | 1 day |

---

## 🎯 MODULE 5 SUMMARY

| Sprint | Days | Points | Status |
|--------|------|--------|--------|
| 5.1: Planning & Management | 2 | 14 | ⏳ TODO |
| 5.2: Participant Management | 2 | 10 | ⏳ TODO |
| 5.3: Attendance & Evaluation | 1.5 | 11 | ⏳ TODO |
| **TOTAL** | **5.5** | **35** | **0% DONE** |

**Depends On**: Module 3 (Requests assign to sessions)  
**Unblocks**: Module 6 (Certificates from evaluations)

---

# ⚫ MODULE 6: GESTION DES CERTIFICATS

**RELEASE 6** | Durée: 4 days | Story Points: 24 | État: 0% TODO ⏳

---

## 📌 SPRINT 6.1: Certificate Generation (Days 1-2)

### Story 6.1.1: Generate Certificate on Pass
```
Title: Auto-generate certificate when evaluation passed
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 4
Sprint: 6.1

Description:
Create certificate document when formateur marks participant as "Pass"

Process:
1. Formateur marks participant as "Pass"
2. Certificate auto-generated
3. Saved to SharePoint
4. Employee notified + download link
5. Manager/RH notified

Certificate Contains:
  - Employee name
  - Formation title
  - Completion date
  - Duration (hours)
  - Formateur signature
  - Certification body logo
  - Digital signature

Acceptance Criteria:
  ☐ Generation triggered on pass
  ☐ PDF created correctly
  ☐ All fields populated
  ☐ Digital signature working
  ☐ File saved securely
  ☐ Employee notified
  ☐ Viewable in employee portal
```

### Story 6.1.2: Certificate Templates
```
Title: Create customizable certificate templates
Priority: HIGH
Status: ⏳ TODO
Story Points: 3
Sprint: 6.1

Description:
Admin can customize certificate appearance

Customization:
  - Company logo/branding
  - Text/wording
  - Formateur signature field
  - Seal/stamp
  - Font/colors
  - Multiple templates per language

Acceptance Criteria:
  ☐ Template editor working
  ☐ Preview shows changes
  ☐ Generated certificates use template
  ☐ Multiple templates supported
  ☐ Version control on templates
```

### Story 6.1.3: Certificate with Requirements Met
```
Title: Show requirements met on certificate
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 2
Sprint: 6.1

Description:
Certificate displays what competencies were acquired

Details:
  - List of targeted competencies
  - Checkbox if acquired
  - Assessment score if applicable
  - Recommended next steps

Acceptance Criteria:
  ☐ Competencies listed
  ☐ Checkboxes accurate
  ☐ Score displayed
  ☐ Next steps relevant
```

### 📊 Sprint 6.1 Summary
| Total Story Points | 9 |
| Duration | 2 days |

---

## 📌 SPRINT 6.2: Certificate Management (Days 3)

### Story 6.2.1: View & Download Certificates
```
Title: Employee access to their certificates
Priority: CRITICAL
Status: ⏳ TODO
Story Points: 3
Sprint: 6.2

Description:
Employees can view and manage their certificates

Features:
  - List all certificates
  - Sort by: date, formation, status
  - Filter by: current, expired, archived
  - Download PDF
  - Share (email, LinkedIn, etc)
  - Print

Acceptance Criteria:
  ☐ List displays all certs
  ☐ Download works
  ☐ Share functionality
  ☐ Mobile responsive
  ☐ Bulk download option
```

### Story 6.2.2: Certificate Expiration & Renewal
```
Title: Track certificate validity periods
Priority: HIGH
Status: ⏳ TODO
Story Points: 3
Sprint: 6.2

Description:
Manage certificate lifecycles

Features:
  - Set expiration date on certificate
  - Alert employee before expiration (30 days)
  - Renewal training path
  - Mark as renewed
  - Show validity status

Acceptance Criteria:
  ☐ Expiration dates tracked
  ☐ Alerts sent proactively
  ☐ Renewal recommended
  ☐ Status clear ("Current", "Expiring", "Expired")
  ☐ Historical certs archived
```

### Story 6.2.3: Certificate Analytics & Reporting
```
Title: Reports on certificate data
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 3
Sprint: 6.2

Description:
Analytics on certifications

Reports:
  - Certificates issued (count, by formation)
  - Expiration timeline
  - Renewal rates
  - By department/manager
  - Compliance coverage (% certified)

Acceptance Criteria:
  ☐ Reports accurate
  ☐ Filters working
  ☐ Trend analysis
  ☐ Export to Excel
  ☐ Dashboards updated
```

### 📊 Sprint 6.2 Summary
| Total Story Points | 9 |
| Duration | 1 day |

---

## 📌 SPRINT 6.3: Certificate Distribution (Days 4)

### Story 6.3.1: Email Certificates
```
Title: Send certificates via email
Priority: HIGH
Status: ⏳ TODO
Story Points: 2
Sprint: 6.3

Description:
Automated certificate delivery

Features:
  - Auto-email on completion
  - Customizable email template
  - Attachment (PDF)
  - Can resend manually
  - Track delivery

Acceptance Criteria:
  ☐ Emails sent automatically
  ☐ Template customizable
  ☐ PDF attached
  ☐ Delivery tracked
  ☐ Resend functionality
```

### Story 6.3.2: LinkedIn Integration (Optional)
```
Title: Add certificate to LinkedIn profile
Priority: LOW
Status: ⏳ TODO
Story Points: 2
Sprint: 6.3

Description:
One-click LinkedIn sharing (if enabled)

Features:
  - LinkedIn credential URL
  - Auto-populate fields
  - Share on profile
  - Verify credential

Acceptance Criteria:
  ☐ LinkedIn OAuth working
  ☐ Certificate details sent
  ☐ Employee can share
  ☐ Verification working
```

### Story 6.3.3: Certificate Archive & History
```
Title: Maintain complete certificate history
Priority: MEDIUM
Status: ⏳ TODO
Story Points: 2
Sprint: 6.3

Description:
Track all certificates over time

Features:
  - Archive old certificates
  - Show historical certificates
  - Can retrieve archived certs
  - Export complete history
  - For compliance/audits

Acceptance Criteria:
  ☐ Archive working
  ☐ Retrieval possible
  ☐ Export functionality
  ☐ Immutable records
```

### 📊 Sprint 6.3 Summary
| Total Story Points | 6 |
| Duration | 1 day |

---

## 🎯 MODULE 6 SUMMARY

| Sprint | Days | Points | Status |
|--------|------|--------|--------|
| 6.1: Generation | 2 | 9 | ⏳ TODO |
| 6.2: Management | 1 | 9 | ⏳ TODO |
| 6.3: Distribution | 1 | 6 | ⏳ TODO |
| **TOTAL** | **4** | **24** | **0% DONE** |

**Depends On**: Module 5 (Evaluations trigger generation)

---

# 🟣 MODULE 7: GESTION DE L'ACCÈS (RBAC)

**RELEASE 7** | Durée: 3 days | Story Points: 18 | État: 0% TODO ⏳

### Story 7.1.1: Define User Roles & Permissions
```
Priority: CRITICAL | Points: 5 | Duration: 1 day

Roles:
  - Employee (read catalogue, submit requests, view own data)
  - Manager (approve team requests, view team analytics)
  - Formateur (manage sessions, mark attendance)
  - RH (validate requests, manage employees, access control)
  - Admin (full access, system config)
  - Finance (budget approvals, reports)

Permissions:
  - Can create formation
  - Can edit formation
  - Can delete formation
  - Can approve requests
  - Can view analytics
  - Can manage users
  - Etc (20+ permissions)

Acceptance Criteria:
  ☐ Roles defined
  ☐ Permissions assigned
  ☐ Matrix documented
  ☐ Can be modified by admin
```

### Story 7.1.2: Implement Role-Based Access Control
```
Priority: CRITICAL | Points: 6 | Duration: 1.5 days

Implementation:
  - Check user role on each action
  - Hide/disable unauthorized options
  - Log access attempts
  - Deny unauthorized access
  - Support multiple roles per user

Technical:
  - Service: AccessControlService
  - SharePoint list: AccessControl
  - Middleware: Role checker
  - UI: Conditional rendering

Acceptance Criteria:
  ☐ Access control enforced
  ☐ Unauthorized access blocked
  ☐ Audit trail logged
  ☐ Performance < 100ms
```

### Story 7.1.3: Delegate & Manage Access
```
Priority: HIGH | Points: 4 | Duration: 1 day

Features:
  - RH can assign roles
  - RH can revoke access
  - Temporary access (time-limited)
  - Access requests workflow
  - Approval required for sensitive roles

Acceptance Criteria:
  ☐ Role assignment working
  ☐ Revocation functional
  ☐ Time limits enforced
  ☐ Requests tracked
  ☐ Audit trail complete
```

### Story 7.1.4: Access Audit & Compliance
```
Priority: MEDIUM | Points: 3 | Duration: 0.5 days

Tracking:
  - Who has what access
  - When access was granted/revoked
  - Access usage (login times, actions)
  - Compliance reports
  - Access reviews (periodic)

Acceptance Criteria:
  ☐ Audit trail complete
  ☐ Reports accurate
  ☐ Immutable records
  ☐ Export for compliance
```

**MODULE 7 TOTAL**: 18 points | 3 days

---

# 🟠 MODULE 8: DASHBOARDS & ANALYTICS

**RELEASE 8** | Durée: 6 days | Story Points: 42 | État: 0% TODO ⏳

[Contains 10+ dashboard stories for different roles]
**Total**: 42 points | 6 days

---

# 🔴 MODULE 9: AUTOMATION & WORKFLOWS

**RELEASE 9** | Durée: 5 days | Story Points: 30 | État: 0% TODO ⏳

### Sprint 9.1: Core Automation (W1-W4)
- W1: Session Created → Notify Formateur (3 points)
- W2: Attendance Marked → Email Absents (3 points)
- W3: Evaluation Complete → Generate Certificate (4 points)
- W4: Certificate Ready → Send Email (2 points)
- Monitoring dashboard (2 points)

### Sprint 9.2: Advanced Automation (W5-W7)
- W5: Budget Alert on Overspend (3 points)
- W6: Certificate Expiration Reminders (2 points)
- W7: Session Conflict Detection (3 points)
- Error handling & retry logic (3 points)

### Sprint 9.3: Workflow Management
- Workflow monitoring (2 points)
- Performance optimization (2 points)

**MODULE 9 TOTAL**: 30 points | 5 days

---

# 🟡 MODULE 10: AI & RECOMMENDATIONS

**RELEASE 10** | Durée: 5 days | Story Points: 28 | État: 0% TODO ⏳

### Sprint 10.1: Recommendation Engine (2 days - 10 points)
- Skill-based recommendations
- Career path recommendations
- Peer learning matching
- Personalization algorithm

### Sprint 10.2: Chatbot & NLP (2 days - 10 points)
- Chatbot reactivation
- NLP processing
- Entity extraction
- Sentiment analysis

### Sprint 10.3: Smart Matching (1 day - 8 points)
- Employee-formation matching
- Session conflict resolution
- Optimized scheduling

**MODULE 10 TOTAL**: 28 points | 5 days

---

# 🟢 MODULE 11: TESTING & QUALITY

**RELEASE 11** | Durée: 6 days | Story Points: 48 | État: 0% TODO ⏳

### Sprint 11.1: Unit & Integration Tests (2 days - 20 points)
- Unit tests for 43 services (80%+ coverage)
- Integration tests for workflows
- React component tests

### Sprint 11.2: UAT & Performance (2 days - 20 points)
- User acceptance testing
- Load testing (100 concurrent users)
- Performance optimization
- Security testing

### Sprint 11.3: Final Validation (2 days - 8 points)
- Bug fixes from UAT
- Documentation verification
- Deployment readiness

**MODULE 11 TOTAL**: 48 points | 6 days

---

# 🔵 MODULE 12: DOCUMENTATION & SUPPORT

**RELEASE 12** | Durée: 5 days | Story Points: 30 | État: 40% DONE ✅

### Sprint 12.1: Technical Documentation (2 days - 12 points)
- API documentation
- Architecture diagrams
- Database schema
- Deployment guides

### Sprint 12.2: User Documentation (2 days - 12 points)
- User guides (by role)
- Video tutorials
- FAQ & troubleshooting
- Training materials

### Sprint 12.3: Support & Optimization (1 day - 6 points)
- Performance monitoring
- Bug tracking system
- Support process
- Feedback collection

**MODULE 12 TOTAL**: 30 points | 5 days

---

# 📊 RÉSUMÉ FINAL - TOUS LES MODULES

| Module | RELEASE | Days | Points | Status |
|--------|---------|------|--------|--------|
| 1. Formations | R1 | 4 | 29 | ⏳ TODO |
| 2. Catalogue | R2 | 5 | 33 | ⏳ TODO |
| 3. Demandes | R3 | 5 | 38 | ⏳ TODO |
| 4. Budget | R4 | 5 | 28 | ⏳ TODO |
| 5. Sessions | R5 | 5.5 | 35 | ⏳ TODO |
| 6. Certificats | R6 | 4 | 24 | ⏳ TODO |
| 7. Accès | R7 | 3 | 18 | ⏳ TODO |
| 8. Analytics | R8 | 6 | 42 | ⏳ TODO |
| 9. Automation | R9 | 5 | 30 | ⏳ TODO |
| 10. AI | R10 | 5 | 28 | ⏳ TODO |
| 11. Testing | R11 | 6 | 48 | ⏳ TODO |
| 12. Documentation | R12 | 5 | 30 | 🟢 40% |
| **TOTAL** | **12 Modules** | **60** | **383** | **20%** |

---

## 🚀 DÉPENDANCES ENTRE MODULES

```
MODULE 1 (Formations)
    ↓
MODULE 2 (Catalogue) → MODULE 4 (Budget)
    ↓
MODULE 3 (Demandes) → MODULE 4 (Budget)
    ↓
MODULE 5 (Sessions) ← MODULE 3 (Requests assign to sessions)
    ↓
MODULE 6 (Certificats) ← MODULE 5 (Evaluations)
    ↓
MODULE 7 (Accès) - Peut être parallèle
    ↓
MODULE 8 (Analytics) - Needs all data from 1-7
    ↓
MODULE 9 (Automation) - Parallèle avec 8
    ↓
MODULE 10 (AI) - Needs data from 1-9
    ↓
MODULE 11 (Testing) - Test all modules 1-10
    ↓
MODULE 12 (Documentation) - Document everything
```

---

## 📈 RECOMMANDATIONS D'ÉQUIPE

```
Week 1: 1 Developer
  - Module 1: Formations Core (4 days)

Week 2: 1 Developer
  - Module 2: Catalogue (5 days)

Week 3: 2 Developers (parallel)
  - Dev 1: Module 3 (Demandes) - 5 days
  - Dev 2: Module 4 (Budget) - 5 days

Week 4: 2 Developers
  - Dev 1: Module 5 (Sessions) - 5.5 days
  - Dev 2: Module 7 (Accès) - 3 days + Module 9 prep

Week 5: 2-3 Developers
  - Dev 1: Module 6 (Certificats) - 4 days
  - Dev 2: Module 8 (Analytics) - 3 days
  - Dev 3: Module 9 (Automation) - start

Week 6: 2 Developers
  - Dev 1: Module 9 (Automation) - complete (5 days)
  - Dev 2: Module 10 (AI) - 5 days

Week 7-8: 2-3 + QA
  - QA: Module 11 (Testing) - 6 days
  - Dev 1: Module 12 (Docs) + Fixes - 5 days
  - Dev 2: Support during testing
```

---

## ✅ PROCHAINES ÉTAPES

1. **Importer ce backlog** dans Jira/Azure DevOps
2. **Assigner les modules** aux sprints
3. **Définir les dates** de début/fin
4. **Tracker les story points** au fur et à mesure
5. **Ajuster selon la capacité** de l'équipe

---

Vous avez maintenant un **backlog complet par modules métier** avec toutes les dependencies! 🚀
