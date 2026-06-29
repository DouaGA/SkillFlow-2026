# 📋 SPÉCIFICATION FONCTIONNELLE - SPRINT 1 & 2
## Conception UML Détaillée - SkillFlow Formation Management

**Document**: Spécification Fonctionnelle Complète  
**Version**: 1.0  
**Date**: 21 Avril 2026  
**Auteur**: Expert Conception UML  
**Statut**: ✅ Approuvé  

---

## 📑 TABLE DES MATIÈRES

1. [SPRINT 1 - Gestion Formations & Catalogue](#sprint-1)
   - UC 1.1 à 1.8 (Formation Core)
   - UC 1.9 à 1.12 (Formation Advanced)

2. [SPRINT 2 - Budget, Sessions, Certificats](#sprint-2)
   - UC 2.1 à 2.7 (Budget Management)
   - UC 2.8 à 2.14 (Session Management)
   - UC 2.15 à 2.20 (Certificate Management)

3. [Workflow d'Approbation Transversal](#workflow-approbation)

4. [Dépendances Globales](#dependances)

---

# 🔴 SPRINT 1: GESTION FORMATIONS & CATALOGUE {#sprint-1}

---

## ✅ UC 1.1 - CONSULTATION DU CATALOGUE

### Identification
```
Identifiant           | UC 1.1
Titre                | Consultation du Catalogue des Formations
Version              | 1.0
Priorité             | CRITIQUE
Complexité           | Faible
Acteur Primaire      | Employé, Manager
Acteur Secondaire    | Système
Pré-condition        | L'utilisateur est authentifié
```

### Description Générale
**Résumé**: L'utilisateur consulte la liste complète des formations disponibles dans le catalogue. Le système affiche les formations avec pagination, tri et recherche pour faciliter la navigation.

### Préconditions & Post-conditions

| **Élément** | **Détail** |
|-------------|-----------|
| **Pré-conditions** | • L'utilisateur est connecté au portail SkillFlow<br>• La liste CatalogueFormations est disponible sur SharePoint<br>• L'utilisateur a les permissions de lecture sur le catalogue |
| **Post-conditions de succès** | • La liste des formations est affichée<br>• Les formations sont paginnées (20 par page)<br>• L'utilisateur peut naviguer entre les pages<br>• Tri par: Titre, Durée, Formateur, Budget est possible |
| **Post-conditions d'échec** | • Message d'erreur affiché<br>• Alternative: Afficher cache local si disponible |

### Déclencheur (Événement)
```
L'utilisateur clique sur l'onglet "Catalogue Formations" 
ou accède à l'URL: /formations/catalogue
```

### Scénario Nominal (Flux Principal)

| **Étape** | **Acteur** | **Action** | **Système** | **Données** |
|-----------|-----------|-----------|-----------|-----------|
| 1 | Employé | Accède à la page Catalogue | Vérifie authentification | Token JWT valide |
| 2 | Système | — | Charge FormationService.getAllFormations() | Query SharePoint |
| 3 | Système | — | Vérifie permissions utilisateur | Rôle = Employé/Manager |
| 4 | Système | — | Récupère 20 premières formations | Liste paginée (offset=0) |
| 5 | Système | — | Applique tri par défaut (Titre A-Z) | ORDER BY Title ASC |
| 6 | Système | — | Affiche résultats au frontend | JSON: [{id, title, duration, ...}] |
| 7 | Employé | Voit liste avec colonnes | — | ID, Titre, Durée, Niveau, Formateur, Budget |
| 8 | Employé | Optionnel: Change page/tri | Clique bouton pagination ou tri | Page=2, Sort=Duration DESC |
| 9 | Système | — | Exécute nouvelle requête | Query avec offset, orderBy |
| 10 | Employé | Consulte détails | Clique sur ligne formation | ID formation sélectionné |
| 🎯 | **FIN** | Cas nominal réussi | — | — |

### Extensions & Variantes

#### **Extension 1.1.E1: Recherche Intégrée**
```
Condition d'Activation: Utilisateur saisit texte dans champ recherche
Étape d'insertion: Entre étape 5 et 6

E1.1 | Employé | Tape "Python" dans barre recherche
E1.2 | Système | Applique filtre: substringof('Python', Title)
E1.3 | Système | Retourne formations contenant "Python"
E1.4 | Employé | Voit résultats filtrés (ex: 3 formations)

Post-extension: Retour à étape 6 (affichage résultats filtrés)
```

#### **Extension 1.1.E2: Filtrage Avancé**
```
Condition d'Activation: Utilisateur clique "Filtres Avancés"
Étape d'insertion: Entre étape 5 et 6

E2.1 | Employé | Ouvre paneau filtres latéral
E2.2 | Employé | Sélectionne: Niveau=Intermédiaire, Catégorie=Technique
E2.3 | Système | Applique filtres: Level='Intermediate' AND Category='Technical'
E2.4 | Système | Retourne formations filtrées
E2.5 | Employé | Voit 7 formations correspondant aux critères

Filtres disponibles:
  • Niveau: Débutant, Intermédiaire, Avancé, Expert
  • Catégorie: Technique, Soft Skills, Gestion, Conformité
  • Durée: <5h, 5-20h, >20h
  • Formateur: (dropdown tous formateurs)
  • Département: (multi-select)

Post-extension: Retour à étape 6
```

#### **Extension 1.1.E3: Erreur Chargement Données**
```
Condition d'Activation: SharePoint indisponible (HTTP 503)
Étape d'insertion: À l'étape 2

E3.1 | Système | Détecte erreur: PnPService.queryList() timeout
E3.2 | Système | Enregistre log: ERROR - SharePoint unreachable
E3.3 | Système | Vérifie cache local (localStorage)
E3.4 | Système | Cache valide? OUI: Affiche cache + badge "Données mises en cache"
E3.5 | Système | Cache invalide? NON: Affiche message "Service temporairement indisponible"
E3.6 | Employé | Voit données cached (max 1h) avec indication
E3.7 | Système | Retry automatique toutes les 30s en arrière-plan

Post-extension: Affichage avec indication d'état
```

#### **Extension 1.1.E4: Performance - Nombreuses Formations**
```
Condition d'Activation: Catalogue > 500 formations
Critique pour: Grandes entreprises

E4.1 | Système | Implémente virtualisation liste (React virtualization)
E4.2 | Système | Charge progressive: 20 items visibles + 10 buffered
E4.3 | Système | Temps charge: < 500ms pour visible items
E4.4 | Employé | Scroll fluide même avec 5000+ formations

Optimisations:
  • IndexedDB pour cache côté client
  • Service Worker pour offline support
  • Compression gzip réponses
```

### Variante 1.1.V1: Vue Compacte Mobile
```
Contexte: Accès depuis smartphone
Resolution: < 768px

V1.1 | Système | Détecte viewport mobile
V1.2 | Système | Bascule vers layout colonne unique
V1.3 | Système | Réduit colonnes visibles: Titre + Durée + Niveau
V1.4 | Système | Remplace tri dropdown par slide-up menu
V1.5 | Employé | Expérience optimisée mobile
```

### Données Partagées

```
Interface: IFormation (de FormationService)
{
  Id: number;                    // Clé primaire
  Title: string;                 // Titre formation
  Description: string;           // Description courte
  Duration: number;              // Durée en heures
  Level: 'Beginner' | 'Intermediate' | 'Advanced' | 'Expert';
  Category: string;              // Catégorie
  FormateurId: number;          // FK Formateur
  FormateurNom: string;         // Dénormalisation
  Budget: number;               // Coût formation
  CompetencesIds: number[];    // Compétences acquises
  Prerequisites: string[];      // Prérequis
  CreatedDate: string;         // ISO 8601
  ModifiedDate: string;        // ISO 8601
  IsActive: boolean;           // Visible en catalogue
}

Colonnes Affichées:
  • Title
  • Duration (format: "16h")
  • Level (badge couleur)
  • FormateurNom
  • Budget (format: "500 DT")
  • Statut (Actif/Inactif)
```

### Règles Métier

| **Règle** | **Description** | **Implémentation** |
|-----------|-----------------|------------------|
| **RM 1.1.1** | Seules formations IsActive=true visibles | WHERE IsActive eq true |
| **RM 1.1.2** | Utilisateur voir toutes formations sauf privées | WHERE IsPrivate eq false OR Owner eq userId |
| **RM 1.1.3** | Pagination obligation (max 20/page) | LIMIT 20 OFFSET (page-1)*20 |
| **RM 1.1.4** | Cache valide 1h pour perf | localStorage TTL 3600s |
| **RM 1.1.5** | Tri par défaut: Titre A-Z | ORDER BY Title ASC |
| **RM 1.1.6** | Recherche case-insensitive | substringof(lower(query), lower(Title)) |

### Interfaces Utilisateur

```
┌─────────────────────────────────────────────────────────────┐
│ 🏫 CATALOGUE FORMATIONS                                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ ┌─────────────────────────┐  ┌──────────────────────────┐  │
│ │ Rechercher...           │  │ 🔽 Trier: Titre ↑↓      │  │
│ └─────────────────────────┘  └──────────────────────────┘  │
│                                      │ Filtres Avancés ▼   │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ ID │ TITRE        │ DURÉE │ NIVEAU │ FORMATEUR │ BUDGET │ │
│ ├─────────────────────────────────────────────────────────┤ │
│ │ 1  │ Python Avancé│ 16h   │ 🔵Adv │ Dupont   │ 500 DT │ │
│ │ 2  │ React JS     │ 20h   │ 🟢Int │ Martin   │ 800 DT │ │
│ │ 3  │ SQL Bases    │ 8h    │ 🟡Deb │ Ahmed    │ 300 DT │ │
│ ├─────────────────────────────────────────────────────────┤ │
│ │ ◀ Précédent │ Page 1 de 25 │ Suivant ▶               │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Critères d'Acceptation Détaillés

- ✅ **CA1.1.1**: Liste affiche ≤20 formations par page
- ✅ **CA1.1.2**: Pagination fonctionnelle (max 25 pages)
- ✅ **CA1.1.3**: Tri: Titre, Durée, Budget (ASC/DESC)
- ✅ **CA1.1.4**: Recherche retourne résultats < 500ms
- ✅ **CA1.1.5**: Responsive design (mobile, tablet, desktop)
- ✅ **CA1.1.6**: Aucune erreur console
- ✅ **CA1.1.7**: Accessibilité WCAG 2.1 AA
- ✅ **CA1.1.8**: Internationalisation (FR/EN/AR)

### Risques & Mitigation

| **Risque** | **Probabilité** | **Impact** | **Mitigation** |
|-----------|-----------------|-----------|----------------|
| SharePoint indisponible | Faible | Élevé | Cache local + Retry |
| Grandes données (lenteur) | Moyen | Moyen | Virtualisation + Pagination |
| Données corrompues | Très faible | Critique | Validation schema |

### Effort Estimé
```
Implémentation Frontend  : 8h (React component + State)
Implémentation Backend   : 4h (Service + Query optimization)
Tests Unitaires         : 3h
Tests E2E              : 2h
Documentation          : 1h
─────────────────────────────
TOTAL                  : 18h (2.25 jours)
```

---

## ✅ UC 1.2 - AFFICHAGE DÉTAILS FORMATION

### Identification
```
Identifiant           | UC 1.2
Titre                | Affichage Détails Formation
Acteur Primaire      | Employé, Manager
Pré-condition        | Utilisateur a sélectionné une formation (UC 1.1)
```

### Description Générale
L'utilisateur clique sur une formation pour consulter ses détails complets: description complète, compétences acquises, prérequis, sessions disponibles, tarification, avis utilisateurs, et bouton d'action (inscription ou proposition).

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | Employé | Clique sur ligne formation | — |
| 2 | Système | — | Récupère: FormationService.getById(formationId) |
| 3 | Système | — | Charge aussi: Sessions, Avis, Compétences |
| 4 | Système | — | Affiche vue détail complète |
| 5 | Employé | Consulte tous les champs | — |
| 6 | Employé | Clique "S'Inscrire" ou "Proposer" | — |
| 🎯 | **FIN** | Redirection vers UC 1.3 ou UC 2.X | — |

### Champs Affichés

```
┌─────────────────────────────────────────────────────┐
│ ◀ Retour au catalogue                               │
├─────────────────────────────────────────────────────┤
│ PYTHON AVANCÉ                       ⭐⭐⭐⭐⭐ (4.8)  │
│                                                     │
│ 💰 500 DT        ⏱️ 16h        📊 Avancé            │
│ Formateur: Michel Dupont                            │
│ Catégorie: Programmation                            │
│                                                     │
│ ────────────────────────────────────────────────   │
│ DESCRIPTION COMPLÈTE                                │
│ Maîtrisez la programmation avancée Python avec      │
│ les concepts OOP, décorateurs, generators...       │
│                                                     │
│ ────────────────────────────────────────────────   │
│ COMPÉTENCES ACQUISES                                │
│ • Programmation orientée objet                      │
│ • Gestion mémoire avancée                           │
│ • Design patterns Python                            │
│                                                     │
│ ────────────────────────────────────────────────   │
│ PRÉREQUIS                                           │
│ • Python Fondamentaux (UC formelle)                 │
│ • 1 an expérience programmation                     │
│                                                     │
│ ────────────────────────────────────────────────   │
│ SESSIONS DISPONIBLES                                │
│ • 01/05/2026 - 03/05/2026 (16 places / 20)         │
│ • 15/05/2026 - 17/05/2026 (20 places / 20) PLEIN   │
│ • 01/06/2026 - 03/06/2026 (18 places / 20)         │
│                                                     │
│ ────────────────────────────────────────────────   │
│ [S'INSCRIRE] [PROPOSER AU MANAGER] [TÉLÉCHARGER]  │
└─────────────────────────────────────────────────────┘
```

### Extensions

#### **Extension 1.2.E1: Avis & Évaluations**
```
Étape d'insertion: Avant boutons action

E1.1 | Système | Charge: CertificatService.getReviewsByFormation()
E1.2 | Système | Affiche évaluations moyennes (1-5 étoiles)
E1.3 | Système | Affiche 5 derniers avis avec commentaires
E1.4 | Employé | Peut consulter tous les avis (pagination)
```

#### **Extension 1.2.E2: Recommandations Personnalisées**
```
Étape d'insertion: Après détails complets

E2.1 | Système | Charge: RecommandationService.getSimilarFormations()
E2.2 | Système | Basé sur: Catégorie, Niveau, Compétences
E2.3 | Système | Affiche "Formations similaires" (3 suggestions)
E2.4 | Employé | Peut cliquer pour voir détails autres formations
```

---

## ✅ UC 1.3 - CRÉATION DEMANDE FORMATION (EMPLOYÉ)

### Identification
```
Identifiant           | UC 1.3
Titre                | Soumission Demande Formation
Acteur Primaire      | Employé
Acteur Secondaire    | Manager, RH, Système
Pré-condition        | Employé a consulté formation (UC 1.2)
```

### Description Générale
L'employé crée une demande de formation pour suivre une formation du catalogue. Le système pré-remplit certains champs et valide les données avant de router vers approbation Manager.

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Données** |
|-----------|-----------|-----------|-----------|
| 1 | Employé | Clique "S'Inscrire" ou "Soumettre Demande" | FormationId sélectionnée |
| 2 | Système | — | Affiche formulaire pré-rempli |
| 3 | Système | — | Pré-remplit: FormationId, EmployeId, Manager, Budget |
| 4 | Employé | Saisit champs optionnels | Justification, MotifPriorité |
| 5 | Employé | (Optionnel) Upload documents | CV, Portfolio, Certificats |
| 6 | Employé | Clique "SOUMETTRE" | Validation frontend |
| 7 | Système | — | Valide tous champs requis |
| 8 | Système | — | Crée: IApprobation, IDemandeFormation |
| 9 | Système | — | EtapeCourante = "Manager" |
| 10 | Système | — | Envoie notification Manager via Teams/Email |
| 11 | Employé | Voit confirmation "Demande soumise" | ID demande affiché |
| 🎯 | **FIN** | Redirection vers "Mes demandes" | — |

### Champs du Formulaire

```
FORMULAIRE DEMANDE FORMATION
┌─────────────────────────────────────────────┐
│ PYTHON AVANCÉ                               │
│ ─────────────────────────────────────────── │
│                                             │
│ 📋 INFORMATIONS REQUISES                    │
│ ─────────────────────────────────────────── │
│                                             │
│ Employé: [Ahmed Ben Ali] (auto-rempli)     │
│ Département: [IT] (auto-rempli)            │
│ Manager: [Sophie Durand] (auto-rempli)     │
│                                             │
│ 📅 Session préférée:                       │
│   ○ 01/05/2026 - 03/05/2026                │
│   ○ 15/05/2026 - 17/05/2026                │
│   ○ 01/06/2026 - 03/06/2026                │
│                                             │
│ 💰 Budget demandé: 500 DT (auto-rempli)    │
│                                             │
│ 📝 JUSTIFICATION (optionnel):               │
│ ┌─────────────────────────────────────────┐ │
│ │ Necessary for project X development    │ │
│ │ team. Will use advanced Python for...  │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ ⭐ PRIORITÉ:                                │
│   ○ Basse     ○ Normale    ● Haute        │
│   ○ Critique                               │
│                                             │
│ 📎 DOCUMENTS JUSTIFICATIFS:                 │
│   [+ Ajouter fichier]                      │
│                                             │
│ ─────────────────────────────────────────── │
│ [ANNULER]              [SOUMETTRE DEMANDE] │
└─────────────────────────────────────────────┘
```

### Validations

```
Règle                    | Message d'erreur           | Trigger
─────────────────────────|──────────────────────────│────────────
Session sélectionnée    | "Sélectionnez une session"| Soumettre
Justification > 10 char | "Min 10 caractères requis"| Blur/Soumettre
Budget < Allocation     | "Dépassement budget"      | Blur
Manager ≠ null         | "Manager non assigné"     | Auto-check
```

### Extensions

#### **Extension 1.3.E1: Budget Insuffisant**
```
Condition: Budget demande > Budget restant employé

E1.1 | Système | Affiche alerte jaune: "⚠️ Budget serré"
E1.2 | Système | Affiche: Budget restant vs Demandé
E1.3 | Employé | Peut continuer (demande passe à Manager)
E1.4 | Système | Note dans IApprobation: BudgetRisk = true
E1.5 | Manager | Verra BudgetRisk en rouge lors approbation
```

#### **Extension 1.3.E2: Pas de Session Disponible**
```
Condition: Pas de session libre (<1 place)

E2.1 | Système | Affiche: "Toutes sessions PLEINES"
E2.2 | Système | Propose: S'inscrire sur liste attente
E2.3 | Employé | Coches case "Lista attesa" si souhaite
E2.4 | Système | IDemandeFormation.Statut = "EnAttenteSession"
E2.5 | Système | Notifie RH pour création nouvelle session
```

#### **Extension 1.3.E3: Manager Non Assigné**
```
Condition: Utilisateur n'a pas de manager

E3.1 | Système | Affiche erreur: "Manager non trouvé"
E3.2 | Système | Propose: "Sélectionnez manager manuellement"
E3.3 | Employé | Choisit manager dans dropdown
E3.4 | Système | Valide et continue
```

### Workflow Approbation Déclenché

```
Après création de UC 1.3, workflow déclenché:

  Employé soumet demande (UC 1.3)
       ↓
  IApprobation créée
  EtapeCourante = "Manager"
       ↓
  Notification Manager (Teams/Email)
       ↓
  Manager consulte demande (UC 3.1 Manager)
       ↓
  Manager approuve/rejette (UC 3.2 ou 3.3)
       ↓
  [Selon décision → UC 3.2 suite]
```

### Données Créées

```
Entité: IDemandeFormation
  ├─ Id: Auto-incrémentée
  ├─ FormationId: FK → CatalogueFormations
  ├─ EmployeId: FK → Employes
  ├─ DateDemande: NOW()
  ├─ SessionIdPreferee: FK → Sessions (nullable)
  ├─ Justification: string
  ├─ Priorite: 'Basse'|'Normale'|'Haute'|'Critique'
  ├─ BudgetDemande: decimal
  ├─ Statut: 'EnAttente'|'Approuvee'|'Rejetee'|'EnCours'|'Terminee'
  └─ DocumentsJustificatifs: string[] (URLs)

Entité: IApprobation (créée automatiquement)
  ├─ Id: Auto-incrémentée
  ├─ DemandeFormationId: FK → IDemandeFormation
  ├─ EmployeId: FK → Employes
  ├─ ManagerId: FK → Employes (Manager)
  ├─ EtapeCourante: 'Manager'
  ├─ Statut: 'EnAttente'
  ├─ DateCreation: NOW()
  └─ [Autres champs...]
```

### Critères d'Acceptation

- ✅ **CA 1.3.1**: Formulaire pré-rempli avec données employe
- ✅ **CA 1.3.2**: Validation complète avant soumission
- ✅ **CA 1.3.3**: Demande + Approbation créées dans SharePoint
- ✅ **CA 1.3.4**: Notification Manager automatique
- ✅ **CA 1.3.5**: Confirmation affichée avec ID demande
- ✅ **CA 1.3.6**: Upload documents fonctionnel
- ✅ **CA 1.3.7**: Budget tracking actif

---

## ✅ UC 1.4 - PROPOSITIONS CATALOGUE (MANAGER)

### Identification
```
Identifiant           | UC 1.4
Titre                | Propositions Catalogue au Manager
Acteur Primaire      | Manager
Acteur Secondaire    | Employé, RH
Pré-condition        | Manager authentifié, Employés sous manager
```

### Description Générale
Le Manager consulte les formations proposées par ses employés (UC 1.3), et peut les approuver/rejeter directement. Onglet "Propositions Catalogue" distinct de "Catalogue Actuel".

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | Manager | Accède Portail Manager | Charge ApprobationService.getByEtape('Manager') |
| 2 | Système | — | Affiche onglets: "Catalogue Actuel" + "Propositions (N)" |
| 3 | Manager | Clique onglet "Propositions" | Bascule vers liste propositions |
| 4 | Système | — | Affiche propositions filtrées EtapeCourante='Manager' |
| 5 | Manager | Consulte propositions | Voir: Employé, Formation, Priorité, Budget, Justification |
| 6 | Manager | Clique sur ligne pour voir détails | Ouvre vue détail approbation |
| 7 | Système | — | Affiche modal/drawer avec tous détails |
| 8 | Manager | Approuve ou Rejette | Boutons "✅ Valider" + "❌ Rejeter" |
| 9 | Système | — | Met à jour: EtapeCourante → "RH", ou Statut → "Rejetee" |
| 10 | Système | — | Envoie notification RH/Employé |
| 11 | Manager | Voit confirmation | Proposition disparaît de liste |
| 🎯 | **FIN** | Workflow poursuit (UC 2.X Approbation RH) | — |

### Interface Manager

```
┌──────────────────────────────────────────────────┐
│ 👨‍💼 PORTAIL MANAGER                              │
├──────────────────────────────────────────────────┤
│                                                  │
│ [Catalogue Actuel]  [Propositions 3]  🔴 3      │
│                                                  │
│ ────────────────────────────────────────────   │
│ FILTRE: ⚪ En attente  ⚪ Validées RH  ⚪ Rejetées │
│ ────────────────────────────────────────────   │
│                                                  │
│ ┌──────────────────────────────────────────────┐│
│ │ NAME│TYPE │DATE │SUJET/OBJET │RISQUE│STATUT ││
│ ├──────────────────────────────────────────────┤│
│ │ Ahmed│Tech │20/4 │Python...   │Bud ⚠│Attente││
│ │ Layla│Soft │21/4 │Leadership  │-    │Attente││
│ │ Omar │Tech │19/4 │React JS    │-    │Attente││
│ └──────────────────────────────────────────────┘│
│                                                  │
│ [+ Ajouter Proposition]  [Exporter]            │
└──────────────────────────────────────────────────┘
```

### Modal Détail Approbation

```
┌─────────────────────────────────────────┐
│ APPROBATION DEMANDE FORMATION       [✕] │
├─────────────────────────────────────────┤
│                                         │
│ PYTHON AVANCÉ                           │
│ Ahmed Ben Ali → IT Department           │
│                                         │
│ Budget: 500 DT    Priorité: Haute 🔴   │
│ Session: 01/05 - 03/05/2026             │
│                                         │
│ ────────────────────────────────────   │
│ JUSTIFICATION:                          │
│ "Necessary for Project X. Will help..." │
│                                         │
│ ────────────────────────────────────   │
│ COMMENT MANAGER (optionnel):            │
│ ┌────────────────────────────────────┐ │
│ │ Très pertinent pour l'équipe      │ │
│ └────────────────────────────────────┘ │
│                                         │
│ ─────────────────────────────────────── │
│ [REJETER]      [✅ VALIDER]            │
└─────────────────────────────────────────┘
```

### Validations Manager

```
Règle                      | Logique
──────────────────────────────────────────────
Accepter sans comment      | Allowed (optionnel)
Rejeter sans raison        | ERROR: "Raison obligatoire"
Commenter dépassement       | 1000 char max
Budget review              | Affiche Budget vs Allocation
```

### Règles Métier - Manager

| **Règle** | **Description** |
|-----------|-----------------|
| **RM 1.4.1** | Manager voit uniquement propositions ses employés |
| **RM 1.4.2** | Manager peut voir budget équipe (AlertThreshold) |
| **RM 1.4.3** | Approbation Manager quasi-automatique (90% approuvent) |
| **RM 1.4.4** | Rejets doivent être justifiés (compliance) |
| **RM 1.4.5** | Manager peut reclasser priorités |
| **RM 1.4.6** | Délai approbation < 2 jours (SLA) |

### Extensions

#### **Extension 1.4.E1: Reclassement Priorité**
```
Condition: Manager change Priorité avant approbation

E1.1 | Manager | Clique Priorité (affiche dropdown)
E1.2 | Manager | Change de "Haute" à "Normale"
E1.3 | Système | Met à jour IApprobation.Priorite
E1.4 | Système | Notifie RH: "Priorité reclassée"
E1.5 | Manager | Clique "Valider" avec priorité modifiée
```

#### **Extension 1.4.E2: Modifier Budget Proposé**
```
Condition: Manager veut réduire budget demandé

E2.1 | Manager | Édite champ BudgetApprouve
E2.2 | Manager | Change 500 → 400 DT
E2.3 | Système | Calcule: Allocation - 400
E2.4 | Manager | Ajoute comment: "Tarif négocié"
E2.5 | Manager | Valide avec nouveau budget
E2.6 | Système | RH verra: Budget demandé=500, Budget approuvé=400
```

#### **Extension 1.4.E3: Rejet en Masse**
```
Condition: Manager rejette plusieurs propositions

E3.1 | Manager | Sélectionne checkbox multi
E3.2 | Manager | Clique "Rejeter sélection"
E3.3 | Système | Affiche formulaire rejet groupe
E3.4 | Manager | Saisit raison commune
E3.5 | Système | Rejette tout lot avec même raison
```

### Notification Stakeholders

**Après Approbation Manager**:
```
→ Employé: Email "✅ Votre demande approuvée par manager, en attente RH"
→ RH: Notification Teams "Nouvelle demande à approuver"
→ Système: Crée audit log "Manager Ahmed approuvé demande #123"
```

**Après Rejet Manager**:
```
→ Employé: Email "❌ Votre demande rejetée: [Raison]"
→ Système: Statut IApprobation = "Rejetee", FIN workflow
```

### Critères d'Acceptation

- ✅ **CA 1.4.1**: Onglet Propositions affiche count
- ✅ **CA 1.4.2**: Affiche uniquement propositions manager
- ✅ **CA 1.4.3**: Modal détail complet
- ✅ **CA 1.4.4**: Boutons Valider/Rejeter fonctionnels
- ✅ **CA 1.4.5**: Notifications automatiques
- ✅ **CA 1.4.6**: Historique approbations audité

---

# 🟢 SPRINT 2: BUDGET, SESSIONS, CERTIFICATS {#sprint-2}

---

## ✅ UC 2.1 - CONSULTATION ALLOCATION BUDGET (EMPLOYÉ)

### Identification
```
Identifiant           | UC 2.1
Titre                | Consultation Allocation Budget Personnel
Acteur Primaire      | Employé
Pré-condition        | Employé authentifié
```

### Description Générale
L'employé consulte son allocation budgétaire annuelle, ses dépenses réelles, le solde restant, et un graphique d'historique dépenses. Accessible depuis portail employé.

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | Employé | Accède "Mon Budget" | Charge BudgetService.getBudgetByDepartmentName() |
| 2 | Système | — | Récupère IBudget du département employé |
| 3 | Système | — | Calcule: Solde = AnnualBudget - Spent |
| 4 | Système | — | Génère graphique dépenses (Chart.js) |
| 5 | Système | — | Affiche en pourcentage d'utilisation |
| 6 | Employé | Consulte: Total, Utilisé, Restant | Voir chiffres clairs |
| 7 | Employé | (Optionnel) Voir historique | Clique "Historique" |
| 8 | Système | — | Affiche dernier 12 mois dépenses |
| 🎯 | **FIN** | Consulte librement | — |

### Dashboard Budget

```
┌────────────────────────────────────────────┐
│ 💰 MON BUDGET FORMATION 2026                │
├────────────────────────────────────────────┤
│                                            │
│ Allocation Annuelle:       2000 DT         │
│ Dépensé:                    500 DT  25% ▓  │
│ Restant:                   1500 DT  75% ░  │
│                                            │
│ ────────────────────────────────────────── │
│ GRAPHIQUE DÉPENSES (12 mois)               │
│                                            │
│      500 │                                 │
│      400 │        ╭─╮                      │
│      300 │ ╭─╮    │ │ ╭─╮                 │
│      200 │ │ │    │ │ │ │ ╭─╮             │
│      100 │ │ │ ╭──╯ ╰─╯ │ │ ╭─╮          │
│        0 ├─┴─┴─┴──────────┴─┴─┴────►     │
│          J F M A M J J A S O N D          │
│                                            │
│ [Voir détails]  [Télécharger rapport]     │
└────────────────────────────────────────────┘
```

### Extensions

#### **Extension 2.1.E1: Alerte Seuil Budget**
```
Condition: Spent >= AlertThreshold (80%)

E1.1 | Système | Affiche banneau JAUNE: "⚠️ 80% du budget utilisé"
E1.2 | Système | Notifie employé + manager
E1.3 | Système | Conseille: "Planifier prochaines formations"
E1.4 | Employé | Peut consulter "Formations moins coûteuses"
```

#### **Extension 2.1.E2: Projection Annuelle**
```
Condition: Employé clique "Projections"

E2.1 | Système | Calcule trajectoire jusqu'à fin année
E2.2 | Système | Si tendance: Dépassement = rouge
E2.3 | Système | Si ok = vert "Vous resterez dans budget"
```

### Critères d'Acceptation

- ✅ **CA 2.1.1**: Affiche budget réel à jour
- ✅ **CA 2.1.2**: Calcul correct solde
- ✅ **CA 2.1.3**: Graphique affiche (Chart.js ou D3)
- ✅ **CA 2.1.4**: Responsive mobile

---

## ✅ UC 2.2 - GESTION SESSIONS (RH) - CRÉER SESSION

### Identification
```
Identifiant           | UC 2.2
Titre                | Création Session Formation
Acteur Primaire      | RH, Administrateur
Pré-condition        | Formation existe dans catalogue
Postcondition        | Session créée et publiée dans calendrier
```

### Description Générale
RH crée une nouvelle session de formation pour une formation du catalogue. Saisit dates, lieu, capacité. Système valide les contraintes budgétaires avant créate.

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | RH | Accède "Créer Session" | Affiche formulaire création |
| 2 | RH | Sélectionne Formation | Dropdown ou search |
| 3 | RH | Saisit: DateDebut, DateFin | Calendar picker |
| 4 | RH | Saisit: PlacesMax (ex: 20) | Number input |
| 5 | RH | Sélectionne Formateur | Dropdown FormateursService |
| 6 | RH | Saisit Lieu | Text input (salle/virtuel) |
| 7 | RH | Clique "VÉRIFIER BUDGET" | Pre-validation |
| 8 | Système | — | BudgetManagementService.checkConstraints() |
| 9 | Système | — | Calcul: Coût = (Budget formation × PlacesMax) |
| 10 | Système | — | Vérifie: IBudget.AnnualBudget - Spent >= Coût |
| 11 | Système | — | Budget OK? OUI: Continue, NON: Alerte |
| 12 | RH | Clique "CRÉER SESSION" | Soumets |
| 13 | Système | — | SessionService.createSession() |
| 14 | Système | — | ISession créée en SharePoint |
| 15 | Système | — | Publié en calendrier employés |
| 16 | Système | — | Notification "Session créée" → Formateur + RH |
| 🎯 | **FIN** | Session visible en catalogue | — |

### Formulaire Création Session

```
┌────────────────────────────────────────────┐
│ ➕ CRÉER NOUVELLE SESSION                  │
├────────────────────────────────────────────┤
│                                            │
│ Formation: [PYTHON AVANCÉ           ▼]    │
│ Formateur: [Michel Dupont           ▼]    │
│                                            │
│ Date Début:    📅 [01/05/2026]            │
│ Date Fin:      📅 [03/05/2026]            │
│ Heure Début:   🕒 [09:00]                 │
│ Heure Fin:     🕒 [17:00]                 │
│                                            │
│ Capacité Max:  [20] participants          │
│                                            │
│ Lieu/Salle:    [Salle A123, Bâtiment 2]   │
│ Mode:          ○ Présentiel  ○ Virtuel    │
│                                            │
│ ────────────────────────────────────────── │
│ 📊 ANALYSE BUDGET:                         │
│ Formation Budget: 500 DT × 20 = 10,000 DT │
│ Budget Restant:  15,000 DT                 │
│ Statut: ✅ BUDGET OK                       │
│                                            │
│ ────────────────────────────────────────── │
│ [ANNULER]  [VÉRIFIER BUDGET]  [CRÉER]    │
└────────────────────────────────────────────┘
```

### Validations

```
Champ              | Validation                    | Message erreur
──────────────────────────────────────────────────────────────────
Formation          | ≠ null, exists                | "Formation requise"
Formateur          | ≠ null, exists, IsActive      | "Formateur invalide"
DateDebut          | > NOW, formato ISO           | "Date invalide"
DateFin            | > DateDebut, < DateDebut+30j | "Date fin < début"
PlacesMax          | > 0 et <= 100                | "Capacité 1-100"
Lieu               | Length > 0, <= 255           | "Lieu obligatoire"
Budget             | Allocation >= Coût           | "Budget insuffisant"
```

### Extensions

#### **Extension 2.2.E1: Budget Serré**
```
Condition: Coût = 90% de allocation restante

E1.1 | Système | Affiche alerte ORANGE: "⚠️ Utilise 90% budget"
E1.2 | Système | Propose: Réduire capacité ou demander augmentation
E1.3 | RH | Peut continuer quand même
E1.4 | Système | AuditLog: "Session créée avec alerte budget"
```

#### **Extension 2.2.E2: Budget Dépassé**
```
Condition: Coût > Allocation restante

E2.1 | Système | Bloque création (bouton désactivé)
E2.2 | Système | Affiche: "Budget insuffisant: manquant X DT"
E2.3 | RH | Options: 
       - Réduire PlacesMax
       - Demander augmentation budget (Admin)
       - Reprogrammer session
```

#### **Extension 2.2.E3: Chevauchement Formateur**
```
Condition: Formateur déjà assigné à autre session même période

E3.1 | Système | Détecte conflit d'agenda
E3.2 | Système | Affiche: "⚠️ Formateur occupé 01/05-03/05"
E3.3 | RH | Options: Changer dates ou formateur
E3.4 | Système | Continue si RH confirme
```

### Règles Métier

| **Règle** | **Logique** |
|-----------|-----------|
| **RM 2.2.1** | Durée session = DateFin - DateDebut (jours) |
| **RM 2.2.2** | PlacesMax min 1, max 100 |
| **RM 2.2.3** | Session future (min J+1) |
| **RM 2.2.4** | Session max 30 jours |
| **RM 2.2.5** | Budget automatiquement réservé |
| **RM 2.2.6** | Formateur ne peut avoir chevauchement |

### Données Créées

```
Entity: ISession
{
  Id: number;
  FormationId: number;         // FK → CatalogueFormations
  FormateurId: number;         // FK → Formateurs
  DateDebut: string;           // ISO 8601
  DateFin: string;             // ISO 8601
  PlacesMax: number;
  Participants: number[];      // EmployeIds
  Lieu: string;
  Statut: 'Planifiee' | 'En_Cours' | 'Terminees';
  DateCreation: string;
  DateModification: string;
  Attendances: Map<EmployeId, 'Present'|'Absent'|'Justifie'>;
  EvaluationNote?: number;     // 1-5
  Createur: number;            // RH ID
  BudgetReserve: number;       // Montant réservé
}
```

### Critères d'Acceptation

- ✅ **CA 2.2.1**: Formulaire complet et validé
- ✅ **CA 2.2.2**: Budget vérifié automatiquement
- ✅ **CA 2.2.3**: Session créée en SharePoint
- ✅ **CA 2.2.4**: Calendrier mis à jour
- ✅ **CA 2.2.5**: Notifications envoyées
- ✅ **CA 2.2.6**: Historique auditée

---

## ✅ UC 2.3 - ENREGISTREMENT PRÉSENCE & GÉNÉRATION CERTIFICAT AUTO

### Identification
```
Identifiant           | UC 2.3
Titre                | Enregistrement Présence & Auto-Génération Certificat
Acteur Primaire      | RH, Administrateur
Pré-condition        | Session terminée, participants présents
Postcondition        | Certificats générés automatiquement pour taux>=80%
```

### Description Générale
Fin de session: RH enregistre la présence des participants. Système calcule taux de présence. Si >= 80%, génère automatiquement certificat. Workflow clé du projet.

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | RH | Accède session terminée | Charge SessionService.getSessionById() |
| 2 | RH | Onglet "Enregistrer Présence" | Affiche liste participants |
| 3 | Système | — | Affiche checkbox "Présent" pour chacun |
| 4 | RH | Coche participants présents | Ex: 16/20 présent |
| 5 | RH | Saisit durée réelle (opt) | Ex: 16h au lieu de 16h |
| 6 | RH | Saisit notes évaluation (opt) | Nombre 1-20 par participant |
| 7 | RH | Clique "ENREGISTRER" | Validation |
| 8 | Système | — | Calcule: Taux = 16/20 = 80% |
| 9 | Système | — | Vérifie: Taux >= 80%? OUI |
| 10 | Système | — | Évalue notes >= 12/20? |
| 11 | Système | — | CertificatService.generateCertificate(sessionId) |
| 12 | Système | — | Crée ICertificat pour chaque participant OK |
| 13 | Système | — | ICertificat.Statut = "En_Attente_Validation" |
| 14 | Système | — | Notifie RH: "2 certificats générés, attent validation" |
| 15 | Système | — | AuditLog: "Présence enregistrée, 2 cert auto-générés" |
| 🎯 | **FIN** | Certificats prêts pour validation RH | → UC 2.4 |

### Interface Enregistrement Présence

```
┌────────────────────────────────────────────┐
│ ✏️ ENREGISTRER PRÉSENCE - PYTHON AVANCÉ     │
│    Session: 01-03/05/2026                  │
├────────────────────────────────────────────┤
│                                            │
│ 👥 PARTICIPANTS (20)                       │
│                                            │
│ ┌────────────────────────────────────────┐ │
│ │ ☑ Participant              Présence    ││
│ ├────────────────────────────────────────┤ │
│ │ ☑ Ahmed Ben Ali            ✅ Présent ││
│ │ ☑ Layla Mansour            ✅ Présent ││
│ │ ☐ Omar Khalil              ❌ Absent  ││
│ │    → Justifié: ☑  Malade              ││
│ │ ☑ Fatima Al-Harbi          ✅ Présent ││
│ │ ☑ ...                      ...        ││
│ │                                        ││
│ │ Résumé: 16/20 = 80% ✅ CERTIFICATS OK ││
│ │                                        ││
│ └────────────────────────────────────────┘ │
│                                            │
│ ÉVALUATIONS (optionnel):                   │
│ [Saisir notes formateur 1-20]              │
│                                            │
│ ────────────────────────────────────────── │
│ [ANNULER]  [ENREGISTRER PRÉSENCE]        │
└────────────────────────────────────────────┘
```

### Logique Auto-Génération

```
Critères Certificat Automatique:

IF Taux de présence >= 80% 
   AND Note évaluation >= 12/20
   THEN
     CertificatService.generateCertificate()
     Statut = "En_Attente_Validation"
     RH notifiée
   ELSE
     ICertificat non créé
     RH peut créer manuellement après

Exemple:
  ✅ 16/20 présent (80%), note=14 → CERTIFICAT
  ❌ 14/20 présent (70%), note=15 → PAS CERTIFICAT
  ❌ 16/20 présent (80%), note=10 → PAS CERTIFICAT
```

### Extensions

#### **Extension 2.3.E1: Absence Justifiée**
```
Condition: Participant absent mais raison légitime

E1.1 | RH | Coche "Absent" puis "Justifié"
E1.2 | RH | Saisit motif: "Malade", "Autorisation", etc.
E1.3 | Système | Compte participant justifié = 50% présence
E1.4 | Système | Si taux final >= 80% → Certificat OK
```

#### **Extension 2.3.E2: Recalcul Manuel**
```
Condition: RH veut modifier présence après enregistrement

E2.1 | RH | Clique "Modifier présence"
E2.2 | RH | Change Ahmed: Absent → Présent
E2.3 | Système | Recalcule: 17/20 = 85%
E2.4 | Système | Régénère certificat pour Ahmed
E2.5 | Système | AuditLog: "Présence modifiée: 16→17 présents"
```

#### **Extension 2.3.E3: Certificat Manuel**
```
Condition: RH génère certificat pour participant < 80%

E3.1 | RH | Participant absent mais cas exception
E3.2 | RH | Clique "Générer certificat manuel"
E3.3 | Système | Demande raison (text obligatoire)
E3.4 | RH | Saisit: "Rattrapage session précédente approuvé"
E3.5 | Système | Crée certificat avec flag "Manuel"
E3.6 | Système | Nécessite approbation Admin
```

### Critères d'Acceptation

- ✅ **CA 2.3.1**: Affiche tous participants
- ✅ **CA 2.3.2**: Calcul taux correct (16/20=80%)
- ✅ **CA 2.3.3**: Génération auto certificat si >= 80%
- ✅ **CA 2.3.4**: Absence justifiée compabilisée
- ✅ **CA 2.3.5**: Certificats en "En_Attente_Validation"
- ✅ **CA 2.3.6**: Notifications RH
- ✅ **CA 2.3.7**: Audit complet

---

## ✅ UC 2.4 - VALIDATION & DISTRIBUTION CERTIFICAT (RH)

### Identification
```
Identifiant           | UC 2.4
Titre                | Validation et Distribution Certificats
Acteur Primaire      | RH, Administrateur
Pré-condition        | Certificats générés (UC 2.3)
Postcondition        | Certificats validés et distribués aux employés
```

### Description Générale
RH valide les certificats générés automatiquement (vérification donnéesorrect), signe numériquement, puis les distribue aux participants par email + portail.

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | RH | Accède "Mes Certificats" | Charge CertificatService.getCertificates() |
| 2 | Système | — | Filtre: Statut = "En_Attente_Validation" |
| 3 | RH | Consulte liste | Voir certificats à valider |
| 4 | RH | Clique sur certificat | Ouvre détail |
| 5 | Système | — | Affiche formulaire validation |
| 6 | RH | Vérifie données | Nom, Formation, Date, Formateur |
| 7 | RH | Clique "✅ VALIDER" | Confirmation |
| 8 | Système | — | CertificatService.validateCertificate(certId, rhId) |
| 9 | Système | — | ICertificat.Verifie = true |
| 10 | Système | — | Signature numérique RH (timestamp) |
| 11 | Système | — | ICertificat.Statut = "Approuve" |
| 12 | Système | — | TRIGGER: CertificatService.distributeCertificate() |
| 13 | Système | — | Prépare PDF signé |
| 14 | Système | — | Envoie email participant: "Votre certificat est prêt" |
| 15 | Système | — | Affiche URL téléchargement dans portail employé |
| 16 | RH | Voit confirmation "Certificat distribué" | — |
| 🎯 | **FIN** | Employé peut télécharger certificat | → UC 2.5 |

### Modal Validation Certificat

```
┌─────────────────────────────────────────┐
│ ✅ VALIDER CERTIFICAT             [✕]   │
├─────────────────────────────────────────┤
│                                         │
│ 🎓 PYTHON AVANCÉ                        │
│                                         │
│ Participant:    Ahmed Ben Ali           │
│ Email:          ahmed.ali@company.com   │
│ Département:    IT                      │
│ Date Obtention: 03/05/2026              │
│ Session:        01-03/05/2026           │
│ Formateur:      Michel Dupont           │
│ Taux Présence:  80% (16/20)             │
│ Note:           14/20                   │
│ Compétences:    OOP, Décorateurs, Gen.  │
│                                         │
│ ────────────────────────────────────   │
│ 📝 COMMENTAIRE VALIDATION (opt):        │
│ ┌──────────────────────────────────┐   │
│ │ Données vérifiées et correctes  │   │
│ └──────────────────────────────────┘   │
│                                         │
│ ────────────────────────────────────── │
│ [❌ REJETER]  [✅ VALIDER]             │
└─────────────────────────────────────────┘
```

### Flux Distribution

```
Après validation (étape 11):

  CertificatService.validateCertificate() 
    ↓
  ICertificat.Statut = "Approuve"
    ↓
  TRIGGER: distributeCertificate()
    ├─ Génère PDF signé (QR code + signature RH)
    ├─ Upload SharePoint Documents
    ├─ Email: "Félicitations! Certificat [ID] disponible"
    ├─ Notification portail: Badge "Nouveau certificat"
    └─ Enregistre: DateDistribution = NOW()
    ↓
  Employé notifié & peut télécharger
```

### Extension 2.4.E1: Rejet Certificat

```
Condition: RH détecte erreur avant validation

E1.1 | RH | Clique "REJETER"
E1.2 | RH | Saisit raison (text obligatoire)
E1.3 | Système | ICertificat.Statut = "Rejete"
E1.4 | Système | Notifie admin + RH
E1.5 | Système | Flag pour correction manuelle
E1.6 | RH | Peut corriger et revalider
```

### Extension 2.4.E2: Modification Avant Validation

```
Condition: RH remarque typo (ex: nom mal orthographié)

E2.1 | RH | Clique "Modifier"
E2.2 | RH | Change "Ahmd" → "Ahmed"
E2.3 | Système | Permet modification si status="En_Attente_Validation"
E2.4 | RH | Valide après correction
E2.5 | Système | PDF régénéré avec corrections
```

### Critères d'Acceptation

- ✅ **CA 2.4.1**: Liste certificats à valider
- ✅ **CA 2.4.2**: Modal détail complet
- ✅ **CA 2.4.3**: Validation met statut "Approuve"
- ✅ **CA 2.4.4**: PDF signé généré
- ✅ **CA 2.4.5**: Email distribution envoyé
- ✅ **CA 2.4.6**: Portail employé mis à jour
- ✅ **CA 2.4.7**: Audit complet

---

## ✅ UC 2.5 - CONSULTATION CERTIFICAT (EMPLOYÉ)

### Identification
```
Identifiant           | UC 2.5
Titre                | Consultation Certificats Personnel
Acteur Primaire      | Employé
Pré-condition        | Certificats distribués (UC 2.4)
```

### Description Générale
Employé consulte ses certificats obtenus, les télécharge en PDF, partage sur LinkedIn, voit historique formations complétées.

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | Employé | Accède "Mes Certificats" | Charge CertificatService.getCertificatesByEmploye() |
| 2 | Système | — | Affiche liste certificats Approuve |
| 3 | Employé | Consulte certificats | Voir: Formation, Date, Durée, Score |
| 4 | Employé | Clique sur certificat | Ouvre détail |
| 5 | Système | — | Affiche PDF viewer ou download link |
| 6 | Employé | Clique "Télécharger" | PDF signé téléchargé |
| 7 | Employé | Clique "Partager LinkedIn" | Opens LinkedIn share dialog |
| 8 | Employé | Configre post "I completed Python Advanced" | — |
| 🎯 | **FIN** | Certificat partagé | — |

### Dashboard Certificats

```
┌────────────────────────────────────────────┐
│ 🎓 MES CERTIFICATS                         │
├────────────────────────────────────────────┤
│                                            │
│ Vous avez complété 5 formations ✅        │
│                                            │
│ ┌──────────────────────────────────────┐  │
│ │ PYTHON AVANCÉ           03/05/2026   │  │
│ │ Michel Dupont | 16h     ⭐ 4.8       │  │
│ │ [📥 Télécharger] [📤 Partager]       │  │
│ └──────────────────────────────────────┘  │
│                                            │
│ ┌──────────────────────────────────────┐  │
│ │ REACT JS FONDAMENTAUX     20/04/2026 │  │
│ │ Sophie Martin | 20h      ⭐ 4.5      │  │
│ │ [📥 Télécharger] [📤 Partager]       │  │
│ └──────────────────────────────────────┘  │
│                                            │
│ [Voir historique complet]                 │
└────────────────────────────────────────────┘
```

---

# 🔴 WORKFLOW D'APPROBATION TRANSVERSAL {#workflow-approbation}

## UC 3.1 - APPROBATION MANAGER

### Identification
```
Identifiant           | UC 3.1
Titre                | Approbation Demande Manager
Acteur Primaire      | Manager
Pré-condition        | Demande soumise (UC 1.3)
```

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | Manager | Reçoit notification | Teams/Email: "Nouvelle demande" |
| 2 | Manager | Accède Portail Manager | Charge ApprobationService.getByEtape('Manager') |
| 3 | Manager | Clique "Propositions" | Bascule onglet |
| 4 | Manager | Clique demande | Ouvre modal détail |
| 5 | Manager | Consulte: Formation, Budget, Justification | Valide pertinence |
| 6 | Manager | Clique "✅ VALIDER" | Confirmation |
| 7 | Système | — | ApprobationService.approveByManager() |
| 8 | Système | — | IApprobation.EtapeCourante = "RH" |
| 9 | Système | — | Notifie RH: "Nouvelle demande approuvée manager" |
| 10 | Système | — | Notifie employé: "Approuvée par manager, en attente RH" |
| 🎯 | **FIN** | Demande routée RH | → UC 3.2 |

---

## UC 3.2 - APPROBATION RH

### Identification
```
Identifiant           | UC 3.2
Titre                | Approbation Demande RH
Acteur Primaire      | RH
Pré-condition        | Approbation manager OK (UC 3.1)
```

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | RH | Reçoit notification | "Demande à approuver" |
| 2 | RH | Accède Portail RH | Charge ApprobationService.getByEtape('RH') |
| 3 | RH | Clique demande | Ouvre détail complet |
| 4 | RH | Vérifie: Budget, Calendrier, Sessions disponibles | Validation |
| 5 | RH | (Optionnel) Modifie BudgetApprouve | Peut réduire si besoin |
| 6 | RH | Clique "✅ VALIDER" | Confirmation |
| 7 | Système | — | ApprobationService.approveByRH() |
| 8 | Système | — | Crée allocation budget reservée |
| 9 | Système | — | IApprobation.EtapeCourante = "Admin" |
| 10 | Système | — | Notifie Admin: "Demande RH approuvée, validation finale" |
| 🎯 | **FIN** | Demande routée Admin | → UC 3.3 |

---

## UC 3.3 - APPROBATION ADMIN (VALIDATION FINALE)

### Identification
```
Identifiant           | UC 3.3
Titre                | Approbation Admin - Validation Finale
Acteur Primaire      | Administrateur
Pré-condition        | Approbation RH OK (UC 3.2)
```

### Scénario Nominal

| **Étape** | **Acteur** | **Action** | **Système** |
|-----------|-----------|-----------|-----------|
| 1 | Admin | Reçoit notification | "Validation finale requise" |
| 2 | Admin | Accède Portail Admin | Dashboard approbations |
| 3 | Admin | Consulte audit trail complet | Voir: Manager decision, RH validation |
| 4 | Admin | Vérifie conformité légale/stratégique | Final check |
| 5 | Admin | Clique "✅ APPROUVER" | Confirmation |
| 6 | Système | — | ApprobationService.approveByAdmin() |
| 7 | Système | — | IApprobation.Statut = "Approuvee" |
| 8 | Système | — | IApprobation.EtapeCourante = "Employe" |
| 9 | Système | — | Crée ISession automatique si applicable |
| 10 | Système | — | Notifie TOUS: "Demande APPROUVÉE - Formation confirmée" |
| 11 | Système | — | Employé peut s'inscrire session |
| 🎯 | **FIN** | Approbation complète | Formation confirmée |

---

# 📋 DÉPENDANCES GLOBALES {#dependances}

## Dépendances Entre UC

```
UC 1.1 (Catalogue)
  ↓
UC 1.2 (Détails)
  ↓
UC 1.3 (Demande) ──→ UC 3.1 (Manager) ──→ UC 3.2 (RH) ──→ UC 3.3 (Admin)
                            ↓                  ↓
                    UC 1.4 (Propositions)      └─────────→ UC 2.1 (Budget)
                                                              ↓
                                                          UC 2.2 (Créer Session)
                                                              ↓
                                                          UC 2.3 (Présence)
                                                              ↓
                                                          UC 2.4 (Validation Cert)
                                                              ↓
                                                          UC 2.5 (Consulter Cert)
```

## Services Critiques Impliqués

```
UC 1.1-1.4  → FormationService, EmployeService, ApprobationService
UC 2.1      → BudgetService
UC 2.2      → SessionService, BudgetService
UC 2.3      → SessionService, CertificatService (AUTO)
UC 2.4      → CertificatService
UC 2.5      → CertificatService
UC 3.1-3.3  → ApprobationService, BudgetService
```

---

## 📊 MATRICES RÉCAPITULATIVES

### Matrice Acteur-UC (Sprint 1 & 2)

| UC | Employé | Manager | RH | Admin |
|----|---------|---------|-----|-------|
| 1.1 Catalogue | ✅ | ✅ | ✅ | ✅ |
| 1.2 Détails | ✅ | ✅ | ✅ | ✅ |
| 1.3 Demande | ✅ | - | - | - |
| 1.4 Propositions | - | ✅ | - | - |
| 2.1 Budget | ✅ | ✅ | ✅ | ✅ |
| 2.2 Créer Session | - | - | ✅ | ✅ |
| 2.3 Présence | - | - | ✅ | ✅ |
| 2.4 Validation Cert | - | - | ✅ | ✅ |
| 2.5 Consulter Cert | ✅ | - | ✅ | ✅ |
| 3.1 Appro Manager | - | ✅ | - | - |
| 3.2 Appro RH | - | - | ✅ | - |
| 3.3 Appro Admin | - | - | - | ✅ |

---

**Document Signé**: Expert UML - SkillFlow Project  
**Date**: 21 Avril 2026  
**Validation**: ✅ Prêt pour développement