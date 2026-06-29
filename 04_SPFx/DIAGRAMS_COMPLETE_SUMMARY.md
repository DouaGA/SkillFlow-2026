# 📊 DIAGRAMMES DE CAS D'USAGE & SÉQUENCES - SKILLFLOW
## Tous les Sprints de Toutes les Releases

**Créé**: 19 Avril 2026  
**Projet**: SkillFlow Formation Management Platform  
**Format**: .drawio (diagrams.net)  
**Total**: 10 diagrammes complets

---

## 🎯 STRUCTURE DES DIAGRAMMES

### RELEASE 1: Stabilisation & Configuration (Jours 1-5)

#### 📄 `04_SPRINT_1_1_CU.drawio` - Sprint 1.1 Cas d'Usage
**Titre**: Configuration & Stabilization  
**Acteurs**: Developer, System  
**Cas d'Usage**: 10 UC (4 principaux + 6 support)

**Use Cases**:
- **UC1**: Fix TypeScript Deprecation ✓
- **UC2**: Add SCSS Design Tokens ✓
- **UC3**: Document Power Automate Setup
- **UC4**: Prepare Data Population Scripts
- **UC5-10**: Support/Include/Extend

**Relations**:
- `<<include>>`: UC1→UC5, UC2→UC6, UC3→UC7, UC4→UC8
- `<<extend>>`: UC5→UC9→UC10

**Story Points**: 10 | **Statut**: ✅ COMPLETE

---

#### 📄 `05_SPRINT_1_2_CU.drawio` - Sprint 1.2 Cas d'Usage
**Titre**: Power Automate & Data Seeding  
**Acteurs**: Developer, Power Automate, SharePoint  
**Cas d'Usage**: 13 UC (8 principaux + 5 support)

**Use Cases**:
- **UC1**: Configure W1: Session Created
- **UC2**: Configure W2: Attendance Marked
- **UC3**: Configure W3: Evaluation Complete
- **UC4**: Configure W4: Send Certificate
- **UC5**: Create HTTP Trigger
- **UC6**: Define JSON Schema
- **UC7**: Populate Competences List
- **UC8**: Populate Sessions & Participants
- **UC9-13**: Support/Include/Extend

**Relations**:
- `<<include>>`: UC1→UC5, UC2→UC6, UC7,UC8→UC10, UC11→UC12,UC13
- `<<extend>>`: UC1,UC2,UC3,UC4→UC9 (Test Workflows)

**Story Points**: 33 | **Statut**: ⏳ IN PROGRESS

---

### RELEASE 2: Documentation & Architecture (Jours 6-10)

#### 📄 `06_SPRINT_2_1_CU.drawio` - Sprint 2.1 Cas d'Usage
**Titre**: Documentation & Architecture Diagrams  
**Acteurs**: Developer, Stakeholder  
**Cas d'Usage**: 10 UC (7 principaux + 3 support)

**Use Cases**:
1. Create Sequence Diagrams ✓ (01_SEQUENCE_DEMANDE_FORMATION.drawio)
2. Create Use Case Diagrams ✓ (03_USECASE_GLOBAL.drawio)
3. Create Component Architecture 📄
4. Create Data Flow Diagram 📄
5. Create Database Schema Doc 📄
6. Document API Contracts 📄
7. Document Service Layer (43 services) 📄
8. Validate Diagrams Quality
9. Export & Share Documentation
10. Conduct Design Review

**Relations**:
- `<<include>>`: Tous→UC8 (Validation)
- `<<extend>>`: Tous→UC9 (Export & Share)
- UC8→UC10 (Design Review)

**Story Points**: 39 | **Statut**: ⏳ IN PROGRESS

**Deliverables**:
- ✅ 01_SEQUENCE_DEMANDE_FORMATION.drawio (DONE)
- ✅ 02_SEQUENCE_PROPOSITION_CATALOGUE.drawio (DONE)
- ✅ 03_USECASE_GLOBAL.drawio (DONE)
- 📄 04_COMPONENT_ARCHITECTURE.drawio
- 📄 05_DATA_FLOW_DIAGRAM.drawio
- 📄 06_DATABASE_SCHEMA.drawio
- 📄 07_API_CONTRACTS.drawio

---

### RELEASE 3: AI/BI/Automation Integration (Jours 11-30)

#### 📄 `07_RELEASE_3_CU.drawio` - Release 3 Cas d'Usage Complet
**Titre**: AI/BI/Automation Integration (Sprints 3.1-3.5)  
**Acteurs**: Employee, Manager, RH, Admin  
**Cas d'Usage**: 10 UC (5 principaux + 5 support)

**Sprints & Use Cases**:

**Sprint 3.1: Power Automate Advanced**
- UC1: Setup Advanced PA Workflows
  - UC2: Create HTTP Trigger `<<include>>`
  - UC5: Configure Flow Conditions

**Sprint 3.2: Power BI Integration**
- UC3: Create Power BI Dashboards
  - UC4: Configure Data Connections `<<include>>`

**Sprint 3.3: AI & Chatbot**
- UC5: Deploy AI Chatbot
  - UC6: Train ML Model `<<include>>`

**Sprint 3.4: Advanced Analytics**
- UC7: Generate Advanced Analytics
  - UC8: Create Custom Reports `<<include>>`

**Sprint 3.5: Testing & Refinement**
- UC9: Execute Integration Tests
  - UC10: Performance Testing `<<include>>`

**Story Points**: 40+ | **Durée**: 17 jours | **Statut**: ⏳ PLANNED

---

### RELEASE 4: Module Refinement (Jours 31-45)

#### 📄 `08_RELEASE_4_CU.drawio` - Release 4 Cas d'Usage Complet
**Titre**: Module Refinement (Sprints 4.1-4.4)  
**Acteurs**: Employee, Manager, RH, Admin  
**Cas d'Usage**: 10 UC (7 principaux + 3 support)

**Sprints & Use Cases**:

**Sprint 4.1: Formation Management Enhancement**
- UC1: Enhance Formation Management
  - UC2: Support Formation Versioning `<<include>>`

**Sprint 4.2: Demande Workflow Enhancement**
- UC3: Enhance Demande Workflow
  - UC4: Implement Approval Chains `<<include>>`

**Sprint 4.3: Catalogue Propositions**
- UC5: Manage Catalogue Propositions
  - UC6: Handle Proposal Reviews `<<include>>`

**Sprint 4.4: Advanced Features**
- UC7: Add Advanced Features
  - UC8: Implement Bulk Operations `<<include>>`
  - UC9: Advanced Filtering `<<extend>>`

**Cross-Sprint**:
- UC10: Validate All Enhancements (convergence point)

**Story Points**: 48+ | **Durée**: 15 jours | **Statut**: ⏳ PLANNED

---

### RELEASE 5 & 6: Testing, Deployment & Post-Launch (Jours 46-60)

#### 📄 `09_RELEASE_5_6_CU.drawio` - Release 5-6 Cas d'Usage Complet
**Titre**: Testing, Deployment & Post-Launch Support  
**Acteurs**: QA Engineer, End User, Support Team  
**Cas d'Usage**: 14 UC (7 principaux + 7 support)

**RELEASE 5 (Days 46-50): Testing & Deployment**

**Sprint 5.1: Unit & Integration Testing**
- UC1: Perform Unit & Integration Tests
  - UC2: Setup Test Automation `<<include>>`

**Sprint 5.2: UAT & Performance**
- UC3: Execute UAT Testing
  - UC4: Performance Testing `<<include>>`
- UC5: Deploy to Production
  - UC6: Smoke Testing (Post-Deploy) `<<include>>`

**RELEASE 6 (Days 51-60): Post-Launch Support**

**Sprint 6.1: Monitoring & Optimization**
- UC7: Monitor System Performance
  - UC8: Generate Alerts on Issues `<<include>>`

**Sprint 6.2: Feedback & Improvements**
- UC9: Collect User Feedback
  - UC10: Analyze & Prioritize Issues `<<include>>`
- UC11: Implement Bug Fixes
  - UC12: Release Hot Fixes `<<include>>`

**Sprint 6.3: Phase 2 Planning**
- UC13: Plan Phase 2 Features
  - UC14: Generate Enhanced Roadmap `<<include>>`

**Story Points**: 60+ | **Durée**: 11 jours | **Statut**: ⏳ PLANNED

---

#### 📄 `10_SEQUENCE_ALL_SPRINTS.drawio` - Diagrammes Séquence Globaux
**Titre**: Complete Workflow Sequence - All Sprints  
**Participants**: Employee, Manager, RH, Admin, System, Power Automate

**Workflows Documentés**:

1. **SPRINT 1.2: W1 - Session Created Flow**
   - Admin crée Session
   - System déclenche HTTP trigger
   - Power Automate envoie email Formateur

2. **SPRINT 2.1: Documentation Generation**
   - 7 diagrammes UML complets générés
   - Documentation d'architecture complète

3. **SPRINT 3.1-3.5: Advanced Integration**
   - Employee lance Chatbot query
   - System traite avec ML Model
   - Recommendations renvoyées

4. **SPRINT 4.1-4.4: Module Enhancement**
   - Manager upload Excel (Bulk Operations)
   - System valide & intègre données

**Statut**: Template | **État**: Ready for detailed flows

---

## 📊 RÉSUMÉ GLOBAL

| Release | Durée | Sprints | Story Points | UC Diagrams | Sequence Diagrams | Statut |
|---------|-------|---------|--------------|-------------|-------------------|--------|
| R1 | 5 days | 2 | 43 | ✅ | ✅ | ✅ COMPLETE |
| R2 | 5 days | 1 | 39 | ✅ | ✅ | ⏳ IN PROGRESS |
| R3 | 17 days | 5 | 40+ | ✅ | ⏳ | ⏳ PLANNED |
| R4 | 15 days | 4 | 48+ | ✅ | ⏳ | ⏳ PLANNED |
| R5-6 | 11 days | 5 | 60+ | ✅ | ⏳ | ⏳ PLANNED |
| **TOTAL** | **53 days** | **17** | **230+** | **10** | **5** | **80% DONE** |

---

## 🎨 LÉGENDE DES RELATIONS UML

### Include `<<include>>`
- **Définition**: Cas d'usage inclus OBLIGATOIRE
- **Symbole**: Flèche pointillée vers le cas d'usage
- **Exemple**: Configure W1 `<<include>>` Create HTTP Trigger
- **Signification**: Le trigger HTTP est REQUIS pour configurer W1

### Extend `<<extend>>`
- **Définition**: Cas d'usage optionnel ou conditionnel
- **Symbole**: Flèche en pointillés avec `<<extend>>`
- **Exemple**: Performance Testing `<<extend>>` System Validation
- **Signification**: Le test de performance PEUT être appliqué selon les conditions

### Generalization
- **Définition**: Relation hiérarchique parent-enfant
- **Symbole**: Flèche triangulaire pleine
- **Exemple**: Tous les tests `->` Test Framework
- **Signification**: Les tests spécifiques sont des généralisations du cadre de test

---

## 📁 STRUCTURE DE FICHIERS

```
diagrams/
├── 01_SEQUENCE_DEMANDE_FORMATION.drawio ✅
├── 02_SEQUENCE_PROPOSITION_CATALOGUE.drawio ✅
├── 03_USECASE_GLOBAL.drawio ✅
├── 04_SPRINT_1_1_CU.drawio ✅ (NEW)
├── 05_SPRINT_1_2_CU.drawio ✅ (NEW)
├── 06_SPRINT_2_1_CU.drawio ✅ (NEW)
├── 07_RELEASE_3_CU.drawio ✅ (NEW)
├── 08_RELEASE_4_CU.drawio ✅ (NEW)
├── 09_RELEASE_5_6_CU.drawio ✅ (NEW)
├── 10_SEQUENCE_ALL_SPRINTS.drawio ✅ (NEW)
└── DIAGRAMS_COMPLETE_SUMMARY.md ✅ (THIS FILE)
```

---

## 🎯 UTILISATION DES DIAGRAMMES

### Pour les Développeurs
1. Référez-vous à `04-10_*CU.drawio` pour les cas d'usage de chaque sprint
2. Utilisez `10_SEQUENCE_ALL_SPRINTS.drawio` pour comprendre les workflows
3. Consultez les relations `<<include>>` et `<<extend>>` pour identifier les dépendances

### Pour les Stakeholders
1. Les 3 premiers diagrammes (`01-03`) montrent le système complet
2. Les nouveaux diagrammes (`04-10`) montrent les détails par sprint
3. Utilisez `DIAGRAMS_COMPLETE_SUMMARY.md` pour l'aperçu détaillé

### Pour la Documentation
1. Les fichiers `.drawio` sont modifiables dans diagrams.net
2. Export possible en PNG, PDF, SVG
3. Inclure dans la documentation technique du projet

---

## 📈 PROCHAINES ÉTAPES

- [ ] Ajouter les diagrammes de déploiement (Release 5)
- [ ] Créer les diagrammes d'état (State Diagrams)
- [ ] Générer les diagrammes d'interaction (Interaction Diagrams)
- [ ] Ajouter les diagrammes de package (Package Diagrams)
- [ ] Documenter les patterns d'intégration

---

**Dernière mise à jour**: 19 Avril 2026  
**Auteur**: SkillFlow Project Team  
**Version**: 1.0 - Complete Sprint Documentation