# 📦 Guide de Déploiement SPFx — NavBar SkillFlow

## ✅ Build Status
- ✅ TypeScript compilé
- ✅ Bundle généré
- ✅ Package créé : `sharepoint/solution/skillflow-navbar.sppkg`

---

## 🎯 **Étape 1 : Accéder au SharePoint App Catalog**

### Prérequis
- Accès administrateur au tenant Microsoft 365
- URL du site SkillFlow

### Procédure
1. Allez à : **https://[votre-tenant].sharepoint.com/sites/appcatalog** (site App Catalog)
   - *(Si vous ne l'avez pas, créez-le : SharePoint Admin Center > Apps > App Catalog)*

2. Cliquez sur **"Distribute apps for SharePoint"**

3. Uploadez le fichier : `sharepoint/solution/skillflow-navbar.sppkg`
   - Cochez : ✅ "Trust Client-Side Solution"

---

## 📍 **Étape 2 : Activer la NavBar UNIQUEMENT pour SkillFlow**

L'Application Customizer ne s'activera que si vous la déployez au site SkillFlow.

### Option A : Déploiement via SharePoint Admin Center (Recommandé)

1. Allez à **SharePoint Admin Center** > **Apps** > **My apps**

2. Trouvez **"SkillFlow Navigation Extensions"**

3. Cliquez sur **"..."** > **"Manage App"**

4. Sous **Deploy to sites**, sélectionnez **SkillFlow site uniquement**

5. Cliquez **Deploy**

### Option B : Déploiement via PowerShell (Avancé)

```powershell
# Connexion
Connect-PnPOnline -Url https://[tenant].sharepoint.com/sites/skillflow -Interactive

# Installer l'extension
Add-PnPApp -Path "C:\chemin\vers\skillflow-navbar.sppkg" -Scope Tenant -Publish

# Vérifier l'installation
Get-PnPApp | Where { $_.Title -eq "SkillFlow Navigation Extensions" }
```

---

## ⚙️ **Étape 3 : Activer l'Extension au Niveau du Site**

### Via Interface SharePoint
1. Accédez à votre site SkillFlow
2. **Paramètres du site** > **Gestion des applications**
3. Cherchez **"SkillFlow Navigation Extensions"**
4. Cliquez pour l'activer

### Via PowerShell
```powershell
# Connexion au site SkillFlow
Connect-PnPOnline -Url https://[tenant].sharepoint.com/sites/skillflow -Interactive

# Activer l'Application Customizer
$customAction = Add-PnPCustomAction -Scope Site `
  -Name "SkillFlowNav" `
  -Title "SkillFlow Navigation" `
  -Location "ClientSideExtension.ApplicationCustomizer" `
  -ClientSideComponentId "618e472d-872f-4a9c-a1d2-763459c01f82"

Write-Host "Extension activée : $($customAction.Id)"
```

---

## 🧪 **Étape 4 : Tester la NavBar**

1. Allez à votre site **SkillFlow**
2. Recharchez la page (Ctrl+F5 pour purger le cache)
3. Vous devriez voir la **barre de tabs** en haut :
   ```
   ┌─────────────────────────────────────────┐
   │ 🟡 B  BEEXPERT  🏠 📊 👁️ 📋 ✅ 🎬 📢 👥 │
   └─────────────────────────────────────────┘
   ```

---

## ❌ **Si la NavBar n'apparaît pas**

### Checklist de diagnostic

1. **Vérifiez l'activation de l'extension**
   ```powershell
   Connect-PnPOnline -Url https://[tenant].sharepoint.com/sites/skillflow -Interactive
   Get-PnPCustomAction -Scope Site | Select Title, Location
   ```

2. **Videz le cache du navigateur**
   - Ctrl + Shift + Delete
   - Supprimez les fichiers temporaires SharePoint

3. **Vérifiez les erreurs JavaScript**
   - Ouvrez F12 > Console
   - Cherchez les erreurs contenant "skillflow" ou "618e472d"

4. **Réactivez la solution**
   ```powershell
   # Désactiver
   Remove-PnPCustomAction -Identity [GUID de l'extension] -Scope Site -Force
   
   # Réactiver
   Add-PnPCustomAction -Scope Site -Name "SkillFlowNav" `
     -Title "SkillFlow Navigation" `
     -Location "ClientSideExtension.ApplicationCustomizer" `
     -ClientSideComponentId "618e472d-872f-4a9c-a1d2-763459c01f82"
   ```

---

## 🔐 **Important : Ne pas appliquer à tous les sites**

**⚠️ ATTENTION ⚠️**

Pour éviter que la navbar ne s'affiche **sur tous les sites du tenant**, vous **AVEZ BESOIN** DE :

### ❌ NE PAS FAIRE
```powershell
# ❌ Cela applique à TOUS les sites du tenant !
Add-PnPCustomAction -Scope Web ...  # ← Mauvais, trop large
```

### ✅ FAIRE
```powershell
# ✅ Cela n'affecte que le site SkillFlow
Connect-PnPOnline -Url https://[tenant].sharepoint.com/sites/skillflow -Interactive
Add-PnPCustomAction -Scope Site ...  # ← Correct, limité à ce site
```

---

## 📊 **Configuration de la NavBar**

### Personnaliser les onglets

Modifiez le tableau `navTabs` dans `NavHeader.tsx` :

```typescript
private navTabs: NavTab[] = [
  { id: 'accueil', label: 'Accueil Employé', icon: '🏠' },
  { id: 'dashboard', label: 'Dashboard RH', icon: '📊' },
  // ... ajouter/modifier selon vos besoins
];
```

### Personnaliser les couleurs

Modifiez les variables CSS dans `NavHeader.module.scss` :

```scss
:host ::ng-deep {
  --navy: #1B2559;      // Bleu marine
  --gold: #F5A623;      // Or/Gold
  // ... autres couleurs
}
```

---

## 📁 **Fichiers clés**

| Fichier | Description |
|---------|------------|
| `sharepoint/solution/skillflow-navbar.sppkg` | Package à déployer |
| `src/skillFlowNav/components/NavHeader.tsx` | Composant principal |
| `src/skillFlowNav/components/NavHeader.module.scss` | Styles |
| `src/skillFlowNav/skillFlowNavApplicationCustomizer.manifest.json` | Manifest |

---

## ✅ Checklist de Déploiement

- [ ] Build réussi (`npx gulp build`)
- [ ] Bundle créé (`npx gulp bundle`)
- [ ] Package généré (`npx gulp package-solution`)
- [ ] `.sppkg` uploadé au App Catalog
- [ ] Extension déployée au site SkillFlow uniquement
- [ ] Custom Action activée au niveau du site SkillFlow
- [ ] NavBar visible après rechargement de page
- [ ] Onglets navigables et styles corrects

---

## 🆘 Support

Pour regénérer le package après modifications :

```bash
cd C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\navbar

# Nettoyer
npx gulp clean

# Rebuild complet
npx gulp build

# Bundle
npx gulp bundle

# Package
npx gulp package-solution
```

Le fichier `.sppkg` mise à jour se trouvera à :
```
sharepoint/solution/skillflow-navbar.sppkg
```
