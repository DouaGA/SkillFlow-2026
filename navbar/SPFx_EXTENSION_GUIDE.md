# 🛠️ Création d'Extension SPFx — Guide Complet

## 📌 Ce que vous avez créé

Vous venez de créer une **SPFx Application Customizer Extension** qui:
- ✅ Remplace la barre de navigation par défaut de SharePoint
- ✅ Affiche une navbar personnalisée avec 5 portails
- ✅ Contient le code inliné (pas de dépendance externe)
- ✅ S'applique au niveau site (suiteBarDelta)

---

## 🏗️ Structure d'une Extension SPFx

```
skillflow-navbar/
├── src/
│   └── skillFlowNav/
│       ├── SkillFlowNavApplicationCustomizer.ts    ← POINT D'ENTRÉE
│       ├── skillFlowNavApplicationCustomizer.manifest.json  ← CONFIG
│       ├── ISkillFlowNavApplicationCustomizerProperties.ts
│       ├── components/
│       │   ├── NavHeader.tsx
│       │   └── NavHeader.module.scss
│       └── loc/
│           └── mystrings.en-us.json
├── config/
│   ├── package-solution.json
│   ├── serve.json
│   └── write-manifests.json
├── sharepoint/solution/
│   └── skillflow-navbar.sppkg            ← FICHIER À DÉPLOYER
├── package.json
├── gulpfile.js
└── tsconfig.json
```

---

## 🎯 Types d'Extensions SPFx

### 1️⃣ **Application Customizer** (CE QUE VOUS AVEZ)
- Modifie la page entière
- Accès au Top/Bottom placeholder
- Remplace/masque des éléments
- **Votre cas** : Remplace suiteBarDelta

```typescript
export default class MyCustomizer extends BaseApplicationCustomizer<IMyCustomizerProperties> {
  public onInit(): Promise<void> {
    // Code s'exécute quand la page charge
  }
}
```

### 2️⃣ **Field Customizer**
- Modifie l'affichage d'une colonne SharePoint
- Appliqué aux listes/bibliothèques

```typescript
export default class MyFieldCustomizer extends BaseFieldCustomizer<IMyFieldCustomizerProperties> {
  public onRender(): void {
    // Personnalise le rendu du champ
  }
}
```

### 3️⃣ **Command Set**
- Ajoute des boutons/actions aux barres d'outils
- Contextuels aux listes/documents

```typescript
export default class MyCommandSet extends BaseListViewCommandSet<IMyCommandSetProperties> {
  onExecute(event: IListViewCommandSetExecuteEventParameters): void {
    // Gère l'action du bouton
  }
}
```

### 4️⃣ **Search Results Web Part**
- Personnalise l'affichage des résultats de recherche

---

## 📋 Fichiers Clés d'une Extension

### 1. **SkillFlowNavApplicationCustomizer.ts**
```typescript
export default class SkillFlowNavApplicationCustomizer 
  extends BaseApplicationCustomizer<ISkillFlowNavApplicationCustomizerProperties> {
  
  public onInit(): Promise<void> {
    // Appelé au chargement de la page
    // Retourne une Promise
  }
}
```

### 2. **skillFlowNavApplicationCustomizer.manifest.json**
```json
{
  "id": "618e472d-872f-4a9c-a1d2-763459c01f82",
  "alias": "SkillFlowNavApplicationCustomizer",
  "componentType": "Extension",
  "extensionType": "ApplicationCustomizer",
  "name": "SkillFlow Global Navigation",
  "requiresCustomScript": true
}
```

### 3. **ISkillFlowNavApplicationCustomizerProperties.ts**
```typescript
// Interface pour les propriétés de l'extension
export interface ISkillFlowNavApplicationCustomizerProperties {
  // Propriétés personnalisées (optionnelles)
}
```

---

## 🚀 Procédure de Création d'une Nouvelle Extension SPFx

### Étape 1: Prérequis
```bash
# Installer Yeoman et générateur SPFx
npm install -g yo @microsoft/generator-sharepoint

# Installer les outils de build
npm install -g @microsoft/sp-build-web
```

### Étape 2: Générer le Projet
```bash
# Créer nouveau dossier
mkdir my-spfx-extension
cd my-spfx-extension

# Générer le projet
yo @microsoft/sharepoint --extension
```

**Questions du générateur:**
```
? What is your solution name? (my-spfx-extension) →
? Which type of client-side component to create? (Extension)
? Which type of extension?
  ❯ Application Customizer
    Field Customizer
    Command Set
    Search Results Web Part

? What is your application customizer name? (MyCustomizer)
```

### Étape 3: Structure Générale
```
my-spfx-extension/
├── src/extensions/myCustomizer/
│   ├── MyCustomizerApplicationCustomizer.ts      ← Main class
│   ├── myCustomizerApplicationCustomizer.manifest.json
│   ├── IMyCustomizerApplicationCustomizerProperties.ts
│   └── loc/mystrings.d.ts

├── config/                                        ← Configuration
├── lib/                                           ← Compilé
├── sharepoint/solution/                          ← Package .sppkg
└── package.json
```

---

## 💻 Code Minimal d'une Extension

```typescript
import { Log } from '@microsoft/sp-core-library';
import { BaseApplicationCustomizer } from '@microsoft/sp-application-base';
import { IMyExtensionProperties } from './IMyExtensionProperties';

export default class MyExtension extends BaseApplicationCustomizer<IMyExtensionProperties> {
  public onInit(): Promise<void> {
    Log.info('MyExtension', 'Initialized');
    
    // Votre logique ici
    // Accès au DOM: document.getElementById(...)
    // Accès au contexte SharePoint: this.context
    
    return Promise.resolve();
  }
}
```

---

## 🎨 Accès aux Placeholders (Application Customizer)

```typescript
import { PlaceholderContent, PlaceholderName } from '@microsoft/sp-application-base';

export default class MyCustomizer extends BaseApplicationCustomizer {
  public onInit(): Promise<void> {
    // Placeholder en haut de la page
    const topPlaceholder = this.context.placeholderProvider.tryCreateContent(
      PlaceholderName.Top,
      { onDispose: this.onDispose.bind(this) }
    );

    // Placeholder en bas
    const bottomPlaceholder = this.context.placeholderProvider.tryCreateContent(
      PlaceholderName.Bottom,
      { onDispose: this.onDispose.bind(this) }
    );

    if (topPlaceholder) {
      // Renderez votre contenu React ici
      topPlaceholder.domElement.innerHTML = '<div>Mon contenu</div>';
    }

    return Promise.resolve();
  }

  protected onDispose(): void {
    // Nettoyage
  }
}
```

---

## 📦 Commandes de Build

```bash
# Développement
npm run build              # Compile TypeScript
npm run bundle             # Crée les bundles JS
npm run package            # Crée le .sppkg (debug)

# Production
npm run package-ship       # Crée le .sppkg optimisé

# Développement local
npm run serve              # Lance le serveur local
gulp trust-dev-cert        # Accepte le certificat SSL

# Nettoyage
npm run clean              # Supprime tous les fichiers générés
```

---

## 🔧 Intégration React (Comme votre Extension)

```typescript
import * as React from 'react';
import * as ReactDOM from 'react-dom';

class MyComponent extends React.Component {
  render() {
    return React.createElement('div', null, 'Bonjour SharePoint!');
  }
}

export default class MyCustomizer extends BaseApplicationCustomizer {
  public onInit(): Promise<void> {
    const element = React.createElement(MyComponent);
    const topPlaceholder = this.context.placeholderProvider.tryCreateContent(
      PlaceholderName.Top
    );
    
    if (topPlaceholder) {
      ReactDOM.render(element, topPlaceholder.domElement);
    }
    
    return Promise.resolve();
  }
}
```

---

## 📍 Déploiement d'une Extension

### Étape 1: Créer le Package
```bash
npm run package-ship
# Génère: sharepoint/solution/my-extension.sppkg
```

### Étape 2: Upload au App Catalog
```
1. Allez à: https://[tenant].sharepoint.com/sites/appcatalog
2. Cliquez: "Distribute apps for SharePoint"
3. Upload le fichier .sppkg
4. Cochez: "Trust Client-Side Solution"
```

### Étape 3: Déployer au Site
```powershell
Connect-PnPOnline -Url https://[tenant].sharepoint.com/sites/mysite -Interactive

Add-PnPCustomAction -Scope Site `
  -Name "MyExtension" `
  -Title "My Extension" `
  -Location "ClientSideExtension.ApplicationCustomizer" `
  -ClientSideComponentId "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
```

### Étape 4: Tester
```
1. Accédez au site
2. Pressez Ctrl+F5 (purge cache)
3. Votre extension devrait s'afficher
```

---

## ✅ Votre Extension (SkillFlow)

**Ce que vous avez créé:** ✅

```typescript
// Classe principale
export default class SkillFlowNavApplicationCustomizer 
  extends BaseApplicationCustomizer<ISkillFlowNavApplicationCustomizerProperties>

// Composant React inliné
class NavHeaderComponent extends React.Component

// Détecte et remplace suiteBarDelta
const suiteBarDelta = document.getElementById('suiteBarDelta');
suiteBarDelta.style.display = 'none'; // Cache
// Rend le composant à sa place

// 5 portails avec sous-onglets
const NAV_PORTALS = [
  { id: 'employee', subTabs: [...] },
  { id: 'manager', subTabs: [...] },
  // ...
]
```

**Prochaines étapes:**
1. ✅ Code compilé avec succès
2. 📦 Créer le package: `npm run package-ship`
3. 🚀 Déployer vers App Catalog
4. 🎯 Activer sur le site SkillFlow
5. ✨ Voir la navbar personnalisée!

---

## 🐛 Troubleshooting

### Extension ne charge pas
```
→ Vérifiez le Component ID dans manifest.json
→ Vérifiez que le package est truté dans App Catalog
→ Check les logs du navigateur (F12)
```

### Erreur "Cannot read properties of undefined"
```
→ Assurez-vous que le DOM element existe
→ Utilisez setTimeout() pour attendre le DOM
→ Vérifiez les imports React
```

### Build échoue
```
npm run clean
rm -rf node_modules
npm install
npm run build
```

---

## 📚 Ressources Utiles

- Microsoft SPFx Documentation: https://docs.microsoft.com/en-us/sharepoint/dev/spfx/
- SPFx Samples: https://github.com/pnp/sp-dev-fx-extensions
- Yeoman Generator: https://www.npmjs.com/package/@microsoft/generator-sharepoint

---

## 🎉 Vous Êtes Prêt!

Votre extension SPFx personnalisée:
- ✅ Compile sans erreurs
- ✅ Contient toute la logique inlinée
- ✅ Remplace la navbar SharePoint
- ✅ Affiche 5 portails avec 20 sous-onglets
- 🚀 Prête pour le déploiement!

**Prochaine commande:**
```bash
npm run package-ship
```
