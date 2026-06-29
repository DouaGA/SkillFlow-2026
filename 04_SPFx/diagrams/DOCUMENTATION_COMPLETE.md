# Documentation Complète — Diagrammes de Cas d'Utilisation
## SkillFlow AI Release 2 — Sprint 3 & Sprint 4

---

## 📊 Sprint 3 : Sessions & SkillBot

### Vue d'ensemble
**Objectif** : Planification des sessions + assistant virtuel SkillBot  
**Durée** : Avril 2026  
**Acteurs** : 4 (Admin, Formateur, Employé, Système IA)  
**User Stories** : 10 (US31-US40)

---

### 🎭 Acteurs Sprint 3

| ID | Acteur | Responsabilités |
|-----|--------|-----------------|
| **A1** | Administrateur | Crée sessions, assigne formateurs, gère refus |
| **A2** | Formateur | Accepte/refuse propositions, valide présences, consulte calendrier |
| **A3** | Employé | Consulte sessions disponibles, intéragit SkillBot |
| **A4** | Système IA (TinyLlama) | Génère réponses IA, envoie notifications auto |

---

### 📝 Cas d'Utilisation Sprint 3 (10 US)

#### Workflows principaux

**🔵 Workflow 1 : Planification de Session**

| US | Description | Acteur | Type | Lié à |
|----|-------------|--------|------|-------|
| **US31** | Planifier une nouvelle session | Admin | Principal | — |
| **US32** | Recevoir proposition d'animation | Formateur | Principal | US31 (inclus) |
| **US33** | Accepter ou rejeter proposition | Formateur | Principal | US32 |
| **US34** | Être informé d'un refus (motif) | Admin | Principal | US33 |

**Flux** : Admin crée → Formateur notifié → Accepte/Refuse → Admin averti

---

**🟣 Workflow 2 : Suivi Formateur**

| US | Description | Acteur | Type | Lié à |
|----|-------------|--------|------|-------|
| **US35** | Consulter calendrier sessions confirmées | Formateur | Principal | US33 (post-condition) |
| **US36** | Consulter liste participants inscrits | Formateur | Principal | US35 |
| **US37** | Accéder aux supports pédagogiques | Formateur | Secondaire | US36 |

**Flux** : Calendrier → Participants → Supports pédagogiques

---

**🟠 Workflow 3 : Consultation Employé**

| US | Description | Acteur | Type | Lié à |
|----|-------------|--------|------|-------|
| **US38** | Consulter calendrier sessions disponibles | Employé | Principal | — |

**Flux** : Employé visualise offre de formation

---

**🔴 Workflow 4 : Assistant SkillBot**

| US | Description | Acteur | Type | Lié à |
|----|-------------|--------|------|-------|
| **US39** | Interagir avec SkillBot | Employé + Sys IA | Principal | — |
| **US40** | Générer module de formation | Sys IA | Secondaire | US39 |

**Flux** : Question → FAQ local → Si ∅ TinyLlama → Réponse affichée

---

### 🔗 Relations Sprint 3

| Type | Source | Cible | Raison |
|------|--------|-------|--------|
| **<<include>>** | US31 | US32 | Planification déclenche notification formateur |
| **<<include>>** | US33 | US34 | Refus formateur déclenche alerte admin |
| **<<include>>** | US39 | US40 | Question SkillBot peut générer module |

---

### 📐 Diagramme UML Texte — Sprint 3

```
┌─────────────────────────────────────────────────────────┐
│         SYSTÈME SKILLFLOW - SPRINT 3                    │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │                                                  │  │
│  │   (UC31)  (UC32)  (UC33)  (UC34)               │  │
│  │   Plan    Recevr Accept   Alerter              │  │
│  │   Sesion  Prop    Prop    Refus               │  │
│  │    ◯      ◯       ◯       ◯                    │  │
│  │    ▲      ▲       ▲       ▲                    │  │
│  │    │     ╱        │       │                    │  │
│  │    └─┐─┴─┐        └───────┘                    │  │
│  │      │   │                                      │  │
│  │      │   │        (UC35)  (UC36)  (UC37)     │  │
│  │      │   │        Consult Consult Supports   │  │
│  │      │   │        Calend  Partic  Pedago     │  │
│  │      │   │         ◯       ◯       ◯         │  │
│  │      │   │         ▲       ▲       ▲         │  │
│  │      │   │         │       │       │         │  │
│  │      │   └─────────┘       └───────┘         │  │
│  │      │                                        │  │
│  │  (US38)    (US39)  (US40)                    │  │
│  │  Consult   Interag Generer                   │  │
│  │  Sesion    SkillB  Module                    │  │
│  │   ◯        ◯       ◯                         │  │
│  │   ▲        ▲       ▲                         │  │
│  │   │        │       │                         │  │
│  │   └────────┴───────┘                         │  │
│  │                                              │  │
│  └──────────────────────────────────────────────┘  │
│                                                     │
│ 👤 Admin        👤 Formateur   👤 Employé  🤖 IA  │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 📊 Sprint 4 : Demandes & OCR Certificats

### Vue d'ensemble
**Objectif** : Workflow demandes 3 niveaux + extraction OCR certificats  
**Durée** : Mai 2026  
**Acteurs** : 4 (Employé, Manager, RH, Système OCR)  
**User Stories** : 9 (US41-US49)

---

### 🎭 Acteurs Sprint 4

| ID | Acteur | Responsabilités |
|-----|--------|-----------------|
| **B1** | Employé | Soumet demandes, téléverse certificats, consulte portefeuille |
| **B2** | Manager | Valide pertinence métier (N1) |
| **B3** | RH | Valide budget (N2), valide OCR |
| **B4** | Système OCR (Tesseract) | Extrait métadonnées, calcule confiance |

---

### 📝 Cas d'Utilisation Sprint 4 (9 US)

#### Workflows principaux

**🟠 Workflow 1 : Soumission Demande**

| US | Description | Acteur | Type | Lié à |
|----|-------------|--------|------|-------|
| **US41** | Soumettre demande formation | Employé | Principal | US45 (inclus) |
| **US42** | Consulter historique demandes | Employé | Principal | — |

**Flux** : Employé remplit formulaire → Numéro suivi attribué → Manager notifié

---

**🔵 Workflow 2 : Approbation Manager (N1)**

| US | Description | Acteur | Type | Lié à |
|----|-------------|--------|------|-------|
| **US43** | Approuver/refuser demandes équipe | Manager | Principal | US45 (inclus) |

**Flux** : Manager valide pertinence → Décision prise → RH averti ou Employé refusé

---

**🟢 Workflow 3 : Approbation RH (N2)**

| US | Description | Acteur | Type | Lié à |
|----|-------------|--------|------|-------|
| **US44** | Approbation finale + Vérif budgétaire | RH | Principal | — |

**Flux** : RH vérifie budget → Approuve/rejette → Employé notifié

---

**🔴 Workflow 4 : Extraction OCR**

| US | Description | Acteur | Type | Lié à |
|----|-------------|--------|------|-------|
| **US45** | Déclencher flux approbation auto | Système | Automatique | US41, US43 |
| **US46** | Téléverser certificat (PDF/image) | Employé | Principal | US47 (inclus) |
| **US47** | Analyser certificat par OCR | Système OCR | Automatique | US48 (extend) |
| **US48** | Valider données OCR manuellement | RH | Conditionnelle | US47 (si score <80%) |
| **US49** | Consulter portefeuille compétences | Employé | Principal | — |

**Flux** : Upload → OCR extraction → Si confiance ✓ validation auto → Portefeuille mis à jour  
**Alt** : Si confiance faible → File validation manuelle RH → Validation → Portefeuille

---

### 🔗 Relations Sprint 4

| Type | Source | Cible | Condition |
|------|--------|-------|-----------|
| **<<include>>** | US41 | US45 | Soumission déclenche flux approbation |
| **<<include>>** | US43 | US45 | Approbation manager déclenche flux |
| **<<include>>** | US46 | US47 | Téléversement déclenche OCR auto |
| **<<extend>>** | US47 | US48 | Si score OCR < 80% → validation manuelle |

---

### 📐 Diagramme UML Texte — Sprint 4

```
┌────────────────────────────────────────────────────────────┐
│         SYSTÈME SKILLFLOW - SPRINT 4                       │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │                                                     │  │
│  │ (US41)  (US42)  (US45)                            │  │
│  │ Submit  Histor  Trigger                           │  │
│  │  ◯      ◯       ◯  (automatique)                  │  │
│  │  ▲      ▲       ▲                                 │  │
│  │  │      │       ▲                                 │  │
│  │  └──────┘       │                                 │  │
│  │                 │                                 │  │
│  │  (US43)─ ─ ─ ─ ─┘                                │  │
│  │  Approv  (include)                               │  │
│  │  Mgr ◯                                            │  │
│  │   ▲                                               │  │
│  │   │                  (US44)                      │  │
│  │   └──────────────────Approv RH + Budget ◯       │  │
│  │                       ▲                          │  │
│  │   (US46)  (US47)  (US48)                        │  │
│  │   Upload  OCR     Validat                       │  │
│  │   ◯ ────→ ◯ ─ ─ ─→ ◯ (extend)                 │  │
│  │   ▲       ▲       ▲                             │  │
│  │   └───────┘       │                             │  │
│  │                   │                             │  │
│  │   (US49)  (si score < 80%)                     │  │
│  │   Portefeuille ◯  ─ ─ ─ ─ ─ ─                 │  │
│  │   ▲                                            │  │
│  │   │                                            │  │
│  │   └────────── validation manuelle RH          │  │
│  │                                                │  │
│  └─────────────────────────────────────────────────┘  │
│                                                        │
│ 👤 Employé  👤 Manager  👤 RH   🤖 OCR             │
│                                                        │
└────────────────────────────────────────────────────────┘
```

---

## ✅ Résumé Complet

| Élément | Sprint 3 | Sprint 4 | Total |
|---------|----------|----------|-------|
| **Acteurs** | 4 | 4 | 8 |
| **Cas d'utilisation** | 10 US | 9 US | 19 US |
| **Include relations** | 2 | 3 | 5 |
| **Extend relations** | 0 | 1 | 1 |
| **Workflows** | 4 | 4 | 8 |

---

*Documentation générée 3 mai 2026 — Conforme spécifications SkillFlow Release 2*
