# 🏗️ ARCHITECTURE DIAGRAM - OPTION 1 + OPTION 3

**Visual representation of the complete system**

---

## 📐 SYSTEM ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           SKILLFLOW IA 2026 - FORMATION SYSTEM              │
│                          (OPTION 1 + OPTION 3 INTEGRATED)                   │
└─────────────────────────────────────────────────────────────────────────────┘

                            ┌──────────────────────┐
                            │   SHAREPOINT LISTS   │
                            └──────────────────────┘
                                      │
                    ┌─────────────────┼─────────────────┐
                    │                 │                 │
                    ▼                 ▼                 ▼
            ┌───────────────┐ ┌──────────────┐ ┌─────────────────┐
            │   Sessions    │ │ FormatorBdgs │ │ FormatorRewards │
            │   (Modified)  │ │   (NEW)      │ │    (NEW)        │
            └───────────────┘ └──────────────┘ └─────────────────┘
                    │
        ┌───────────┼───────────┐
        │           │           │
        │ +5 cols:  │           │
        │ - AdminNotes        │
        │ - FormatorNotes     │
        │ - DateProposed      │
        │ - DateResponded     │
        │ - RequestStatus     │
        │           │           │
        └───────────┼───────────┘
                    ▲
                    │
                    │
        ┌───────────────────────────────────────────┐
        │      APPLICATION SERVICES LAYER            │
        │         (TypeScript Services)              │
        └───────────────────────────────────────────┘
                    │
        ┌───────────┴────────────────────┐
        │                                │
        ▼                                ▼
┌─────────────────────┐      ┌──────────────────────────┐
│  SessionService     │      │ FormatorBadgeService (NEW)
│  (Modified)         │      │ (400+ lines)             │
│                     │      │                          │
│ Methods:           │      │ Methods:                 │
│ - createSession()   │      │ - calculateBadges()      │
│   → 'Proposée' ✅  │      │ - addSessionReward()     │
│ - acceptSession()   │      │ - getFormatorStats()     │
│   → 'Programmée' ✅│      │ - redeemBudget()         │
│ - refuseSession()   │      │ - getFormatorBadges()    │
│   → 'Refusée' ✅   │      │                          │
│ - getPending...()   │      │ Integrations:            │
│   → 'Proposée' ✅  │      │ - PnPService             │
│ - completeSession() │      │ - SessionService ✅      │
│   → Calcul badges ✅│      │ - PowerAutomate          │
│                     │      │                          │
└─────────────────────┘      └──────────────────────────┘
        │                              │
        │              ┌───────────────┘
        │              │
        ▼              ▼
    ┌─────────────────────────────────┐
    │  PnPService (SharePoint Access) │
    │  ┌─────────────────────────────┐│
    │  │ CRUD Operations             ││
    │  │ - Read Sessions             ││
    │  │ - Create Badges             ││
    │  │ - Store Rewards             ││
    │  └─────────────────────────────┘│
    └─────────────────────────────────┘
```

---

## 🎨 UI COMPONENT HIERARCHY

```
┌───────────────────────────────────────────────────────┐
│         FORMATEUR PORTAL (React)                      │
├───────────────────────────────────────────────────────┤
│                                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────┐ │
│  │ TAB: Planning│  │ TAB: Badges  │  │ TAB: Admin │ │
│  └──────────────┘  └──────────────┘  └────────────┘ │
│        │                   │                 │       │
│        ▼                   ▼                 ▼       │
│    ┌──────────────┐  ┌─────────────┐  ┌─────────┐  │
│    │SessionRequest│  │  BadgesDisp │  │ Autre   │  │
│    │Card (NEW)    │  │  lay (NEW)  │  │         │  │
│    │              │  │             │  │         │  │
│    │ ┌──────────┐ │  │ ┌─────────┐ │  └─────────┘  │
│    │ │  Accept  │ │  │ │6 Badges │ │              │
│    │ │  Reject  │ │  │ │  Stats  │ │              │
│    │ │Reason FM │ │  │ │ Progress│ │              │
│    │ └──────────┘ │  │ │ Budget  │ │              │
│    │              │  │ └─────────┘ │              │
│    └──────────────┘  └─────────────┘              │
│        │                   │                      │
└────────┼───────────────────┼──────────────────────┘
         │                   │
         ▼                   ▼
    ┌─────────────────────────────────┐
    │  SessionService Methods         │
    │  FormatorBadgeService Methods   │
    └─────────────────────────────────┘
```

---

## 🔄 WORKFLOW STATE DIAGRAM

```
                    SESSION CREATION
                           │
                           ▼
                    ┌──────────────┐
                    │   Proposée   │ ← Initial Status (OPTION 1)
                    │  (Pending)   │
                    └──────┬───────┘
                           │
            ┌──────────────┼──────────────┐
            │              │              │
   Formateur │   Timeout │
     Accepts │   (7 days)│
            │              │
            ▼              ▼
    ┌──────────────┐  (Admin can)
    │Programmée    │  (reassign)
    │(Accepted)    │
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │Training Run  │
    │Participants │
    │Registered   │
    └──────┬───────┘
           │
           ▼
    ┌──────────────────┐
    │Session Completed │
    │(Terminée)        │
    │                  │ ← Trigger:
    │✅ Certificates   │   1. FormatorBadgeService
    │✅ Reward Calc    │   2. addSessionReward()
    │✅ Badge Unlock   │   3. calculateBadges()
    │✅ Stats Update   │
    └──────┬───────────┘
           │
           ▼
    ┌─────────────────────────────────────────┐
    │ Formateur Dashboard Update              │
    │ ┌─────────────────────────────────────┐ │
    │ │ 💰 Budget: +674€                    │ │
    │ │ 🏅 Badges: +2 (Bronze, Excellence) │ │
    │ │ 📊 Score: 87%                       │ │
    │ │ 📈 Progression: 5/15 Silver         │ │
    │ └─────────────────────────────────────┘ │
    └─────────────────────────────────────────┘
           │
           ▼
    ┌──────────────────┐
    │Formateur Engagé! │ ← Next session:
    │📈 Motivation ↑   │   Accept probability +40%
    └──────────────────┘


ALTERNATIVE PATH (OPTION 1):

    ┌──────────────┐
    │   Proposée   │
    │  (Pending)   │
    └──────┬───────┘
           │
   Formateur
    Refuses
           │
           ▼
    ┌──────────────────────┐
    │ SessionRequestCard   │
    │ Shows Reject Form    │
    │ "Raison requise" *   │
    └──────┬───────────────┘
           │
           ▼
    ┌──────────────────────┐
    │   Refusée            │
    │  FormatorNotes ✅    │
    │  DateResponded ✅    │
    │  Power Automate W2b  │
    └──────┬───────────────┘
           │
           ▼
    ┌──────────────────────┐
    │  Admin Notified      │
    │  - Session rejected  │
    │  - Reason provided   │
    │  - Can reassign      │
    └──────┬───────────────┘
           │
           ▼
    ┌──────────────────────┐
    │ Create New Proposal  │
    │ (Another Formateur)  │
    └──────────────────────┘
```

---

## 💾 DATA FLOW DIAGRAM

```
┌─────────────────────────────────────┐
│   ADMIN PORTAL - Create Session     │
│                                     │
│   Form Input:                       │
│   - FormationTitre: "Angular"      │
│   - FormateurId: 123                │
│   - Dates: 2026-04-22 → 24          │
│   - PlacesMax: 10                   │
│   - [Submit]                        │
└─────────────────────┬───────────────┘
                      │
                      ▼
          ┌───────────────────────┐
          │ SessionService        │
          │ .createSession()       │
          │                       │
          │ Sets:                 │
          │ - Status = Proposée   │
          │ - DateProposed = now  │
          │ - RequestStatus =     │
          │   'pending'           │
          └─────────┬─────────────┘
                    │
                    ▼
         ┌──────────────────────┐
         │ PnPService           │
         │ .createListItem()    │
         │                      │
         │ SharePoint Sessions  │
         │ list gets new item   │
         └──────────┬───────────┘
                    │
                    ▼
      ┌─────────────────────────────┐
      │ Power Automate (Optional)   │
      │ Email to Formateur          │
      │ "Nouvelle proposition"      │
      └──────────┬──────────────────┘
                 │
                 ▼
    ┌────────────────────────────────────┐
    │ FORMATEUR PORTAL - Session Request │
    │                                    │
    │ SessionService                     │
    │ .getPendingSessionsForFormator()   │
    │                                    │
    │ Fetches: All Proposée sessions     │
    │                                    │
    │ Displays: SessionRequestCard       │
    │ ┌────────────────────────────────┐ │
    │ │ Angular Advanced               │ │
    │ │ 📅 22-24 Apr | 👥 10 max       │ │
    │ │ 💰 ~670€ potential gain        │ │
    │ │ [✅ ACCEPT] [❌ REJECT]         │ │
    │ └────────────────────────────────┘ │
    └────────────────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
        ▼                 ▼
    ┌──────────────┐  ┌──────────────────────┐
    │ ACCEPT PATH  │  │  REJECT PATH         │
    └──────┬───────┘  └──────────┬───────────┘
           │                     │
           ▼                     ▼
    ┌──────────────────┐  ┌────────────────────┐
    │ SessionService   │  │ SessionRequestCard │
    │ .acceptSession() │  │ Show Reject Form   │
    │                  │  │ "Raison requise*"  │
    │ Sets:            │  └────────┬───────────┘
    │ - Status =       │           │
    │   Programmée     │    User enters reason
    │ - RequestStatus= │           │
    │   'accepted'     │           ▼
    │ - DateResponded  │  ┌────────────────────┐
    └────────┬─────────┘  │ SessionService     │
             │            │ .refuseSession()   │
             │            │                    │
             ▼            │ Sets:              │
      ┌─────────────────┐ │ - Status = Refusée│
      │ Power Automate  │ │ - FormatorNotes   │
      │ W2: Acceptance  │ │ - RequestStatus   │
      │ (Email confirm) │ │   = 'rejected'    │
      └────────┬────────┘ │ - DateResponded   │
               │           └────────┬─────────┘
               │                    │
               ▼                    ▼
        ┌──────────────┐    ┌──────────────────┐
        │ Session Now  │    │ Admin Notified   │
        │ Programmée   │    │ - Session Rejected
        │ Ready for    │    │ - Reason stored  │
        │ Enrollment   │    │ - Can reassign   │
        └──────────────┘    └──────────────────┘
```

---

## 🎁 REWARD CALCULATION FLOWCHART

```
┌─────────────────────────────────────┐
│ Session Completed                   │
│ - 30 participants attended          │
│ - Avg score: 87%                    │
│ - Duration: 8 hours                 │
└────────────┬────────────────────────┘
             │
             ▼
    ┌────────────────────────┐
    │ FormatorBadgeService   │
    │ .addSessionReward()    │
    │                        │
    │ Calculate:             │
    │ Base = Part * 10€      │
    │      = 30 * 10         │
    │      = 300€            │
    └────────────┬───────────┘
                 │
                 ▼
    ┌────────────────────────┐
    │ Quality Bonus Check    │
    │ if (score >= 70%)      │
    │   Quality = (87/100)*  │
    │             200€       │
    │           = 174€       │
    │ else                   │
    │   Quality = 0€         │
    └────────────┬───────────┘
                 │
                 ▼
    ┌────────────────────────┐
    │ Time Bonus             │
    │ Time = Hours * 25€     │
    │      = 8 * 25€         │
    │      = 200€            │
    └────────────┬───────────┘
                 │
                 ▼
    ┌────────────────────────────────┐
    │ Total Reward                   │
    │ = Base + Quality + Time        │
    │ = 300€ + 174€ + 200€           │
    │ = 674€ ✅                      │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌────────────────────────────────┐
    │ Save to FormatorRewards List    │
    │ - FormatorId: 123              │
    │ - SessionId: 456               │
    │ - BudgetAmount: 674€           │
    │ - IsRedeemed: false            │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌────────────────────────────────┐
    │ Update Formator Budget         │
    │ New Total = 0€ + 674€ = 674€   │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌────────────────────────────────┐
    │ Check Badge Thresholds         │
    │                                │
    │ if Sessions >= 5:              │
    │   UnlockBadge(BRONZE) ✅       │
    │                                │
    │ if Score >= 85%:               │
    │   UnlockBadge(EXCELLENCE) ✅   │
    └────────────┬────────────────────┘
                 │
                 ▼
    ┌────────────────────────────────┐
    │ BadgesDisplay Updates           │
    │ Formateur sees:                │
    │ 💰 Budget: +674€               │
    │ 🏅 +2 Badges                   │
    │ 📊 Stats: Updated              │
    │                                │
    │ Formateur: "Awesome! 🎉"       │
    └────────────────────────────────┘
```

---

## 🔌 INTEGRATION POINTS (5 DOMAINS)

```
┌──────────────────────────────────────────────────────────────┐
│                                                              │
│           DOMAIN 1: Service Integration                     │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ SessionService ↔ FormatorBadgeService                 │ │
│  │ Called in: completeSession()                          │ │
│  │ · addSessionReward()                                  │ │
│  │ · calculateBadgesForFormator()                        │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│           DOMAIN 2: UI → SessionRequestCard                 │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Formateur Portal → SessionRequestCard                 │ │
│  │ Import: SessionRequestCard component                  │ │
│  │ Data: SessionService.getPendingSessionsForFormator() │ │
│  │ Handlers: onAccepted, onRejected callbacks           │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│           DOMAIN 3: UI → BadgesDisplay                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Formateur Portal → BadgesDisplay                      │ │
│  │ Import: BadgesDisplay component                      │ │
│  │ Data: FormatorBadgeService.getFormatorStats()        │ │
│  │ Auto-refresh: refreshKey state trigger                │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│           DOMAIN 4: Power Automate Workflows                │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ W2: SessionAccepted (acceptSession trigger)           │ │
│  │ W2b: SessionRejected (refuseSession trigger)          │ │
│  │ Actions: Email notifications                          │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│           DOMAIN 5: SharePoint Schema                       │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ Sessions: +5 columns                                  │ │
│  │ FormatorBadges: New list                              │ │
│  │ FormatorRewards: New list                             │ │
│  │ Managed by: PnPService                                │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 📁 FILE STRUCTURE

```
SOLUTION
├── src/
│   ├── shared/
│   │   └── services/
│   │       ├── SessionService.ts (MODIFIED)
│   │       │   ├── acceptSession() NEW
│   │       │   ├── refuseSession() NEW
│   │       │   ├── getPendingSessionsForFormator() NEW
│   │       │   └── completeSession() EXTENDED
│   │       │
│   │       └── FormatorBadgeService.ts (NEW)
│   │           ├── calculateBadgesForFormator()
│   │           ├── addSessionReward()
│   │           ├── getFormatorStats()
│   │           ├── redeemBudget()
│   │           └── getFormatorBadges()
│   │
│   └── webparts/
│       └── formateurPortal/
│           └── components/
│               ├── SessionRequest/
│               │   └── SessionRequestCard.tsx (NEW)
│               │       └── Handles accept/reject UI
│               │
│               └── Badges/
│                   └── BadgesDisplay.tsx (NEW)
│                       └── Shows badges & budget
│
├── config/
│   └── [existing config files]
│
└── Documentation/
    ├── README_OPTION_1_3.md
    ├── INDEX_OPTION_1_3.md
    ├── OPTION_1_3_IMPLEMENTATION_GUIDE.md
    ├── BEFORE_AFTER_COMPARISON.md
    ├── DEPLOYMENT_FINAL.md
    ├── INTEGRATION_CHECKLIST.md
    ├── SHAREPOINT_MIGRATION_GUIDE.md
    └── FormatorPortalIntegration.example.tsx
```

---

## 🎯 SUMMARY

```
┌─────────────────────────────────────┐
│   OPTION 1 + OPTION 3 SYSTEM        │
├─────────────────────────────────────┤
│                                     │
│ INPUT: Admin creates session        │
│   ↓                                 │
│ PROCESSING: Formateur chooses       │
│   ↓                                 │
│ EXECUTION: Training happens         │
│   ↓                                 │
│ EVALUATION: Scores recorded         │
│   ↓                                 │
│ OUTPUT: Rewards & badges generated  │
│   ↓                                 │
│ FEEDBACK: Formateur sees progress   │
│   ↓                                 │
│ LOOP: Formateur motivated for next  │
│       session (95% acceptance)      │
│                                     │
└─────────────────────────────────────┘
```

---

**Generated**: April 19, 2026  
**Diagram Version**: 1.0  
**Status**: ✅ Ready for reference
