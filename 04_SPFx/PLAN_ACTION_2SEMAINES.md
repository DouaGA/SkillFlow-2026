# 📅 PLAN D'ACTION — Déploiement SkillFlow (2 semaines)

**Créé**: Avril 2026  
**Durée estimée**: 10 jours (2 semaines)  
**Équipe requise**: 1 Dev + 1 Responsable données (part-time)  
**Complexité**: 🟡 Moyen

---

## 📍 JOUR 1️⃣ : LECTURE & PRÉPARATION (2h)

### Matin (1h)

**Responsable**: Tout le monde

1. **Lire INDEX_COMPLET.md** (20 min)
   - Vue d'ensemble du projet
   - Structure des fichiers
   - Plan d'exécution

2. **Lire LIVRAISON_RECOMMANDATIONS.md** (20 min)
   - Résumé des livrables
   - Checklist déploiement
   - Métriques de succès

3. **Lire ALGORITHME_CHOISI.md** (20 min)
   - Pourquoi Content-Based?
   - Poids 50/30/20
   - Formules

### Après-midi (1h)

**Responsable**: Dev

1. **Setup environnement** (30 min)
   - Vérifier NodeJS (v16+)
   - Vérifier PnP.PowerShell: `Install-Module PnP.PowerShell -Force`
   - Vérifier accès site SharePoint

2. **Vérifier fichiers créés** (30 min)
   - ✅ src/shared/services/RecommandationService.ts
   - ✅ src/shared/components/RecommandationsWidget.tsx
   - ✅ src/shared/services/RecommandationConfig.ts
   - ✅ Initialize-SkillFlowLists.ps1
   - ✅ Verify-SkillFlowSetup.ps1

### Fin de journée

**Checklist**:
- ☐ Tout le monde a lu INDEX_COMPLET.md
- ☐ Tout le monde a lu LIVRAISON_RECOMMANDATIONS.md
- ☐ Dev a vérifié environnement
- ☐ Dev a listée les 5 fichiers créés

---

## 📍 JOUR 2️⃣ : SETUP SHAREPOINT (3h)

### Matin (1.5h)

**Responsable**: Dev (+ Admin SharePoint si nécessaire)

1. **Exécuter le script d'initialisation** (30 min)

```powershell
cd "c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx"

.\Initialize-SkillFlowLists.ps1 `
  -SiteUrl "https://TENANT.sharepoint.com/sites/SkillFlow" `
  -AddSampleData
```

**Attendu**: 
- ✅ 6 listes créées
- ✅ Colonnes ajoutées
- ✅ Données exemple peuplées

2. **Vérifier l'intégrité** (30 min)

```powershell
.\Verify-SkillFlowSetup.ps1 `
  -SiteUrl "https://TENANT.sharepoint.com/sites/SkillFlow" `
  -Verbose
```

**Attendu**:
- ✅ 6 listes trouvées
- ✅ Colonnes présentes
- ✅ Données valides

3. **Accéder à SharePoint** (30 min)
   - Aller à https://TENANT.sharepoint.com/sites/SkillFlow
   - Vérifier listes Employes, Formations, Historique, etc.
   - Vérifier données exemple

### Après-midi (1.5h)

**Responsable**: Responsable données

1. **Préparer données réelles** (45 min)
   - Exporter employés depuis AD/HR
   - Préparer liste formations
   - Préparer données historique

2. **Valider formats** (30 min)
   - Vérifier JSON valide pour CompetencesActuelles, CompetencesCouvertes
   - Vérifier dates format `YYYY-MM-DD`
   - Vérifier nombres pour Note (1-5), NbSuivi

3. **Documenter mapping** (15 min)
   - Créer feuille Excel: Employé → CompetencesActuelles/Requises
   - Lister les formations + compétences couvertes

### Fin de journée

**Checklist**:
- ☐ Initialize-SkillFlowLists.ps1 exécuté
- ☐ Verify-SkillFlowSetup.ps1 retourne ✅
- ☐ 6 listes visibles dans SharePoint
- ☐ Données exemple peuplées
- ☐ Données réelles en préparation

---

## 📍 JOUR 3️⃣ : COMPILATION & TESTS (3h)

### Matin (1.5h)

**Responsable**: Dev

1. **Compiler TypeScript** (30 min)

```bash
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx
npm run build
```

**Attendu**: 0 erreurs

2. **Vérifier imports** (30 min)

```bash
# Dans VS Code, chercher:
# ✅ import { RecommandationService }
# ✅ import RecommandationsWidget
# ✅ import { getConfig }
```

3. **Exécuter tests unitaires** (30 min)

```bash
npm test -- RecommandationService.test.ts
```

**Attendu**:
- ✅ 40+ tests passent
- ✅ Coverage > 80%
- ✅ Performance < 100ms

### Après-midi (1.5h)

**Responsable**: Dev

1. **Lire code principal** (45 min)
   - RecommandationService.ts (logique algorithme)
   - RecommandationsWidget.tsx (interface)
   - Comprendre flow de données

2. **Préparer intégration** (45 min)
   - Identifier votre webpart (EmployeeWebPart, EmployeeProfile, etc.)
   - Préparer l'import du widget
   - Préparer récupération employeId

### Fin de journée

**Checklist**:
- ☐ npm run build → 0 erreurs
- ☐ npm test → tous passent
- ☐ Code compris (gap, cosinus, score)
- ☐ Webpart cible identifié

---

## 📍 JOUR 4️⃣ : INTÉGRATION (4h)

### Matin (2h)

**Responsable**: Dev

1. **Importer le widget** (30 min)

Dans votre webpart (ex: EmployeeWebPart.tsx):

```typescript
import RecommandationsWidget from '../../shared/components/RecommandationsWidget';
```

2. **Récupérer employeId** (45 min)

```typescript
// À ajouter dans useEffect
const currentUser = await sp.web.currentUser.get();
const items = await sp.web.lists
  .getByTitle('Employes')
  .items
  .filter(`Email eq '${currentUser.Email}'`)
  .select('Id')
  .top(1)
  .get();

if (items?.length > 0) {
  setEmployeeId(items[0].Id);
}
```

3. **Ajouter le composant** (45 min)

```typescript
<RecommandationsWidget
  context={this.context}
  employeId={employeeId}
  topN={5}
/>
```

### Après-midi (2h)

**Responsable**: Dev

1. **Compiler et tester en local** (60 min)

```bash
npm run serve
# Aller à https://localhost:4321
```

**À vérifier**:
- ✅ Widget affiche (pas d'erreur console)
- ✅ Employé récupéré
- ✅ Recommandations affichées
- ✅ Scores visibles

2. **Déboguer si erreurs** (60 min)
   - Vérifier console (F12)
   - Vérifier network (onglet Network)
   - Vérifier données SharePoint

### Fin de journée

**Checklist**:
- ☐ Widget importé
- ☐ employeId récupéré
- ☐ npm run serve démarre
- ☐ Widget affiche recommandations

---

## 📍 JOUR 5️⃣ : TESTS FONCTIONNELS (3h)

### Matin (1.5h)

**Responsable**: Dev + QA

1. **Tester interface utilisateur** (45 min)

Vérifier chaque élément:
- ☐ Badges "gaps" affichés
- ☐ Cartes formations visibles
- ☐ 3 barres scores animées (gap/pop/collab)
- ☐ Priorités correctes (🔴 haute / 🟡 moyenne / ⚪ basse)
- ☐ Bouton "Actualiser" fonctionne

2. **Vérifier scores** (45 min)

Pour chaque recommandation:
- ☐ ScoreGap = 0-1 (cohérent avec gaps)
- ☐ ScorePopularité = 0-1 (cohérent avec note × nb suivi)
- ☐ ScoreTotal = gap×0.5 + pop×0.3 + collab×0.2

### Après-midi (1.5h)

**Responsable**: QA

1. **Tests edge cases** (45 min)

Cas de test:
```
1. Employé sans gaps → 0 recommandations (OK?)
2. Employé avec 1 gap → recommandations pertinentes
3. Formation non pertinente → score bas (< 0.35)
4. Formation bien notée + collègues → score élevé
```

2. **Tests erreurs** (45 min)

Simuler problèmes:
```
1. SharePoint indisponible → message erreur
2. Employé non trouvé → message d'aide
3. Données corrompues → fallback gracieux
4. Permissions insuffisantes → message clair
```

### Fin de journée

**Checklist**:
- ☐ UI affiche correctement
- ☐ Scores cohérents
- ☐ Edge cases gérés
- ☐ Erreurs affichées bien

---

## 📍 JOUR 6️⃣ : PEUPLEMENT DONNÉES (3h)

### Matin (1.5h)

**Responsable**: Responsable données + Dev

1. **Exporter employés** (45 min)
   - Depuis AD/HR
   - Format Excel
   - Inclure: Nom, Poste, Département, Email, CompetencesActuelles, CompetencesRequises

2. **Convertir format** (45 min)
   - CompetencesActuelles/Requises → JSON valide
   - Dates → ISO 8601
   - Nombres → vérifier 1-5 pour ratings

### Après-midi (1.5h)

**Responsable**: Responsable données + Dev

1. **Importer dans SharePoint** (45 min)
   - Via PowerShell script
   - Ou via UI SharePoint
   - Ou via Excel import

2. **Vérifier import** (45 min)
   - Nb employés: ___
   - Nb formations: ___
   - Nb historiques: ___
   - Exécuter Verify-SkillFlowSetup.ps1

### Fin de journée

**Checklist**:
- ☐ Employés importés dans SharePoint
- ☐ Formations importées
- ☐ Historiques importés
- ☐ Verify script retourne ✅

---

## 📍 JOUR 7️⃣ : CONFIGURATION & OPTIMISATION (3h)

### Matin (1.5h)

**Responsable**: Dev

1. **Ajuster configuration** (45 min)

Options à considérer:

```typescript
// Profils disponibles
getConfig('production')    // défaut 50/30/20
getConfig('aggressive')    // 60/25/15 (encourager apprentissage)
getConfig('conservative')  // 70/20/10 (strict)
getConfig('performance')   // optimisé pour scale
```

2. **Tester différentes configurations** (45 min)
   - Avec config défaut: Note scores pour 10 employés
   - Avec config aggressive: Comparer
   - Choisir celle qui fait sens pour votre contexte

### Après-midi (1.5h)

**Responsable**: Dev

1. **Performance testing** (45 min)

```bash
# Mesurer temps de calcul
DevTools → Performance → enregistrer → recommander
```

**Cible**: < 100ms

2. **Optimisations** (45 min)
   - Activer cache si temps > 100ms
   - Réduire topN si trop lent
   - Profiler avec DevTools

### Fin de journée

**Checklist**:
- ☐ Configuration sélectionnée
- ☐ Performance < 100ms
- ☐ Cache activé si nécessaire

---

## 📍 JOUR 8️⃣ : BUILD PACKAGE (2h)

### Matin (2h)

**Responsable**: Dev

1. **Compiler pour production** (30 min)

```bash
npm run build -- --prod
```

2. **Créer package solution** (45 min)

```bash
npm run package-solution -- --prod
```

**Résultat**: fichier `.sppkg` dans `sharepoint/solution/`

3. **Vérifier package** (45 min)
   - Taille raisonnable (< 10MB)
   - Manifest correct
   - Version à jour

### Fin de journée

**Checklist**:
- ☐ npm run build réussit
- ☐ npm run package-solution réussit
- ☐ Fichier .sppkg créé

---

## 📍 JOUR 9️⃣ : DÉPLOIEMENT (3h)

### Matin (1.5h)

**Responsable**: Dev + Admin SharePoint

1. **Uploader dans App Catalog** (45 min)
   - Aller à `https://TENANT-admin.sharepoint.com/`
   - Apps → App Catalog
   - Uploader fichier .sppkg
   - Approuver si popup

2. **Ajouter webpart à test page** (45 min)
   - Créer page test dans SharePoint
   - Ajouter webpart
   - Configurer employeId si visible

### Après-midi (1.5h)

**Responsable**: QA + Dev

1. **Tester en prod** (45 min)
   - Vérifier interface
   - Vérifier scores
   - Vérifier performance
   - Vérifier erreurs

2. **Documenter issues** (45 min)
   - Créer tickets si bugs
   - Documenter comportement attendu vs réel
   - Préparer fixes

### Fin de journée

**Checklist**:
- ☐ .sppkg uploadé
- ☐ Webpart visible dans App Catalog
- ☐ Test page fonctionne
- ☐ Tests réussis

---

## 📍 JOUR 1️⃣0️⃣ : ROLLOUT & DOCUMENTATION (3h)

### Matin (1.5h)

**Responsable**: Admin SharePoint + Product Manager

1. **Ajouter webpart aux pages** (45 min)
   - Page d'accueil
   - Profil employé
   - Dashboard RH
   - etc.

2. **Communication aux utilisateurs** (45 min)
   - Email expliquant système
   - Lien documentation
   - Contact support

### Après-midi (1.5h)

**Responsable**: Product Manager + Dev

1. **Créer FAQ & docs utilisateur** (45 min)

Inclure:
- Comment lire recommandations
- Comment demander formation
- Comment feedback
- Qui contacter si problème

2. **Préparer support** (45 min)
   - Support ticket process
   - FAQ troubleshooting
   - Escalation process

### Fin de journée

**Checklist**:
- ☐ Webparts ajoutés aux pages
- ☐ Communication envoyée
- ☐ FAQ préparée
- ☐ Support prêt

---

## 📊 SEMAINE 2️⃣ : OPTIMISATION & SUIVI

### JOUR 11️⃣ : MONITORING (2h)

**Responsable**: Product Manager + Dev

1. **Collecter feedback utilisateurs** (1h)
   - Sondage: "Recommandations utiles?"
   - Interviews avec 10 utilisateurs
   - Note issues

2. **Monitorer usage** (1h)
   - Nb utilisateurs actifs
   - Taux de click "demander formation"
   - Performance metrics

---

### JOUR 12️⃣ : A/B TESTING (3h)

**Responsable**: Dev + Data Analyst

1. **Tester configurations** (1.5h)
   - Groupe A: config défaut (50/30/20)
   - Groupe B: config aggressive (60/25/15)
   - Comparer engagement

2. **Analyser résultats** (1.5h)
   - Quel groupe plus engagé?
   - Demandes formations: quantité/qualité?
   - Décider configuration finale

---

### JOUR 13️⃣ : OPTIMISATIONS (3h)

**Responsable**: Dev

Implémentations optionnelles:
- Ajouter feedback button ("Utile?")
- Caching plus agressif
- Dashboard analytics
- Préparer Collaborative Filtering

---

### JOUR 14️⃣ : PLANIFICATION FUTURE (2h)

**Responsable**: Tout le monde

1. **Rétrospective** (1h)
   - Qu'est-ce qui a bien marché
   - Qu'est-ce qui peut être amélioré
   - Feedback équipe

2. **Roadmap v1.1** (1h)
   - A/B Testing robuste
   - Collaborative Filtering
   - Deep Learning (optionnel)

---

## 📋 RESSOURCES REQUISES

### Personnes
- ✅ 1 Développeur SPFx (fulltime)
- ✅ 1 Responsable données (part-time)
- ✅ 1 Admin SharePoint (supportive)
- ✅ 1 QA/Testeur (part-time)

### Outils
- ✅ Visual Studio Code
- ✅ NodeJS v16+
- ✅ PnP.PowerShell
- ✅ Accès admin SharePoint

### Données
- ✅ Liste employés (AD/HR)
- ✅ Catalogue formations
- ✅ Historiques formations

---

## 🎯 KPIs À TRACKER

| KPI | Mesurer | Cible |
|-----|---------|-------|
| Adoption | % utilisateurs actifs | 50%+ W2 |
| Engagement | nb clicks "demander" | +30% vs baseline |
| Satisfaction | sondage utilisateur | 4+/5 |
| Performance | temps calcul | <100ms |
| Uptime | disponibilité | 99.9% |

---

## 🚨 RISQUES & MITIGATIONS

| Risque | Impact | Mitigation |
|--------|--------|-----------|
| Données manquantes | Pas de recommandations | Valider data J2 |
| Perf lente | User frustration | Cache J7 |
| Bugs découverts tard | Rollback nécessaire | Tests J8 |
| Adoption faible | ROI faible | Training, FAQ J10 |

---

## ✅ CHECKLIST FINALE (J14)

```
COMPLÉTION
  ☑ 6 listes SharePoint créées & peuplées
  ☑ RecommandationService compilé (0 erreurs)
  ☑ RecommandationsWidget fonctionne
  ☑ Tests unitaires passent
  ☑ Tests utilisateur réussis
  
DÉPLOIEMENT
  ☑ Package .sppkg créé
  ☑ Uploadé dans App Catalog
  ☑ Webpart visible sur pages
  ☑ Communication utilisateurs envoyée
  ☑ Support opérationnel
  
OPTIMISATION
  ☑ Performance < 100ms
  ☑ Configuration ajustée
  ☑ A/B testing lancé
  ☑ Monitoring actif
  ☑ Feedback utilisateurs collecté
  
SUCCÈS
  ☑ Adoption 50%+
  ☑ Satisfaction 4+/5
  ☑ ROI positif
  ☑ Roadmap v1.1 définie
```

---

## 📞 EN CAS DE PROBLÈME

**J'aurai un problème technique?**
→ Consulter README_RECOMMANDATIONS.md - Dépannage

**Les scores ne sont pas corrects?**
→ Vérifier ALGORITHME_CHOISI.md - Formules

**Les données ne s'affichent pas?**
→ Exécuter Verify-SkillFlowSetup.ps1

**La performance est mauvaise?**
→ Vérifier RecommandationConfig.ts - Cache

---

## 🎉 SUCCÈS!

Si vous avez atteint JOUR 14 avec tous les ✅, vous avez:

✅ Système de recommandation fonctionnel  
✅ Déployé en production  
✅ Utilisateurs engagés  
✅ ROI positif  
✅ Prêt pour améliorations futures

**Félicitations! 🚀**

---

*Plan créé: Avril 2026*  
*Durée: 10 jours (2 semaines)*  
*Prêt? Commencez par JOUR 1*
