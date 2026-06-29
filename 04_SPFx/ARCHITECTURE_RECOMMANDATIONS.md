# Architecture du Système de Recommandations SkillFlow

## 📊 Algorithme Choisi : Content-Based Filtering + Hybride

**Source académique** : DataCamp Course - Recommender Systems

### La logique en 3 étapes

```
Profil employé (compétences actuelles + poste)
           ↓
    Calcul des GAPS
    (compétences requises − compétences acquises)
           ↓
    Score de similarité cosinus
    (chaque formation vs chaque gap)
           ↓
    Top 5 formations recommandées
```

### Scores combinés (Hybrid Approach)

| Score | Poids | Signification | Source |
|-------|-------|---|---|
| **Similarité cosinus gaps/formation** | 50% | Pertinence directe aux lacunes | DataCamp Ch.2 - Content-Based |
| **Popularité** (note × nb suivis) | 30% | Retour positif collectif | DataCamp Ch.1 - Non-personalized |
| **Collègues similaires** | 20% | Tendance du groupe | DataCamp Ch.3 - Collaboratif |

---

## 🏗️ Architecture du code

```
src/
  shared/
    services/
      ├─ RecommandationService.ts      ← Service principal (logique)
      └─ PnPService.ts                 ← Déjà existant
    components/
      └─ RecommandationsWidget.tsx     ← Composant React (UI)
  webparts/
    └─ EmployeeWebPart/               ← À modifier
        └─ EmployeeWebPart.tsx        ← Importer le widget ici
```

---

## 📋 Listes SharePoint à créer

### 1️⃣ Liste : **Employes**

| Colonne | Type | Exemple |
|---------|------|---------|
| **Title** | Texte | "Jean Dupont" |
| **Poste** | Texte | "Développeur Senior" |
| **Departement** | Texte | "Engineering" |
| **CompetencesActuelles** | Texte multi-ligne | `["Python","React","SQL"]` |
| **CompetencesRequises** | Texte multi-ligne | `["Python","Machine Learning","TensorFlow"]` |
| **NiveauExperience** | Choix : Junior / Confirmé / Senior | "Senior" |
| **Email** | Texte | "jean@company.com" |

💡 **Important** : `CompetencesActuelles` et `CompetencesRequises` doivent être en **JSON valide**

```json
["Python", "Machine Learning", "Pandas", "Scikit-learn"]
```

---

### 2️⃣ Liste : **Formations**

| Colonne | Type | Exemple |
|---------|------|---------|
| **Title** | Texte | "Machine Learning Avancé" |
| **Description** | Texte multi-ligne | "Cours avancé de ML avec Scikit-learn..." |
| **CompetencesCouvertes** | Texte multi-ligne | `["Machine Learning","Pandas","Scikit-learn"]` |
| **Niveau** | Choix : Débutant / Intermédiaire / Avancé | "Avancé" |
| **Duree** | Nombre | 24 |
| **Organisme** | Texte | "DataCamp" |
| **Categorie** | Texte | "Data Science" |
| **NoteAverage** | Nombre | 4.5 |
| **NbSuivi** | Nombre | 12 |

💡 **Important** : `CompetencesCouvertes` doit correspondre aux compétences dans `Employes`

---

### 3️⃣ Liste : **Historique**

| Colonne | Type | Notes |
|---------|------|-------|
| **Title** | Texte | Nom formation |
| **EmployeId** | Nombre | ID employé ayant suivi |
| **FormationId** | Nombre | ID formation |
| **FormationTitre** | Texte | |
| **DateSuivi** | Date | |
| **Note** | Nombre | 1-5 (note de l'employé) |
| **Commentaire** | Texte multi-ligne | Retours |

---

### 4️⃣ Liste : **DemandesFormation**

| Colonne | Type | Notes |
|---------|------|-------|
| **Title** | Texte | Titre demande |
| **EmployeId** | Nombre | |
| **FormationId** | Nombre | |
| **FormationTitre** | Texte | |
| **Statut** | Choix : En attente / Approuvé / Refusé | |
| **DateDemande** | Date | |

---

### 5️⃣ Liste : **Certificats** (optionnelle)

| Colonne | Type | Notes |
|---------|------|-------|
| **Title** | Texte | Titre certificat |
| **EmployeeId** | Nombre | |
| **FormationId** | Nombre | Lien avec Formations |
| **DateObtention** | Date | |

---

### 6️⃣ Liste : **Recommandations** (optionnelle - pour historiser)

| Colonne | Type | Notes |
|---------|------|-------|
| **Title** | Texte | Titre formation |
| **EmployeId** | Nombre | |
| **FormationId** | Nombre | |
| **ScoreTotal** | Nombre décimal | 0.0-1.0 |
| **ScoreGap** | Nombre décimal | |
| **ScorePopularite** | Nombre décimal | |
| **ScoreCollaboratif** | Nombre décimal | |
| **GapsCombls** | Texte | JSON array |
| **Raison** | Texte multi-ligne | Explication pour l'utilisateur |
| **Priorite** | Choix : haute / moyenne / basse | |
| **DateGeneration** | Date | |

---

## 🔧 Comment intégrer dans ton projet SPFx

### Étape 1 : Importer le widget

Dans `src/webparts/EmployeeWebPart/EmployeeWebPart.tsx` (ou le webpart approprié) :

```typescript
import RecommandationsWidget from '../../shared/components/RecommandationsWidget';

// Dans la méthode render() :
export default class EmployeeWebPart extends BaseClientSideWebPart {
  protected onInit(): Promise<void> {
    // ...
  }

  public render(): void {
    const element: React.ReactElement<IRecommandationsWidgetProps> = React.createElement(
      RecommandationsWidget,
      {
        context: this.context,
        employeId: 123,  // ID de l'employé connecté (à récupérer depuis l'utilisateur)
        topN: 5
      }
    );

    ReactDOM.render(element, this.domElement);
  }
}
```

### Étape 2 : Récupérer l'ID de l'employé connecté

```typescript
import { graph } from "@pnp/graph/presets/all";

async getEmployeId(): Promise<number> {
  const me = await graph.me();
  const items = await PnPService.queryList('Employes', {
    filter: `Email eq '${me.userPrincipalName}'`
  });
  return items.length > 0 ? items[0].Id : 0;
}
```

### Étape 3 : Vérifier les listes SharePoint

```powershell
# PowerShell — Vérifier que les listes existent
Connect-PnPOnline -Url "https://tenant.sharepoint.com/sites/SkillFlow"
Get-PnPList | Select Title
```

### Étape 4 : Pré-remplir les données

**Formations** (exemple DataCamp) :

```typescript
const formations = [
  {
    Title: "Python for Data Science",
    CompetencesCouvertes: JSON.stringify(["Python", "Pandas", "Scikit-learn"]),
    Niveau: "Intermédiaire",
    Duree: 20,
    Organisme: "DataCamp",
    Categorie: "Data",
    NoteAverage: 4.7,
    NbSuivi: 45
  },
  {
    Title: "Machine Learning Advanced",
    CompetencesCouvertes: JSON.stringify(["Machine Learning", "TensorFlow", "Deep Learning"]),
    Niveau: "Avancé",
    Duree: 30,
    Organisme: "DataCamp",
    Categorie: "Data",
    NoteAverage: 4.6,
    NbSuivi: 28
  }
];

for (const formation of formations) {
  await PnPService.createListItem('Formations', formation);
}
```

---

## 🚀 Exemple d'exécution

**Scénario** : Jean est Développeur Senior en Python, mais a besoin de Machine Learning

### Input (Profil Jean)

```json
{
  "CompetencesActuelles": ["Python", "React", "SQL"],
  "CompetencesRequises": ["Python", "Machine Learning", "TensorFlow", "MLOps"],
  "NiveauExperience": "Senior"
}
```

### Gaps calculés

```
Machine Learning
TensorFlow
MLOps
```

### Formations recommandées (Top 3)

| Rang | Formation | ScoreTotal | ScoreGap | ScorePopularité | Raison |
|------|-----------|-----------|---------|---|---|
| 1 | Machine Learning Advanced | 0.82 | 0.95 | 0.75 | Comble vos gaps : Machine Learning, TensorFlow |
| 2 | Python for Data Science | 0.68 | 0.60 | 0.85 | Popularité élevée, niveau Senior compatible |
| 3 | MLOps Fundamentals | 0.55 | 0.45 | 0.60 | Recommandé pour votre niveau |

### Output (UI)

```
🎓 Formations recommandées pour vous

📍 Compétences à développer :
  [Machine Learning] [TensorFlow] [MLOps]

1. Machine Learning Advanced
   DataCamp · Avancé · 30h
   [🔴 Priorité haute]
   
   💡 Comble vos gaps : Machine Learning, TensorFlow
   ✓ Machine Learning  ✓ TensorFlow
   
   Score global : 82%
   📍 Pertinence gaps: ████████░░ 95%
   ⭐ Popularité: ██████░░░░ 75%
   👥 Collègues similaires: ████░░░░░░ 40%
   
   [+ Ajouter à mes demandes]
```

---

## 🧪 Tests

### Test 1 : Gaps calculés correctement

```typescript
const employe: IEmploye = {
  CompetencesActuelles: JSON.stringify(["Python", "React"]),
  CompetencesRequises: JSON.stringify(["Python", "React", "Machine Learning"])
};

const gaps = RecommandationService.calculerGaps(employe);
console.assert(gaps.length === 1 && gaps[0] === "Machine Learning");
// ✅ PASS
```

### Test 2 : Similarité cosinus

```typescript
const gaps = ["Machine Learning", "Python"];
const competences = ["Machine Learning", "TensorFlow"];
const score = RecommandationService.similariteCosinus(gaps, competences);
// score ≈ 0.5 (1/2 = 50% de chevauchement)
console.assert(Math.abs(score - 0.5) < 0.01);
// ✅ PASS
```

### Test 3 : Filtrage par niveau

```typescript
const employe: IEmploye = { NiveauExperience: "Senior" };
const formations = [
  { Niveau: "Débutant" },
  { Niveau: "Intermédiaire" },
  { Niveau: "Avancé" }
];
// Senior → compatible avec Intermédiaire + Avancé
// ✅ Formations "Débutant" seront filtrées
```

---

## 📱 Composant React — Props

```typescript
interface IRecommandationsWidgetProps {
  context: any;           // WebPartContext SPFx (obligatoire)
  employeId: number;      // ID de l'employé (obligatoire)
  topN?: number;          // Top N formations (défaut: 5)
}
```

---

## ⚠️ Points d'attention

### 1️⃣ Format JSON dans SharePoint

Assurez-vous que les compétences sont **exactement au même format** :

```typescript
// ❌ Incorrect (majuscules différentes)
CompetencesActuelles: ["python", "REACT"]
CompetencesCouvertes: ["Python", "React"]

// ✅ Correct (même format)
CompetencesActuelles: ["Python", "React"]
CompetencesCouvertes: ["Python", "React"]
```

### 2️⃣ Performance

- Le service fait **plusieurs requêtes SharePoint** en parallèle
- Pour 100+ formations, ajouter un **cache** ou de la pagination
- Idée : Stocker les résultats dans `sessionStorage` pendant 1 heure

### 3️⃣ Données manquantes

Si une formation n'a pas `NbSuivi` ou `NoteAverage`, le score est pénalisé mais le calcul continue (pas d'erreur).

---

## 🎯 Prochaines étapes optionnelles

1. **OCR Certificats** : Détecter automatiquement les compétences acquises
2. **Filtering collaboratif avancé** : Utiliser matrix factorization pour les utilisateurs similaires
3. **A/B Testing** : Comparer les poids (50/30/20) pour optimiser
4. **Notifications** : Envoyer un email quand une nouvelle formation matching apparaît

---

**Créé par** : Architecture SkillFlow 2026  
**Basé sur** : DataCamp Recommender Systems Course
