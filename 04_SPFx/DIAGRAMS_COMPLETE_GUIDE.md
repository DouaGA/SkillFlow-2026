# 📊 GUIDE COMPLET - DIAGRAMMES DE CAS D'USAGE & SÉQUENCES
## SKILLFLOW Formation Management Platform

**Version**: 1.0  
**Date**: 19 Avril 2026  
**Auteur**: SkillFlow Project Team

---

## 📋 TABLE DES MATIÈRES

1. [Vue d'ensemble](#vue-densemble)
2. [Structure des diagrammes](#structure-des-diagrammes)
3. [Référence des relations UML](#référence-des-relations-uml)
4. [Guide par diagramme](#guide-par-diagramme)
5. [Utilisation pratique](#utilisation-pratique)
6. [Intégration dans la documentation](#intégration-dans-la-documentation)

---

## 🎯 Vue d'ensemble

### Qu'est-ce qui a été créé?

**11 diagrammes complets** en format `.drawio` (diagrams.net) pour documenter:
- ✅ **Cas d'usage (UC diagrams)** - Tous les sprints de R1 à R6
- ✅ **Diagrammes de séquence** - Workflows majeurs
- ✅ **Relations UML** - Include, Extend, Generalization
- ✅ **Acteurs & System Boundary** - Périmètre du système

### Quand les utiliser?

| Situation | Utiliser | Raison |
|-----------|----------|--------|
| Comprendre les spécifications | `03_USECASE_GLOBAL.drawio` | Vue complète du système |
| Planifier un sprint | `04-09_*.drawio` | Cas d'usage du sprint |
| Former les développeurs | `01-02_SEQUENCE_*.drawio` | Workflows détaillés |
| Documenter la solution | `11_COMPREHENSIVE_CU_DETAILS.drawio` | Documentation complète |
| Présenter aux stakeholders | Tous les diagrammes | Présentation par couches |

---

## 🏗️ Structure des diagrammes

### 📁 Hiérarchie des fichiers

```
diagrams/
├── LEGACY (Déjà existants)
│   ├── 01_SEQUENCE_DEMANDE_FORMATION.drawio
│   │   └── Détail: Workflow complet de demande (Employee→Manager→RH→Admin)
│   │
│   ├── 02_SEQUENCE_PROPOSITION_CATALOGUE.drawio
│   │   └── Détail: Workflow de proposition catalogue (Manager→RH→Admin→Employee)
│   │
│   └── 03_USECASE_GLOBAL.drawio
│       └── Détail: Tous les UC de tous les portals (18 UC total)
│
├── SPRINT DIAGRAMS (Nouveaux - Release 1)
│   ├── 04_SPRINT_1_1_CU.drawio
│   │   ├── Statut: ✅ COMPLETE (10 pts)
│   │   └── UC: Fix TypeScript, Add SCSS, Document PA, Prepare Scripts
│   │
│   └── 05_SPRINT_1_2_CU.drawio
│       ├── Statut: ⏳ IN PROGRESS (33 pts)
│       └── UC: Configure PA W1-W4, Populate Data, Complete RH Access
│
├── RELEASE DIAGRAMS (Nouveaux - Release 2-6)
│   ├── 06_SPRINT_2_1_CU.drawio
│   │   ├── Statut: ⏳ IN PROGRESS (39 pts)
│   │   └── UC: Create Diagrams, Document Services, Design Review
│   │
│   ├── 07_RELEASE_3_CU.drawio
│   │   ├── Statut: ⏳ PLANNED (40+ pts)
│   │   └── 5 Sprints: PA Advanced, Power BI, AI/Chatbot, Analytics, Testing
│   │
│   ├── 08_RELEASE_4_CU.drawio
│   │   ├── Statut: ⏳ PLANNED (48+ pts)
│   │   └── 4 Sprints: Formation Enhance, Demande Enhance, Catalogue, Advanced
│   │
│   └── 09_RELEASE_5_6_CU.drawio
│       ├── Statut: ⏳ PLANNED (60+ pts)
│       └── 5 Sprints: Unit Tests, UAT, Deploy, Monitoring, Post-Launch
│
├── COMPREHENSIVE DIAGRAMS (Nouveaux)
│   ├── 10_SEQUENCE_ALL_SPRINTS.drawio
│   │   └── Sequences: W1 Trigger, Documentation, Chatbot, Bulk Ops
│   │
│   └── 11_COMPREHENSIVE_CU_DETAILS.drawio
│       └── Complete: Tous les UC avec toutes les relations (Include/Extend/Generalization)
│
└── DOCUMENTATION
    └── DIAGRAMS_COMPLETE_SUMMARY.md (This guide)
```

---

## 🔄 Référence des relations UML

### 1. Include `<<include>>`

**Symbole**: Flèche pointillée vers le cas d'usage inclus  
**Direction**: Du cas d'usage principal au cas d'usage inclus

```
┌─────────────────────────────┐
│  Primary Use Case           │
│  (Ex: Submit Request)       │
└────────────────────┬────────┘
                     │ <<include>>
                     ↓
             ┌──────────────────┐
             │ Included Use Case│
             │ (Ex: Validate)   │
             └──────────────────┘
```

**Sémantique**: Le cas d'usage inclus est **OBLIGATOIRE** et s'exécute toujours

**Exemples dans SKILLFLOW**:
- `Submit Request <<include>> Validate Input`
- `Configure Workflow <<include>> Create HTTP Trigger`
- `Deploy to Production <<include>> Smoke Testing`

**Story Points**: L'include n'ajoute PAS de story points (fait partie du parent)

---

### 2. Extend `<<extend>>`

**Symbole**: Flèche pointillée vers le cas d'usage extension  
**Direction**: Du cas d'usage extension vers le cas d'usage base

```
┌──────────────────────┐
│ Base Use Case        │
│ (Ex: Save Changes)   │
└────────────┬─────────┘
             ↑ <<extend>>
             │
    ┌────────┴─────────┐
    │ Optional UC      │
    │ (Ex: Log Audit)  │
    └──────────────────┘
```

**Sémantique**: Le cas d'usage extension est **OPTIONNEL** ou **CONDITIONNEL**

**Exemples dans SKILLFLOW**:
- `Save Changes <<extend>> Send Notification` (Si enabled)
- `Performance Testing <<extend>> Generate Report` (Si verbose mode)
- `Advanced Filtering <<extend>> Save Filter Preset` (Utilisateur option)

**Story Points**: L'extend PEUT ajouter story points selon les conditions

---

### 3. Generalization (Héritage)

**Symbole**: Flèche triangulaire pleine  
**Direction**: Du cas d'usage spécifique vers le cas d'usage générique

```
        ┌─────────────────┐
        │  Generic UC     │
        │  (Ex: Notify)   │
        └────────┬────────┘
                 ▲
        ┌────────┴────────┐
        │                 │
    ┌───┴──────┐    ┌────┴──┐
    │ UC Email │    │ UC SMS │
    │ Specific │    │Specific│
    └──────────┘    └────────┘
```

**Sémantique**: Les UC spécifiques **HÉRITENT** des propriétés du parent

**Exemples dans SKILLFLOW**:
- `Send Email <<generalize>> Send Notification`
- `Unit Test <<generalize>> Test`
- `Bug Fix <<generalize>> Code Change`

---

## 📊 Guide par diagramme

### 1. `01_SEQUENCE_DEMANDE_FORMATION.drawio` 
**Titre**: Workflow complet - Demande Formation

**Participants**:
- Employee (initie la demande)
- Manager (approuve/rejette)
- RH (valide définitivement)
- Admin (assigne session)

**Étapes**:
```
1. Employee: Soumettre Demande
   ↓
2. Manager: Recevoir & Approuver/Rejeter
   ↓ (Si approuvé)
3. RH: Valider Définitivement
   ↓ (Si approuvé)
4. Admin: Assigner Session & Notifier
   ↓
5. Employee: Recevoir Confirmation
```

**Utilisation**: Comprendre le flux d'approbation complet

---

### 2. `02_SEQUENCE_PROPOSITION_CATALOGUE.drawio`
**Titre**: Workflow - Proposition Catalogue

**Participants**:
- Manager (propose)
- RH (examine)
- Admin (ajoute au catalogue)
- All Employees (reçoivent)

**Étapes**:
```
1. Manager: Proposer Formation
   ↓
2. RH: Examiner & Approuver/Demander Modifications
   ↓ (Si approuvé)
3. Admin: Ajouter au Catalogue
   ↓
4. All: Formation devient disponible
```

**Utilisation**: Comprendre le cycle de proposition

---

### 3. `03_USECASE_GLOBAL.drawio`
**Titre**: Vue d'ensemble complète du système

**Portals & UC**:
- Employee Portal (6 UC)
- Manager Portal (4 UC)
- RH Portal (4 UC)
- Admin Portal (2 UC)
- Formateur Portal (2 UC)

**Total**: 18 UC + relations

**Utilisation**: Référence complète de tous les cas d'usage

---

### 4. `04_SPRINT_1_1_CU.drawio`
**Titre**: Sprint 1.1 - Configuration & Stabilization

**UC Principaux** (4):
1. Fix TypeScript Deprecation ✅
2. Add SCSS Design Tokens ✅
3. Document Power Automate Setup
4. Prepare Data Population Scripts

**UC Support** (6):
- Validate Compilation
- Check SCSS Consistency
- Run Builds
- Update Configuration
- Build Clean
- System Reports Success

**Relations**:
- Include: 1→5, 2→6, 3→7, 4→8
- Extend: 5→9, 9→10

**Statut**: ✅ COMPLETE  
**Story Points**: 10  
**Durée**: 1 jour

---

### 5. `05_SPRINT_1_2_CU.drawio`
**Titre**: Sprint 1.2 - Power Automate & Data Seeding

**UC Principaux** (8):
1. Configure W1: Session Created
2. Configure W2: Attendance Marked
3. Configure W3: Evaluation Complete
4. Configure W4: Send Certificate
5. Populate Competences List
6. Populate Sessions & Participants
7. Complete RH Access Management
8. (Support UC)

**UC Support** (5):
- Create HTTP Trigger
- Define JSON Schema
- Test Power Automate Flows
- Validate Data Integrity
- Load Employees
- Save Role Changes

**Relations**:
- Include: 1→5, 2→6, 5/6→10, 7→12/13
- Pattern: Tous PA UC incluent Create Trigger

**Statut**: ⏳ IN PROGRESS  
**Story Points**: 33  
**Durée**: 2-3 jours

---

### 6. `06_SPRINT_2_1_CU.drawio`
**Titre**: Sprint 2.1 - Documentation & Architecture

**UC Principaux** (7):
1. Create Sequence Diagrams ✅
2. Create Use Case Diagrams ✅
3. Create Component Architecture
4. Create Data Flow Diagram
5. Create Database Schema Doc
6. Document API Contracts
7. Document Service Layer

**UC Support** (3):
- Validate Diagrams Quality
- Export & Share Documentation
- Conduct Design Review

**Relations**:
- Include: Tous → 8 (Validation)
- Extend: Tous → 9 (Export/Share)
- Include: 8 → 10 (Design Review)

**Deliverables**:
- ✅ 3 diagrammes existants
- 📄 7 diagrammes à créer

**Statut**: ⏳ IN PROGRESS  
**Story Points**: 39  
**Durée**: 5 jours

---

### 7. `07_RELEASE_3_CU.drawio`
**Titre**: Release 3 - AI/BI/Automation (5 Sprints)

**Sprints & UC**:

**Sprint 3.1: Power Automate Advanced**
- Setup Advanced PA Workflows
  - Include: Create HTTP Trigger
  - Include: Configure Flow Conditions

**Sprint 3.2: Power BI Integration**
- Create Power BI Dashboards
  - Include: Configure Data Connections

**Sprint 3.3: AI & Chatbot**
- Deploy AI Chatbot
  - Include: Train ML Model

**Sprint 3.4: Advanced Analytics**
- Generate Advanced Analytics
  - Include: Create Custom Reports

**Sprint 3.5: Testing & Refinement**
- Execute Integration Tests
  - Include: Performance Testing

**Statut**: ⏳ PLANNED  
**Story Points**: 40+  
**Durée**: 17 jours

---

### 8. `08_RELEASE_4_CU.drawio`
**Titre**: Release 4 - Module Refinement (4 Sprints)

**Sprints & UC**:

**Sprint 4.1: Formation Enhancement**
- Enhance Formation Management
  - Include: Support Formation Versioning

**Sprint 4.2: Demande Workflow**
- Enhance Demande Workflow
  - Include: Implement Approval Chains

**Sprint 4.3: Catalogue Propositions**
- Manage Catalogue Propositions
  - Include: Handle Proposal Reviews

**Sprint 4.4: Advanced Features**
- Add Advanced Features
  - Include: Implement Bulk Operations
  - Extend: Advanced Filtering

**Convergence**:
- Validate All Enhancements (Point de convergence)

**Statut**: ⏳ PLANNED  
**Story Points**: 48+  
**Durée**: 15 jours

---

### 9. `09_RELEASE_5_6_CU.drawio`
**Titre**: Release 5-6 - Testing & Post-Launch (5 Sprints)

**RELEASE 5: Testing & Deployment (2 Sprints)**

**Sprint 5.1: Unit & Integration Tests**
- Perform Unit & Integration Tests
  - Include: Setup Test Automation

**Sprint 5.2: UAT & Performance**
- Execute UAT Testing
  - Include: Performance Testing
- Deploy to Production
  - Include: Smoke Testing (Post-Deploy)

**RELEASE 6: Post-Launch Support (3 Sprints)**

**Sprint 6.1: Monitoring & Optimization**
- Monitor System Performance
  - Include: Generate Alerts on Issues

**Sprint 6.2: Feedback & Improvements**
- Collect User Feedback
  - Include: Analyze & Prioritize Issues
- Implement Bug Fixes
  - Include: Release Hot Fixes

**Sprint 6.3: Phase 2 Planning**
- Plan Phase 2 Features
  - Include: Generate Enhanced Roadmap

**Statut**: ⏳ PLANNED  
**Story Points**: 60+  
**Durée**: 11 jours

---

### 10. `10_SEQUENCE_ALL_SPRINTS.drawio`
**Titre**: Sequence Diagrams - All Sprints Combined

**Participants**:
- Employee, Manager, RH, Admin, System, Power Automate

**Workflows**:
1. SPRINT 1.2: W1 Session Created Flow
2. SPRINT 2.1: Documentation Generation
3. SPRINT 3.1-3.5: Advanced Integration (Chatbot)
4. SPRINT 4.1-4.4: Bulk Operations

**Usage**: Reference pour les interactions système

---

### 11. `11_COMPREHENSIVE_CU_DETAILS.drawio`
**Titre**: Comprehensive Use Case - All Details

**Structure**:
- 5 Acteurs: Employee, Manager, RH, Admin, Formateur
- 5 Portals: Employee, Manager, RH, Admin, Formateur
- Relations: Include, Extend, Generalization

**Sections**:
1. Employee Portal (5-7 UC)
2. Manager Portal (4-5 UC)
3. RH Portal (4-5 UC)
4. Admin Portal (2-3 UC)
5. Formateur Portal (2-3 UC)

**Total**: 20+ UC avec toutes les relations

**Usage**: Documentation complète avec ALL détails

---

## 💡 Utilisation pratique

### Pour les développeurs

**Avant de coder un feature**:
1. Ouvrir le diagramme UC du sprint
2. Identifier le cas d'usage principal
3. Comprendre les `<<include>>`: ce qui est OBLIGATOIRE
4. Comprendre les `<<extend>>`: ce qui est OPTIONNEL
5. Estimer l'effort en fonction des relations

**Exemple - Sprint 1.2 - Configure W1 Workflow**:
```
1. Identifier UC: "Configure W1: Session Created"
2. Voir les includes:
   - <<include>> Create HTTP Trigger (MUST DO)
   - <<include>> Define JSON Schema (MUST DO)
3. Estimer: 2-3 heures pour tout
4. Acceptation criteria: Tous les includes doivent être complétés
```

### Pour les testeurs

**Créer les test cases**:
1. Pour chaque UC principal: créer 1+ test case
2. Pour chaque `<<include>>`: tester aussi
3. Pour chaque `<<extend>>`: tester les conditions
4. Coverage = 100% des UC + relations

**Exemple - Test UC "Submit Request"**:
```
Test 1: Normal flow
  - User submits request with all fields
  - <<include>> Validate Input → PASS
  - <<include>> Save to DB → PASS
  - Result: Request submitted

Test 2: Invalid data
  - User submits with missing fields
  - <<include>> Validate Input → FAIL
  - <<extend>> Show Error Message → TRIGGERED
  - Result: Request NOT submitted, error shown
```

### Pour les Project Managers

**Planifier les sprints**:
1. Ouvrir le diagramme Release
2. Compter les UC: ~= story points
3. Compter les includes: = effort minimum
4. Compter les extends: = effort optionnel (planifier si priorité)
5. Effort total = includes + (extends si priorité) + overhead

**Exemple - Sprint 2.1 Effort**:
```
7 UC principaux:
  - Create 5 diagrams = 5 days (core)
  - Validate & Export = 2 days (<<include>> + <<extend>>)
  - Design Review = 1 day (optional but recommended)

Total: 5-8 days (5 minimum + optionals)
Story Points: 39 = réaliste pour 5 jours
```

---

## 📚 Intégration dans la documentation

### 1. Structure de documentation

```
Project Documentation/
├── 1. Overview & Architecture
│   ├── 03_USECASE_GLOBAL.drawio (Reference)
│   └── 11_COMPREHENSIVE_CU_DETAILS.drawio (Detailed)
│
├── 2. User Workflows
│   ├── 01_SEQUENCE_DEMANDE_FORMATION.drawio
│   └── 02_SEQUENCE_PROPOSITION_CATALOGUE.drawio
│
├── 3. Sprint Planning
│   ├── 04_SPRINT_1_1_CU.drawio
│   ├── 05_SPRINT_1_2_CU.drawio
│   ├── 06_SPRINT_2_1_CU.drawio
│   ├── 07_RELEASE_3_CU.drawio
│   ├── 08_RELEASE_4_CU.drawio
│   └── 09_RELEASE_5_6_CU.drawio
│
└── 4. Technical Reference
    └── 10_SEQUENCE_ALL_SPRINTS.drawio
```

### 2. Incorporation dans Markdown

```markdown
## Sprint 1.2 - Power Automate Configuration

### Use Cases
![Sprint 1.2 UC Diagram](./diagrams/05_SPRINT_1_2_CU.drawio)

### Key Workflows
- Configure W1 Session Created
  - **Includes**: Create HTTP Trigger, Define JSON Schema
  - **Story Points**: 5
  - **Effort**: 2 days

### Testing Strategy
Based on diagram relationships:
- **Include UC**: 100% coverage REQUIRED
- **Extend UC**: Coverage based on priority
```

### 3. Export & Partage

**Exporter depuis diagrams.net**:
1. Ouvrir le .drawio dans diagrams.net
2. File → Export as → PNG/PDF/SVG
3. Inclure dans la documentation

**Recommandations**:
- UC diagrams: PNG (lossless, bon pour print)
- Sequence: PDF (permet zoom)
- Comprehensive: SVG (vectoriel, scalable)

---

## ✅ Checklist d'utilisation

- [ ] Tous les diagrammes importés dans diagrams.net
- [ ] Acteurs correctement définis pour chaque UC
- [ ] Relations `<<include>>` / `<<extend>>` validées
- [ ] Story points alignés avec les UC
- [ ] Diagrammes intégrés dans la documentation
- [ ] Équipe formée sur les conventions UML
- [ ] Diagrammes exportés en PNG/PDF pour présentation

---

## 📞 Support & Questions

**Questions fréquentes**:

**Q: Quelle est la différence entre include et extend?**  
A: `include` = obligatoire toujours, `extend` = optionnel/conditionnel

**Q: Comment compter les story points avec les relations?**  
A: Story points = UC principal. Includes = partie du parent, Extends = supplémentaire

**Q: Peut-on modifier les diagrammes?**  
A: Oui! Utiliser diagrams.net pour éditer, puis exporter

---

## 📝 Notes finales

Ces diagrammes représentent:
- ✅ **230+ Story Points** de travail
- ✅ **6 Releases** et **17 Sprints**
- ✅ **53+ jours** d'effort estimé
- ✅ **100% couverture** des cas d'usage

Ils servent de **source de vérité unique** pour:
- Planification des sprints
- Estimation d'effort
- Test coverage
- Documentation technique

**Mise à jour**: Ces diagrammes doivent être mis à jour à chaque nouveau sprint ou modification de scope.

---

**Document final**: DIAGRAMS_COMPLETE_GUIDE.md  
**Version**: 1.0  
**Dernière mise à jour**: 19 Avril 2026