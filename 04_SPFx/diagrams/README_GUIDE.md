# Guide Complet — Diagrammes UML Sprint 3 & Sprint 4
## SkillFlow AI — Release 2

---

## 📦 Contenu livré

```
diagrams/
├── DOCUMENTATION_COMPLETE.md          ← Spécifications détaillées (LISEZ D'ABORD)
├── sprint3_cas_utilisation.drawio     ← Diagramme UML Sprint 3 (éditable)
├── sprint4_cas_utilisation.drawio     ← Diagramme UML Sprint 4 (éditable)
├── README_GUIDE.md                     ← Ce fichier
└── README_DIAGRAMMES.md                ← Résumé rapide
```

---

## 🚀 Utilisation

### Ouvrir les diagrammes

1. **Dans diagrams.net (gratuit, en ligne)**
   - Aller sur [app.diagrams.net](https://app.diagrams.net)
   - `File` → `Open` → Sélectionner `sprint3_cas_utilisation.drawio`
   - Les diagrammes se chargent et sont entièrement éditables

2. **Ou directement dans VS Code**
   - Installer extension "Draw.io Integration"
   - Double-clic sur le fichier `.drawio`
   - Édition directe avec sync

---

## 📊 Sprint 3 — Sessions & SkillBot

### Vue générale
- **10 cas d'utilisation** (US31-US40)
- **4 acteurs** : Administrateur, Formateur, Employé, Système IA
- **2 workflows connexes** : Planification → Suivi → Consultation → SkillBot

### Éléments du diagramme

```
┌─────────────────── SYSTÈME SKILLFLOW SPRINT 3 ─────────────────────┐
│                                                                      │
│  👤 Administrateur  →  US31 (Planifier)  ───include───→  US32      │
│                                                                      │
│  👤 Formateur  →  US32 (Recevoir)  →  US33 (Accepter/Rejeter)     │
│                    ↓                    ↓                           │
│                  US34 (Alerter Admin)  US35 (Calendrier)           │
│                                         ↓                           │
│                                    US36 (Participants) → US37       │
│                                                                      │
│  👤 Employé  →  US38 (Calendrier disponible)  →  US39 (SkillBot)  │
│                                                      ↓              │
│                                                  US40 (Générer)     │
│                                                      ↑              │
│  🤖 Système IA  ────────────────── (support IA) ────┘             │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

### US par workflow

| # | Workflow | US | Description | Priorité |
|----|----------|-----|------------|----------|
| **1** | Planification | US31 | Créer session | P0 |
| | | US32 | Notifier formateur | P0 |
| | | US33 | Accepter/refuser | P0 |
| | | US34 | Alerter admin | P0 |
| **2** | Suivi Formateur | US35 | Consulter calendrier | P0 |
| | | US36 | Consulter participants | P1 |
| | | US37 | Accéder supports | P1 |
| **3** | Consultation Employé | US38 | Calendrier disponible | P0 |
| **4** | SkillBot | US39 | Interagir chatbot | P0 |
| | | US40 | Générer module IA | P0 |

### Relations Sprint 3

| Type | Source | Cible | Signification |
|------|--------|-------|----------------|
| **<<include>>** | US31 | US32 | Planif. déclenche notification |
| **<<include>>** | US33 | US34 | Refus déclenche alerte admin |

---

## 📊 Sprint 4 — Demandes & OCR

### Vue générale
- **9 cas d'utilisation** (US41-US49)
- **4 acteurs** : Employé, Manager, RH, Système OCR
- **3 workflows connexes** : Demande → Approbations → Certificat/OCR

### Éléments du diagramme

```
┌─────────────────── SYSTÈME SKILLFLOW SPRINT 4 ─────────────────────┐
│                                                                      │
│  👤 Employé  →  US41 (Soumettre)  ───include───→  US45 (Trigger)  │
│                     ↓                              ↑                │
│              US42 (Historique)                     │                │
│                                      👤 Manager ──→  US43 (N1)    │
│                                                      ↓              │
│                          👤 RH  →  US44 (Approuver + Budget N2)    │
│                                         ↓                           │
│  👤 Employé  →  US46 (Upload Cert)  ──include──→  US47 (OCR)      │
│                     ↓                                ↓              │
│              US49 (Portefeuille)    ─extend─→  US48 (Valid. RH)   │
│                     ↑                           [si score < 80%]   │
│                     └────────────────────────────┘                 │
│                                                                      │
│  🤖 Système OCR  ─────────────────────────────────────────→        │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

### US par workflow

| # | Workflow | US | Description | Priorité |
|----|----------|-----|------------|----------|
| **1** | Soumission | US41 | Soumettre demande | P0 |
| | | US42 | Consulter historique | P0 |
| **2** | Approbation Manager (N1) | US43 | Approuver/refuser | P0 |
| **3** | Approbation RH (N2) | US44 | Approbation finale + Budget | P0 |
| **4** | Automatisation | US45 | Déclencher flux (auto) | P0 |
| **5** | Certificat/OCR | US46 | Téléverser certificat | P0 |
| | | US47 | Analyser OCR (auto) | P0 |
| | | US48 | Valider manuellement (si besoin) | P0 |
| | | US49 | Consulter portefeuille | P1 |

### Relations Sprint 4

| Type | Source | Cible | Signification |
|------|--------|-------|----------------|
| **<<include>>** | US41 | US45 | Soumission déclenche flux appro. |
| **<<include>>** | US43 | US45 | Appro. Manager déclenche flux |
| **<<include>>** | US46 | US47 | Upload déclenche OCR auto |
| **<<extend>>** | US47 | US48 | Si score < 80% → validation manuelle |

---

## ✅ Checklist Complétion

- ✅ **10 US Sprint 3** (US31-US40) présents et nommés
- ✅ **9 US Sprint 4** (US41-US49) présents et nommés
- ✅ **4 acteurs Sprint 3** (Admin, Formateur, Employé, Sys IA)
- ✅ **4 acteurs Sprint 4** (Employé, Manager, RH, Sys OCR)
- ✅ **5 relations include** documentées
- ✅ **1 relation extend** (US47→US48 conditionnel)
- ✅ **Texte en français simplifié** (pas d'accents pour XML)
- ✅ **Couleurs cohérentes** par flux/acteur
- ✅ **System boundaries** clairement délimitées
- ✅ **Associations acteurs→UC** toutes connectées

---

## 🔧 Édition et Personnalisation

### Ajouter une US

1. Ouvrir le fichier dans diagrams.net
2. Clic droit → `Add` → `Ellipse`
3. Taper le texte (ex: "US50: Mon cas")
4. Définir couleur dans Properties (remplissage)
5. Connecter aux acteurs/UC via arêtes

### Modifier une relation

- **Include** : Arête pointillée bleue `<<include>>`
- **Extend** : Arête pointillée mauve `<<extend>>`
- Ajouter label : Double-clic sur l'arête

### Exporter

- **PNG** : File → Export as → PNG
- **PDF** : File → Export as → PDF
- **SVG** : File → Export as → SVG

---

## 📚 Références

**Documentation détaillée** → Voir `DOCUMENTATION_COMPLETE.md`

**Spécifications originales** → Document LaTeX Release 2, Chapitre 4

**Format** :
- Diagrammes UML conforme notation standard
- XML DrawIO validé (UTF-8, & échappés)
- Texte simplifié (aucun accent problématique)

---

## 🎓 Ressources Utiles

- [Tutoriel UML Use Case](https://www.tutorialspoint.com/uml/uml_usecase_diagram.htm)
- [Notation include/extend](https://www.visual-paradigm.com/guide/uml-unified-modeling-language/what-is-use-case-diagram/#include-and-extend)
- [drawio Documentation](https://www.diagrams.net/doc/)

---

*Diagrammes créés 3 mai 2026 — SkillFlow AI v2.0 Release*
*Support : Lisez DOCUMENTATION_COMPLETE.md pour spécifications exhaustives*
