# 📊 SPRINT 2 - DIAGRAMME DE CAS D'USAGE DÉTAILLÉ
## Budget + Sessions + Certificats

**Date**: 21 Avril 2026  
**Version**: 1.0  
**État**: ✅ Complet  

---

## 📑 TABLE DES MATIÈRES

1. [Vue Globale du Diagramme](#vue-globale)
2. [Module Budget (Release 4)](#module-budget)
3. [Module Sessions (Release 5)](#module-sessions)
4. [Module Certificats (Release 6)](#module-certificats)
5. [Relations Inter-Modules](#relations-inter-modules)
6. [Matrice Acteurs-CU](#matrice-acteurs-cu)
7. [Dépendances et Flux](#flux-principal)

---

## 🎯 Vue Globale du Diagramme {#vue-globale}

Ce diagramme de cas d'usage détaille les 3 modules critiques de Sprint 2:

```
┌─────────────────────────────────────────────────────────────┐
│ SkillFlow - Gestion Formation Avancée (Sprint 2)            │
├─────────────────────┬───────────────────┬─────────────────┤
│ 💰 BUDGET           │ 📅 SESSIONS       │ 🎓 CERTIFICATS  │
│ (Release 4)         │ (Release 5)       │ (Release 6)     │
├─────────────────────┼───────────────────┼─────────────────┤
│ • Consulter         │ • Créer           │ • Générer       │
│ • Modifier          │ • Modifier        │ • Valider       │
│ • Vérifier          │ • Consulter       │ • Modifier      │
│ • Rapports          │ • Gérer Part.     │ • Distribuer    │
│ • ROI               │ • Présence        │ • Consulter     │
│                     │ • Évaluer         │                 │
└─────────────────────┴───────────────────┴─────────────────┘
```

**Acteurs Impliqués**:
- 👤 **Employé**: Consulte budget et certificats
- 👨‍💼 **Manager**: Valide et consulte
- 👩‍💼 **Responsable RH**: Gère tous les modules
- 🔐 **Administrateur**: Supervision et archivage

---

## 💰 MODULE BUDGET (Release 4) {#module-budget}

### 📋 Cas d'Usage Primaires

#### B1: Consulter Allocation Budget
```
Titre: Consulter Allocation Budget
Acteurs: Employé, Manager, RH
Description: Afficher l'allocation budgétaire globale et par formation
Précondition: Utilisateur authentifié
Post-condition: Budget affiché avec détails
Relations:
  └─ <<include>> Vérifier Contraintes Budget (B3)
  
Flux Principal:
  1. Acteur demande à consulter son budget
  2. Système récupère données SharePoint
  3. Calcul du budget restant
  4. Affichage détaillé
  5. Optionnel: Télécharger rapport
```

#### B2: Modifier Allocation Budget
```
Titre: Modifier Allocation Budget
Acteurs: RH, Administrateur
Description: Ajuster les allocations budgétaires
Précondition: Allocation existe
Post-condition: Budget mis à jour dans SharePoint
Relations:
  └─ <<extend>> Vérifier Contraintes Budget (B3)
  
Flux Principal:
  1. RH accède à la gestion du budget
  2. Sélectionne allocation à modifier
  3. Saisit nouveau montant
  4. Système vérifie contraintes
  5. Confirmation et sauvegarde
```

#### B3: Vérifier Contraintes Budget
```
Titre: Vérifier Contraintes Budget
Acteurs: Système (Automatique lors de transactions)
Description: Valider que les dépenses respectent les limites
Précondition: Transaction en cours
Post-condition: Validation Ok/Refus
Relations:
  ├─ <<include>> depuis B1 (Consulter)
  └─ <<extend>> depuis B2 (Modifier)
  
Règles Métier:
  • Budget total <= Allocation
  • Budget formation <= Limite dept
  • Solde >= 0
```

#### B4: Générer Rapports Budget
```
Titre: Générer Rapports Budget
Acteurs: RH
Description: Créer rapports détaillés d'utilisation budget
Post-condition: Rapport généré (PDF/Excel)
Relations:
  └─ <<include>> Analyser ROI (B5)
  
Formats Supportés: PDF, Excel, Power BI
Données Incluses:
  • Dépenses par formation
  • Dépenses par département
  • Evolution mensuelle
  • Budget vs Réalisé
```

### 🎓 Cas d'Usage Supportifs (Helpers)

#### B5: Analyser ROI Formation
```
Titre: Analyser ROI Formation
Acteurs: Système (inclus dans rapports)
Description: Calculer ROI (compétences acquises vs budget)
Type: <<helper>> - Inclus dans B4
Calcul: ROI = (Impact Compétences / Budget) * 100
```

---

## 📅 MODULE SESSIONS (Release 5) {#module-sessions}

### 📋 Cas d'Usage Primaires

#### S1: Créer Session Formation
```
Titre: Créer Session Formation
Acteurs: RH, Administrateur
Description: Planifier et créer nouvelle session de formation
Précondition: Formation existe dans catalogue
Post-condition: Session créée et publiée
Relations:
  ├─ <<include>> Consulter Détails Session (S3)
  ├─ <<include>> Publier Calendrier Sessions (S7)
  └─ <<depend>> Vérifier Contraintes Budget (B3)
  
Flux Principal:
  1. RH sélectionne formation
  2. Saisit date, durée, lieu
  3. Définit capacité max participants
  4. Système vérifie budget (B3)
  5. Création en SharePoint
  6. Publication calendrier
  
Données Requises:
  • Formation ID
  • Date début/fin
  • Lieu (physique/virtuel)
  • Capacité max
  • Formateur assigné
```

#### S2: Modifier Session
```
Titre: Modifier Session
Acteurs: RH
Description: Ajuster paramètres d'une session planifiée
Précondition: Session créée, date future
Post-condition: Session mise à jour
Relations:
  └─ <<extend>> Créer Session (S1)
  
Flux Principal:
  1. RH accède session
  2. Modifie paramètres autorisés
  3. Envoie notifications participants si change
  4. Mise à jour SharePoint
  
Limitations:
  ✗ Ne peut pas modifier si session en cours
  ✓ Peut ajouter/retirer salle
  ✓ Peut ajuster capacité
```

#### S3: Consulter Détails Session
```
Titre: Consulter Détails Session
Acteurs: Employé, Manager, RH
Description: Afficher informations complètes session
Post-condition: Détails affichés
Relations:
  ├─ <<include>> depuis S1 (Créer)
  └─ Acteur Employé consulte pour s'inscrire
  
Informations Affichées:
  • Titre formation
  • Date/heure/lieu
  • Durée totale
  • Formateur
  • Participants (RH only)
  • Présences (RH only)
  • Évaluations (RH only)
```

#### S4: Gérer Participants
```
Titre: Gérer Participants
Acteurs: RH
Description: Ajouter/retirer participants, gérer inscriptions
Précondition: Session créée
Post-condition: Liste participants mise à jour
Relations:
  └─ Workflow: Inscription → Confirmation → Participation

Opérations:
  • Ajouter participant
  • Retirer participant
  • Confirmer inscription
  • Générer liste présence
  • Envoyer rappels
```

#### S5: Enregistrer Présence
```
Titre: Enregistrer Présence
Acteurs: RH
Description: Valider participation réelle aux sessions
Précondition: Session terminée
Post-condition: Présence enregistrée
Relations:
  ├─ <<include>> depuis S6 (Évaluer)
  └─ <<trigger>> Générer Certificat (C1)
  
Détails:
  • Marquer présent/absent
  • Justifier absences
  • Enregistrer durée réelle
  • Trigger génération certificat automatique
```

#### S6: Évaluer Session
```
Titre: Évaluer Session
Acteurs: RH, Administrateur
Description: Collecter évaluations et noter session
Précondition: Session terminée
Post-condition: Évaluation enregistrée
Relations:
  ├─ <<include>> Enregistrer Présence (S5)
  └─ <<depend>> depuis C1 (Générer Certificat)
  
Métrique d'Évaluation:
  • Satisfaction (1-5 étoiles)
  • Qualité du contenu
  • Efficacité du formateur
  • Recommandation aux pairs
```

### 🎓 Cas d'Usage Supportifs

#### S7: Publier Calendrier Sessions
```
Titre: Publier Calendrier Sessions
Acteurs: Système
Type: <<helper>> - Inclus dans S1
Description: Mettre à disposition calendrier mise à jour
Destinataires: Tous employés
Format: SharePoint, Email, iCal
```

---

## 🎓 MODULE CERTIFICATS (Release 6) {#module-certificats}

### 📋 Cas d'Usage Primaires

#### C1: Générer Certificat
```
Titre: Générer Certificat Formation
Acteurs: RH, Système (Automatique)
Description: Créer certificat diplômant après formation réussie
Précondition: Présence enregistrée + Évaluation positive
Post-condition: Certificat généré et stocké
Relations:
  ├─ <<include>> Valider Certificat (C2)
  ├─ <<depend>> Évaluer Session (S6)
  └─ <<triggered-by>> Enregistrer Présence (S5)

Flux Automatique:
  1. Présence enregistrée (S5)
  2. Système vérifie seuils:
     - Présence >= 80%
     - Note évaluation >= 12/20
  3. Génération automatique certificat
  4. Validation par RH (C2)
  5. Signature numérique
  6. Archivage

Données sur Certificat:
  • ID unique certificat
  • Nom participant
  • Titre formation
  • Date délivrance
  • Durée formation
  • Compétences acquises
  • Signature numérique
  • Code QR validation
```

#### C2: Valider Certificat
```
Titre: Valider Certificat
Acteurs: RH
Description: Vérifier et approuver certificat généré
Précondition: Certificat généré
Post-condition: Certificat signé/rejeté
Relations:
  ├─ <<include>> depuis C1 (Générer)
  └─ Workflow: Généré → Validation → Approuvé/Rejeté

Flux:
  1. RH reçoit certificat à valider
  2. Vérifie complétude données
  3. Vérifie critères de délivrance
  4. Signe numériquement ou rejette
  5. Notifie participant

Critères Validation:
  ✓ Données complètes correctes
  ✓ Participant bien présent
  ✓ Seuils de performance atteints
  ✓ Pas de conflit de données
```

#### C3: Modifier Certificat
```
Titre: Modifier Certificat
Acteurs: Administrateur
Description: Corriger ou mettre à jour certificat existant
Précondition: Certificat validé
Post-condition: Certificat réémis
Relations:
  └─ <<extend>> Générer Certificat (C1)

Limitations:
  • Modifications restrictives
  • Traçabilité complète
  • Version antérieure conservée
  
Modifications Autorisées:
  • Correction de nom (typo)
  • Date de signature
  • Format de distribution
  • Pas de changement de contenu pédagogique
```

#### C4: Distribuer Certificat
```
Titre: Distribuer Certificat
Acteurs: RH
Description: Envoyer certificat au participant
Précondition: Certificat validé
Post-condition: Certificat reçu par participant

Flux:
  1. Certificat approuvé (C2)
  2. Téléchargement participant possible
  3. Envoi email automatique
  4. Copie dans dossier personnel
  5. Disponible portail employé

Canaux Distribution:
  • Email direct (PDF)
  • Portail SkillFlow (téléchargement)
  • Power Automate notification
  • Archive partagée RH
```

#### C5: Consulter Certificat
```
Titre: Consulter Certificat
Acteurs: Employé
Description: Afficher certificats et historique formations
Post-condition: Certificats affichés

Informations Disponibles:
  • Liste certificats (chronologie)
  • Détails par certificat
  • Téléchargement PDF
  • Partage vers LinkedIn
  • Impression
```

### 🎓 Cas d'Usage Supportifs

#### C6: Archiver Certificat
```
Titre: Archiver Certificat
Acteurs: Administrateur
Type: <<helper>> - Post-distribution
Description: Archivage pour conformité
Durée Retention: 5+ ans selon légal
Format Archive: PDF signé + métadonnées
```

---

## 🔗 RELATIONS INTER-MODULES {#relations-inter-modules}

### 1️⃣ **Budget → Sessions**

```
Dépendance: S1 (Créer Session) <<depend>> B3 (Vérifier Contraintes)

Logique:
  - Avant créer session: vérifier budget disponible
  - Dépense session = (Coût formateur + Lieu) * Nombre participants
  - Si budget insuffisant: Créer Session échoue

Règles:
  1. Budget dept >= Dépense session
  2. Budget formation >= Dépense participant
  3. Solde post-déduction >= 0
  4. Log audit de chaque vérification

Scénario d'Exception:
  - Budget insuffisant → Alerte RH
  - RH ajuste allocation (B2)
  - Réessai création session
```

### 2️⃣ **Sessions → Certificats**

```
Déclencheur: S5 (Enregistrer Présence) → C1 (Générer Certificat)

Logique:
  - Enregistrement présence = signal de fin formation
  - Système évalue automatiquement:
    * Taux de présence >= 80%
    * Score évaluation >= 12/20
  - Si critères OK: Génération certificat auto
  - Si critères NOK: Alert RH

Flux Complet:
  Session planifiée (S1)
    ↓
  Participants inscrits (S4)
    ↓
  Session dispensée
    ↓
  Présence enregistrée (S5)
    ↓
  Session évaluée (S6)
    ↓
  Certificat généré auto (C1)
    ↓
  Certificat validé (C2)
    ↓
  Certificat distribué (C4)
```

### 3️⃣ **Certificats ← Sessions (Feed-back)**

```
Dépendance: C1 (Générer Cert) <<depend>> S6 (Évaluer Session)

Information Requise de S6:
  - Note évaluation
  - Feedback participants
  - Efficacité pédagogique
  - Recommandations ajustement

Intégration:
  - Score session inclusis dans certificat
  - Statistiques évaluation visibles RH
  - Qualité formation trackée pour certifications
```

### 4️⃣ **Budget ← Sessions (Dépenses Réelles)**

```
Feedback: Sessions consommées → Dépenses actualisées dans Budget

Flux:
  Session terminée (S6)
    ↓
  Participants présents compté (S5)
    ↓
  Dépense réelle calculée
    ↓
  Budget actualisé (B1)
    ↓
  Rapports budget mis à jour (B4)
```

---

## 👥 MATRICE ACTEURS-CU {#matrice-acteurs-cu}

### Tableau Complet

| CU | Employé | Manager | RH | Admin |
|-----|---------|---------|----|----|
| **Budget** | | | | |
| B1: Consulter | ✅ | ✅ | ✅ | - |
| B2: Modifier | - | - | ✅ | ✅ |
| B3: Vérifier | - | - | ✅ | ✅ |
| B4: Rapports | - | - | ✅ | - |
| B5: ROI | - | - | ✅ | - |
| **Sessions** | | | | |
| S1: Créer | - | - | ✅ | ✅ |
| S2: Modifier | - | - | ✅ | - |
| S3: Consulter | ✅ | ✅ | ✅ | - |
| S4: Gérer Part. | - | - | ✅ | - |
| S5: Présence | - | - | ✅ | - |
| S6: Évaluer | - | - | ✅ | ✅ |
| S7: Publier Cal. | - | - | ✓ (Auto) | - |
| **Certificats** | | | | |
| C1: Générer | - | - | ✓ (Auto) | - |
| C2: Valider | - | - | ✅ | - |
| C3: Modifier | - | - | - | ✅ |
| C4: Distribuer | - | - | ✅ | - |
| C5: Consulter | ✅ | - | ✅ | - |
| C6: Archiver | - | - | - | ✅ |

**Légende**:
- ✅ = Accès complet + Actions
- ✓ (Auto) = Automatisé, suivi possible
- \- = Pas d'accès

---

## 🔄 FLUX PRINCIPAL & DÉPENDANCES {#flux-principal}

### Flux Complet: De la Formation au Certificat

```
PHASE 1: PLANIFICATION & BUDGET
  ├─ B1: RH consulte budget disponible
  ├─ B2: RH ajuste allocation si besoin
  ├─ B3: Système vérifie contraintes
  └─ ✓ Allocation finale validée

PHASE 2: CRÉATION SESSION  
  ├─ S1: RH crée session (avec vérif B3)
  ├─ S3: Système affiche détails
  ├─ S7: Calendrier publié
  └─ ✓ Session visible & disponible

PHASE 3: INSCRIPTION PARTICIPANTS
  ├─ S3: Employé consulte détails
  ├─ S4: RH gère inscriptions
  ├─ Confirmations envoyées
  └─ ✓ Cohort finalisé

PHASE 4: EXÉCUTION FORMATION
  ├─ Session dispensée par formateur
  ├─ Participants présents
  └─ ✓ Formation complétée

PHASE 5: CLÔTURE & ÉVALUATION
  ├─ S5: RH enregistre présence
  ├─ S6: Session évaluée (note, feedback)
  ├─ Seuils vérifiés (>= 80% présence, >= 12/20)
  └─ ✓ Formation validée

PHASE 6: CERTIFICATION
  ├─ C1: Certificat généré automatiquement
  ├─ C2: RH valide certificat
  ├─ C3: Corrections si besoin
  ├─ C4: Distribution participant
  └─ ✓ Certificat remis

PHASE 7: POST-FORMATION
  ├─ B1/B4: Budget actualisé dépenses réelles
  ├─ C5: Employé consulte certificat
  ├─ C6: Archivage administratif
  └─ ✓ Formation complète
```

### Dépendances Critiques

```
Ordre Logique Strict:
  S1 Créer Session
    → Requires B3 Vérifier Budget
    → Requires S7 Publier Calendrier
    
S5 Enregistrer Présence
    → Requires S4 Gérer Participants (list)
    → Triggers C1 Générer Certificat
    
C1 Générer Certificat
    → Requires S6 Évaluer Session (note)
    → Requires S5 Présence >= 80%
    
C4 Distribuer Certificat
    → Requires C2 Valider Certificat
    → Updates B1 Budget (dépenses réelles)
```

---

## 📊 POINTS CLÉS DE LIVRAISON

### ✅ Éléments du Diagramme

1. **3 Modules Cohésifs**: Budget (4 CU) + Sessions (6 CU) + Certificats (5 CU)
2. **4 Acteurs Distincts**: Employé, Manager, RH, Admin avec permissions claires
3. **Relations UML Complètes**:
   - `<<include>>` pour dépendances obligatoires
   - `<<extend>>` pour extensions optionnelles
   - Dépendances cross-module explicites
4. **Flux Métier Réaliste**: De la planification à l'archivage
5. **Traçabilité**: Chaque CU a préconditions/postconditions

### 🎯 Utilisation du Diagramme

- **Développement Frontend**: Identifier écrans/permissions par acteur
- **Backend/APIs**: Définir endpoints et validations pour chaque CU
- **Tests**: Scénarios de test basés sur relations
- **Documentation**: Reference pour onboarding équipe
- **Validation Client**: Confirmer compréhension métier

---

## 📚 FICHIERS ASSOCIÉS

- **Diagramme DrawIO**: `12_SPRINT_2_BUDGET_SESSIONS_CERTIFICATS_DETAILLE.drawio`
- **Diagramme Mermaid**: Intégré dans ce document
- **Backlog Détaillé**: `BACKLOG_PAR_MODULES.md`
- **Architecture**: `ARCHITECTURE_RECOMMANDATIONS.md`

---

## ✏️ NOTES ET OBSERVATIONS

### Points à Valider avec le Client

1. ✓ Seuils de certification (80% présence, 12/20 évaluation)
2. ✓ Permissions Manager (consulter détails sessions?)
3. ✓ Automatisation génération certificats ou manuel?
4. ✓ Archivage durée légale vs besoin métier

### Améliorations Futures

- [ ] Ajouter CU "Demander Exception Budget"
- [ ] Ajouter CU "Réévaluer Session"
- [ ] Intégrer "Certificats Partiels" (modules)
- [ ] Cross-module Analytics

---

**Créé par**: Système SkillFlow  
**Dernière mise à jour**: 21 Avril 2026  
**Validation**: En attente approbation PO