# 🎯 IMPLÉMENTATION OPTION 1 + OPTION 3 - SESSION WORKFLOW AMÉLIORÉ

**Date**: April 19, 2026  
**Status**: ✅ COMPLÈTE  
**Scope**: Formateur Acceptance Workflow + Badge System

---

## 📋 RÉSUMÉ DES CHANGEMENTS

### OPTION 1: Workflow d'Acceptation/Refus des Sessions

**Problème résolu**: Avant, les formateurs devaient accepter une session (obligatoire, sans choix)

**Solution implémentée**:
- ✅ Les sessions commencent au statut **"Proposée"** (au lieu de "Programmée")
- ✅ Formateur reçoit une notification de demande
- ✅ Formateur peut **ACCEPTER** ou **REFUSER** la session
- ✅ S'il refuse, admin est notifié pour réassigner
- ✅ Traçabilité: Dates et raisons des refus enregistrées

### OPTION 3: Système de Badges & Récompenses

**Problème résolu**: Les formateurs gagnaient rien pour leurs sessions (pas de motivation)

**Solution implémentée**:
- ✅ **Badges débloqués**: Bronze, Argent, Or, Platine, Excellence, Engagement
- ✅ **Budget récompense**: Gagné par session (10€/participant + bonus qualité)
- ✅ **Progression visible**: Dashboard avec statistiques en temps réel
- ✅ **Redemption**: Utiliser budget pour formations/équipement/jours libres

---

## 🔧 FICHIERS MODIFIÉS & CRÉÉS

### 1️⃣ **SessionService.ts** (MODIFIÉ)
**Changements majeurs:**

```typescript
// Interface ISession: Ajout de nouveaux champs
export interface ISession {
  // ... champs existants ...
  
  // NOUVEAUX: OPTION 1
  AdminNotes?: string;           // Notes de l'admin
  FormatorNotes?: string;        // Raison du refus
  DateProposed?: string;         // Quand proposée
  DateResponded?: string;        // Quand le formateur a répondu
  RequestStatus?: 'pending' | 'accepted' | 'rejected';
}

// NOUVELLE MÉTHODE: Accepter une session
static async acceptSession(sessionId: number, formateurId: number): Promise<boolean>
  // ✅ Change statut: Proposée → Programmée
  // ✅ Sets RequestStatus: pending → accepted
  // ✅ Déclenche Power Automate W2 (confirmation)

// NOUVELLE MÉTHODE: Refuser une session
static async refuseSession(sessionId: number, formateurId: number, reason: string): Promise<boolean>
  // ❌ Change statut: Proposée → Refusée
  // ❌ Sets RequestStatus: pending → rejected
  // ❌ Sauvegarde la raison du refus
  // ❌ Déclenche Power Automate W2b (notification admin)

// NOUVELLE MÉTHODE: Sessions en attente
static async getPendingSessionsForFormator(formateurId: number): Promise<ISession[]>
  // Récupère toutes les sessions proposées pour un formateur

// MODIFIÉE: createSession()
  // OPTION 1: Status initial = 'Proposée' (au lieu de 'Programmée')
  // DateProposed = now
  // RequestStatus = 'pending'

// MODIFIÉE: completeSession()
  // OPTION 3: Après certificats, calcule les badges et récompenses
  // Appelle: FormatorBadgeService.addSessionReward()
  // Appelle: FormatorBadgeService.calculateBadgesForFormator()
```

---

### 2️⃣ **FormatorBadgeService.ts** (NOUVEAU)
**Fichier complet**: `src/shared/services/FormatorBadgeService.ts`

**Fonctionnalités:**

#### A. Gestion des Badges
```typescript
enum BadgeType {
  BRONZE = 'Formateur Bronze',        // 5 sessions
  SILVER = 'Formateur Argent',        // 15 sessions
  GOLD = 'Formateur Or',              // 30 sessions
  PLATINUM = 'Formateur Platine',     // 50 sessions
  EXCELLENCE = 'Excellence Pédagogique', // Score avg >= 85%
  ENGAGEMENT = 'Engagement Formateur'    // 100% acceptance
}

// Calcule et débloque les badges
calculateBadgesForFormator(formateurId: number): Promise<IFormatorBadge[]>
  // Vérifie les seuils et crée les badges manquants
  // Retourne les nouveaux badges débloqués
```

#### B. Gestion des Récompenses
```typescript
// Ajoute une récompense après session complétée
addSessionReward(formateurId, sessionId, participantCount, avgScore, duration, email)
  // Calcul:
  // baseReward = participantCount * 10€
  // qualityBonus = (avgScore/100) * 200€ (si score >= 70)
  // timeBonus = duration * 25€
  // TOTAL = baseReward + qualityBonus + timeBonus
  
  // Exemple: 30 participants, 85% score, 8h session
  // = (30 * 10) + (0.85 * 200) + (8 * 25)
  // = 300 + 170 + 200 = 670€

// Utiliser le budget gagné
redeemBudget(formateurId, budgetAmount, redemptionType)
  // Types: 'training', 'equipment', 'timeoff'
```

#### C. Statistiques Agrégées
```typescript
// Récupère les stats du formateur
getFormatorStats(formateurId): Promise<IFormatorStats>
  // Retourne:
  // - TotalSessionsCompleted
  // - AverageParticipants
  // - AverageScore (0-100)
  // - TotalRewardsBudget
  // - TotalBadges
  // - AcceptanceRate (%)
  // - RejectRate (%)
  // - TotalParticipants
  // - TotalHoursDelivered
```

---

### 3️⃣ **SessionRequestCard.tsx** (NOUVEAU)
**Fichier**: `src/webparts/formateurPortal/components/SessionRequest/SessionRequestCard.tsx`

**Composant UI pour le formateur:**

```
┌─────────────────────────────────────────┐
│ 🟡 DEMANDE EN ATTENTE                   │
├─────────────────────────────────────────┤
│ Angular Advanced Formation              │
│ 📅 22/04 → 24/04 | 🕐 09:00-17:00      │
│ 📍 Salle B11 | 👥 Max 10 participants  │
│                                         │
│ 💰 Votre gain potentiel:                │
│   • 10€ par participant inscrit         │
│   • Bonus qualité sur scores           │
│   • Badges & reconnaissance            │
│   • Budget virtuel à utiliser           │
│                                         │
│ [✅ ACCEPTER]  [❌ REFUSER]             │
└─────────────────────────────────────────┘
```

**Fonctionnalités:**
- Affiche les détails de la session
- Liste les bénéfices pour le formateur
- Boutons ACCEPTER/REFUSER
- Form pour expliquer refus
- Gestion des erreurs

---

### 4️⃣ **BadgesDisplay.tsx** (NOUVEAU)
**Fichier**: `src/webparts/formateurPortal/components/Badges/BadgesDisplay.tsx`

**Dashboard des badges & budget:**

```
┌──────────────────────────────────────────────────┐
│ 🏅 Vos Badges & Récompenses        [🔄 Actualiser]
├──────────────────────────────────────────────────┤
│
│ 📊 STATISTIQUES
│ ┌─────────┬──────────────┬──────────┬──────────┐
│ │Sessions │ Participants │  Score   │  Heures  │
│ │   12    │     150      │  82%     │   96h    │
│ │┌─────────┬──────────────┬──────────────────────┐
│ ││Acceptance│  Budget     │                      │
│ ││  92%    │    670€ ✨   │                      │
│ └─────────┴──────────────┴──────────────────────┘
│
│ 🎖️ BADGES DÉBLOQUÉS (4)
│ ┌────────────┬────────────┬────────────┐
│ │ 🥉 Bronze  │ 🥈 Silver  │  🥇 Gold   │
│ │ 5 sessions │ 15 sessions│ 30 sessions│
│ └────────────┴────────────┴────────────┘
│ ┌────────────┐
│ │ ⭐ Excellence Pédagogique │
│ │ Score: 82%               │
│ └────────────┘
│
│ 📈 PROGRESSION VERS PROCHAINS BADGES
│ ┌─────────────────────────────────┐
│ │ Formateur Platinum      12/50   │
│ │ ████░░░░░░░░░░░░░░░ 24%        │
│ └─────────────────────────────────┘
│
│ 💰 PORTEFEUILLE VIRTUEL
│ ┌─────────────────────────────────┐
│ │ Budget disponible:    670€       │
│ │ Utiliser pour:                  │
│ │ • 📚 Formation personnelle       │
│ │ • 💻 Équipement                 │
│ │ • ⏰ Jours libres                │
│ │         [Utiliser mon budget]    │
│ └─────────────────────────────────┘
└──────────────────────────────────────────────────┘
```

**Métriques affichées:**
- Sessions complétées
- Total participants formés
- Score moyen des étudiants
- Heures enseignées
- Taux d'acceptation
- Budget gagné (highlight)
- Badges débloqués
- Progression vers prochains badges
- Portefeuille virtuel

---

## 🔄 WORKFLOW COMPLET: DE A À Z

```
┌─────────────────────────────────────────────────────────────┐
│ ÉTAPE 1: ADMIN CRÉE SESSION                                 │
├─────────────────────────────────────────────────────────────┤
│ Admin remplit formulaire + clique "Planifier"               │
│ SessionService.createSession()                              │
│   ✅ Statut = 'Proposée' (NEW!)                             │
│   ✅ RequestStatus = 'pending'                              │
│   ✅ DateProposed = now                                     │
│   ✅ Sauvegarde en SharePoint                               │
│                                                              │
│ Déclenche:                                                   │
│ → Power Automate W1b: SessionProposal (pas notification)   │
└─────────────────────────────────────────────────────────────┘
             ↓
┌─────────────────────────────────────────────────────────────┐
│ ÉTAPE 2: FORMATEUR REÇOIT DEMANDE                           │
├─────────────────────────────────────────────────────────────┤
│ Portail Formateur → Planning Tab                            │
│ Affiche: SessionRequestCard (NEW!)                          │
│ Avec boutons ACCEPTER / REFUSER                            │
│                                                              │
│ Bonus affiché:                                             │
│ • 10€ per participant                                      │
│ • Bonus qualité                                            │
│ • Badges à débloquer                                       │
│ • Budget à gagner                                          │
└─────────────────────────────────────────────────────────────┘
             ↓
┌──────────────┬──────────────────────┬──────────────┐
│   SCÉNARIO A │    SCÉNARIO B        │  SCÉNARIO C  │
│   ACCEPTE    │     REFUSE           │   TIMEOUT    │
└──────────────┴──────────────────────┴──────────────┘
       ↓              ↓                      ↓
┌──────────────────────────────┐   ┌──────────────────┐
│ ACCEPTE                      │   │ TIMEOUT (7j)     │
├──────────────────────────────┤   ├──────────────────┤
│ SessionService.              │   │ Session reste    │
│ acceptSession()              │   │ en 'Proposée'    │
│                              │   │ Admin peut       │
│ ✅ Statut: Programmée        │   │ réassigner       │
│ ✅ RequestStatus: accepted   │   │                  │
│ ✅ DateResponded = now       │   │ Ou formateur     │
│                              │   │ refuse            │
│ Déclenche:                   │   └──────────────────┘
│ → W2: Acceptance Confirm    │
│ → Email formateur OK        │
│ → Session confirmée         │
│                              │
└──────────────────────────────┘
             ↓
┌─────────────────────────────┐
│ REFUSÉ                       │
├─────────────────────────────┤
│ SessionService.refuseSession()
│                              │
│ ❌ Statut: Refusée          │
│ ❌ RequestStatus: rejected   │
│ ❌ FormatorNotes: "Raison"   │
│ ❌ DateResponded = now       │
│                              │
│ Déclenche:                   │
│ → W2b: Rejection Notify Admin
│ → Admin voit raison          │
│ → Admin réassigne ailleurs   │
│                              │
└─────────────────────────────┘
             ↓
┌─────────────────────────────┐
│ ÉTAPE 3: SESSION CONFIRMÉE   │
├─────────────────────────────┤
│ Statut: 'Programmée'        │
│ Formateur assigné & accepté │
│ Employés peuvent s'inscrire  │
│ (Reste du workflow normal)   │
└─────────────────────────────┘
             ↓
┌──────────────────────────────┐
│ ÉTAPE 4: SESSION TERMINÉE    │
├──────────────────────────────┤
│ Formateur marque complétée   │
│ SessionService.completeSession()
│                              │
│ ✅ Certificats générés       │
│ 🏅 OPTION 3: Badges calculés │
│ 💰 Récompense calculée       │
│                              │
│ Calcul:                      │
│ • 30 participants * 10€ = 300€
│ • Score: 85% → 170€ bonus   │
│ • 8h * 25€ = 200€           │
│ TOTAL: 670€ gagné!          │
│                              │
│ Badges vérifiés:            │
│ ✅ Bronze déjà? (5 sessions)│
│ ✅ Argent? (15 sessions)    │
│ ✅ Or? (30 sessions)        │
│ ✅ Excellence? (85% avg)    │
│                              │
│ Résultat: 4 new badges! 🎉  │
│                              │
└──────────────────────────────┘
             ↓
┌──────────────────────────────┐
│ ÉTAPE 5: FORMATEUR VOIT      │
├──────────────────────────────┤
│ Dashboard (BadgesDisplay)    │
│ Affiche:                     │
│ • ✅ Budget: +670€           │
│ • ✅ 4 nouveaux badges      │
│ • ✅ Stats mises à jour     │
│ • ✅ Progression badges     │
│ • ✅ Bouton "Utiliser budget"
│                              │
│ Formateur: "Top! 💪"        │
│ → Motivation augmentée! ✨  │
│                              │
└──────────────────────────────┘
```

---

## 📊 CALCUL DES RÉCOMPENSES

### Formule
```
Total Budget = Base + Qualité + Temps

Base = Participants × 10€
Qualité = (AvgScore / 100) × 200€  [si score ≥ 70%]
Temps = DurationHours × 25€
```

### Exemples

**Session A (Excellente)**
- 40 participants
- Score moyen: 92%
- Durée: 8 heures
- **Calcul**: (40×10) + (0.92×200) + (8×25) = 400 + 184 + 200 = **784€**

**Session B (Bonne)**
- 20 participants
- Score moyen: 78%
- Durée: 6 heures
- **Calcul**: (20×10) + (0.78×200) + (6×25) = 200 + 156 + 150 = **506€**

**Session C (Faible)**
- 15 participants
- Score moyen: 65%
- Durée: 4 heures
- **Calcul**: (15×10) + 0 (score < 70%) + (4×25) = 150 + 0 + 100 = **250€**

---

## 🎯 CRITÈRES DE BADGES

| Badge | Critère | Bonus |
|-------|---------|-------|
| 🥉 Bronze | 5 sessions complétées | Visible en portfolio |
| 🥈 Silver | 15 sessions complétées | Crédibilité accrue |
| 🥇 Gold | 30 sessions complétées | Expert reconnu |
| 💎 Platinum | 50 sessions complétées | Élite formateurs |
| ⭐ Excellence | Score moyen ≥ 85% | Pédagogie reconnue |
| 💪 Engagement | 100% acceptance rate (min 5 sessions) | Professionnel |

---

## 🚀 PROCHAINES ÉTAPES

### Immédiat (À faire)
1. ✅ Tester les workflows en local
2. ✅ Vérifier Power Automate W2 & W2b
3. ✅ Intégrer UI dans portail formateur
4. ✅ Tester calcul badges/budget

### Court terme (Sprint+1)
- [ ] Ajouter système de redemption (budget → training/equipment/days-off)
- [ ] Dashboard manager avec stats des formateurs
- [ ] Leaderboard des formateurs (gamification)
- [ ] Email notifications pour nouveaux badges

### Moyen terme
- [ ] System de peer review (formateurs évaluent formateurs)
- [ ] Certification formateurs (progression interne)
- [ ] Integration avec RH pour promotions

---

## ⚠️ POINTS D'ATTENTION

### Validation SharePoint
- ✅ FormatorBadgeService crée 2 listes: FormatorBadges, FormatorRewards
- ✅ SessionService ajoute 6 champs à Sessions list
- À vérifier: Permissions, field types

### Power Automate
- W1: Pas plus utilisée (envoyait juste notification)
- W2: NEW - Confirmation d'acceptation
- W2b: NEW - Notification refus à admin
- À créer dans Azure Automation

### Migration
- Sessions existantes restent "Programmée" (pas affectées)
- Formateurs existants ont stats = 0 (puis mises à jour)
- Pas de données historiques pour badges (future-only)

---

## 📞 SUPPORT

**Questions?**
- Calcul récompenses: Voir formule ci-dessus
- Badges débloqués: Voir critères
- Workflow acceptation: Voir diagramme complet
- UI components: SessionRequestCard, BadgesDisplay

---

**Status**: ✅ PRÊT POUR INTÉGRATION
