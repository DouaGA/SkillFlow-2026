# 🚀 Guide d'Implémentation — Système de Recommandations SkillFlow

## 📋 Checklist d'implémentation

### Phase 1️⃣ : Configuration SharePoint

- [ ] Créer les 6 listes SharePoint selon [ARCHITECTURE_RECOMMANDATIONS.md](ARCHITECTURE_RECOMMANDATIONS.md#-listes-sharepoint-à-créer)
- [ ] Vérifier que chaque liste a les colonnes correctes (types, noms exacts)
- [ ] **Important** : Les champs JSON (`CompetencesActuelles`, `CompetencesCouvertes`, etc.) doivent être en **texte multi-ligne**

```powershell
# Script PowerShell pour vérifier les listes
Connect-PnPOnline -Url "https://tenant.sharepoint.com/sites/SkillFlow"

# Vérifier que les listes existent
$lists = @("Employes", "Formations", "Historique", "DemandesFormation", "Certificats", "Recommandations")
foreach ($list in $lists) {
    $exists = Get-PnPList | Where-Object {$_.Title -eq $list}
    Write-Host "$list : $(if ($exists) {'✅'} else {'❌'})"
}
```

---

### Phase 2️⃣ : Intégration SPFx

#### 1. Vérifier les imports

Les fichiers doivent être à ces chemins :

```
src/
  shared/
    services/
      RecommandationService.ts   ✅ Créé
      PnPService.ts               ✅ Existant
    components/
      RecommandationsWidget.tsx  ✅ Créé
```

#### 2. Dans ton WebPart (ex: `EmployeeWebPart.tsx`)

```typescript
import * as React from 'react';
import * as ReactDOM from 'react-dom';
import { BaseClientSideWebPart } from '@microsoft/sp-webpart-base';
import RecommandationsWidget from '../../shared/components/RecommandationsWidget';

export interface IEmployeeWebPartProps {
  // tes props
}

export default class EmployeeWebPart extends BaseClientSideWebPart<IEmployeeWebPartProps> {

  private employeId: number = 0;

  protected async onInit(): Promise<void> {
    // Récupérer l'ID de l'employé connecté
    this.employeId = await this.getEmployeIdConnecte();
  }

  private async getEmployeIdConnecte(): Promise<number> {
    try {
      // Récupérer l'utilisateur connecté
      const items = await PnPService.queryList('Employes', {
        filter: `Email eq '${this.context.pageContext.user.loginName}'`
      });
      
      return items.length > 0 ? items[0].Id : 0;
    } catch (error) {
      console.error('Erreur récupération ID employé:', error);
      return 0;
    }
  }

  public render(): void {
    const element: React.ReactElement = React.createElement(
      RecommandationsWidget,
      {
        context: this.context,
        employeId: this.employeId,
        topN: 5
      }
    );

    ReactDOM.render(element, this.domElement);
  }
}
```

#### 3. Compiler et tester

```bash
# Terminal SPFx
npm run build
npm run serve

# Aller à : https://tenant.sharepoint.com/sites/SkillFlow
# Ajouter le WebPart à la page
```

---

### Phase 3️⃣ : Pré-remplissage des données

#### Étape 1 : Ajouter des employés

```typescript
// Script à exécuter dans le navigateur (Console Browser - F12)

import { PnPService } from './src/shared/services/PnPService';

const employes = [
  {
    Title: 'Jean Dupont',
    Poste: 'Développeur Senior',
    Departement: 'Engineering',
    CompetencesActuelles: JSON.stringify(['Python', 'React', 'SQL']),
    CompetencesRequises: JSON.stringify(['Python', 'Machine Learning', 'TensorFlow', 'MLOps']),
    NiveauExperience: 'Senior',
    Email: 'jean.dupont@company.com'
  },
  {
    Title: 'Marie Martin',
    Poste: 'Data Analyst',
    Departement: 'Analytics',
    CompetencesActuelles: JSON.stringify(['SQL', 'Excel', 'Tableau']),
    CompetencesRequises: JSON.stringify(['SQL', 'Python', 'Machine Learning', 'Power BI']),
    NiveauExperience: 'Confirmé',
    Email: 'marie.martin@company.com'
  }
];

for (const emp of employes) {
  await PnPService.createListItem('Employes', emp);
}

console.log('✅ Employés ajoutés');
```

#### Étape 2 : Ajouter des formations

```typescript
const formations = [
  {
    Title: 'Machine Learning Avancé',
    Description: 'Cours avancé ML avec Scikit-learn et TensorFlow',
    CompetencesCouvertes: JSON.stringify(['Machine Learning', 'Python', 'TensorFlow', 'Scikit-learn']),
    Niveau: 'Avancé',
    Duree: 30,
    Organisme: 'DataCamp',
    Categorie: 'Data Science',
    NoteAverage: 4.7,
    NbSuivi: 45
  },
  {
    Title: 'MLOps Fundamentals',
    Description: 'Déployer et maintenir des modèles ML en production',
    CompetencesCouvertes: JSON.stringify(['MLOps', 'Python', 'Docker', 'Kubernetes']),
    Niveau: 'Intermédiaire',
    Duree: 20,
    Organisme: 'DataCamp',
    Categorie: 'DevOps',
    NoteAverage: 4.5,
    NbSuivi: 28
  },
  {
    Title: 'Power BI Avancé',
    Description: 'Créer des dashboards interactifs avec Power BI',
    CompetencesCouvertes: JSON.stringify(['Power BI', 'DAX', 'Data Modeling']),
    Niveau: 'Intermédiaire',
    Duree: 18,
    Organisme: 'Microsoft Learn',
    Categorie: 'Analytics',
    NoteAverage: 4.6,
    NbSuivi: 32
  }
];

for (const form of formations) {
  await PnPService.createListItem('Formations', form);
}

console.log('✅ Formations ajoutées');
```

#### Étape 3 : Ajouter des données d'historique

```typescript
const historique = [
  {
    Title: 'Python for Data Science',
    EmployeId: 2,  // Marie Martin
    FormationId: 1,  // ID de la formation
    FormationTitre: 'Python for Data Science',
    DateSuivi: new Date('2026-02-15'),
    Note: 5,
    Commentaire: 'Formation excellente, très pratique'
  },
  {
    Title: 'SQLAdvanced',
    EmployeId: 1,  // Jean Dupont
    FormationId: 2,
    FormationTitre: 'SQL Advanced',
    DateSuivi: new Date('2026-01-10'),
    Note: 4,
    Commentaire: 'Bonne base, un peu rapide'
  }
];

for (const hist of historique) {
  await PnPService.createListItem('Historique', hist);
}

console.log('✅ Historique ajouté');
```

---

## 🧪 Tester l'algorithme

### Test 1️⃣ : Gaps calculés correctement

```typescript
const employe = await RecommandationService.getProfilEmploye(1); // Jean
const gaps = RecommandationService.calculerGaps(employe);

console.log('Jean\s gaps:', gaps);
// Résultat attendu: ["Machine Learning", "TensorFlow", "MLOps"]
```

### Test 2️⃣ : Recommandations générées

```typescript
const recommendations = await RecommandationService.recommander(1, 5); // Jean - top 5

console.table(recommendations.map(r => ({
  Formation: r.formation.Title,
  Score: r.scoreTotal,
  Priorité: r.priorite,
  Raison: r.raison
})));

// Résultat attendu:
// | Formation | Score | Priorité | Raison |
// |-----------|-------|----------|--------|
// | Machine Learning Avancé | 0.82 | haute | Comble vos gaps: Machine Learning, TensorFlow |
// | MLOps Fundamentals | 0.65 | moyenne | Comble vos gaps: MLOps |
// | ...
```

### Test 3️⃣ : Widget s'affiche correctement

```
✅ Vérifier que le widget s'affiche sur la page
✅ Vérifier que les gaps s'affichent
✅ Vérifier que les formations sont listées
✅ Vérifier que les barres de score s'animent
✅ Cliquer sur "Actualiser" pour tester le rechargement
```

---

## 🔍 Dépannage

### ❌ Erreur : "Cannot find module RecommandationService"

**Solution** :
- Vérifier le chemin : `../services/RecommandationService` (pas `../../`)
- S'assurer que `RecommandationService.ts` existe dans `src/shared/services/`

### ❌ Erreur : "Lists 'Formations' not found"

**Solution** :
- Vérifier que la liste existe dans SharePoint
- Vérifier le nom exact (respecter la casse)
- Vérifier les permissions d'accès

### ❌ Erreur : "JSON.parse error"

**Solution** :
- Vérifier que les champs JSON sont valides :
  ```typescript
  // ❌ Mauvais
  CompetencesActuelles: "['Python', 'React']"  // Guillemets simples!
  
  // ✅ Bon
  CompetencesActuelles: JSON.stringify(['Python', 'React'])
  ```

### ❌ Aucune recommandation générée

**Solution** :
- Vérifier que l'employé a des gaps :
  ```typescript
  const gaps = RecommandationService.calculerGaps(employe);
  console.log('Gaps:', gaps); // Doit avoir au moins 1
  ```
- Vérifier que des formations existent avec des compétences correspondantes
- Vérifier que la formation n'a pas déjà été suivie par l'employé

### ❌ Erreur 400 ou 401 SharePoint

**Solution** :
- Vérifier les permissions : utilisateur doit avoir **Read** sur les listes
- Vérifier que `PnPService` est bien initialisé avec le contexte SPFx

---

## 📊 Optimisations futures

### 1. Cache en mémoire

```typescript
private static cache: Map<number, IRecommandation[]> = new Map();
private static cacheTimeout: number = 3600000; // 1 heure

static async recommander(employeId: number, topN: number = 5): Promise<IRecommandation[]> {
  // Vérifier le cache
  if (this.cache.has(employeId)) {
    console.log('📦 Résultats depuis le cache');
    return this.cache.get(employeId)!;
  }

  // Calcul normal...
  const resultats = await this.recommanderComplet(employeId, topN);
  
  // Stocker dans le cache
  this.cache.set(employeId, resultats);
  setTimeout(() => this.cache.delete(employeId), this.cacheTimeout);

  return resultats;
}
```

### 2. Pagination pour 100+ formations

```typescript
static async recommendanderAvecPagination(
  employeId: number,
  page: number = 0,
  pageSize: number = 20
): Promise<{ results: IRecommandation[], hasMore: boolean }> {
  // Implémenter la pagination
}
```

### 3. Machine Learning avancé

- Utiliser **Collaborative Filtering** avec Matrix Factorization
- Implémenter **A/B Testing** des poids (50/30/20)
- Ajouter **feedback** utilisateur pour améliorer les poids

---

## 📚 Références

- **Cours DataCamp** : Recommender Systems (Chapitre 2 - Content-Based)
- **Documentation PnPjs** : https://pnp.github.io/pnpjs/
- **Similarité Cosinus** : https://en.wikipedia.org/wiki/Cosine_similarity

---

**Créé par** : Architecture SkillFlow 2026  
**Date** : Avril 2026  
**Durée implémentation estimée** : 2-3 heures
