🚀 QUICK START — DÉMARRER EN 5 MINUTES
=====================================

📌 **Objectif**: Avoir le système de recommandations fonctionnel en 5 minutes

---

## ⏱️ MINUTE 1 : Setup SharePoint

```powershell
# Terminal PowerShell (Admin)

# 1. Installer PnP.PowerShell (si pas déjà fait)
Install-Module PnP.PowerShell -Force

# 2. Exécuter le script d'initialisation
cd "c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx"

.\Initialize-SkillFlowLists.ps1 `
  -SiteUrl "https://VOTRE_TENANT.sharepoint.com/sites/SkillFlow" `
  -AddSampleData
```

**Résultat attendu**: 6 listes créées + données exemple

✅ **Étape 1 complète!**

---

## ⏱️ MINUTE 2 : Vérifier l'intégrité

```powershell
.\Verify-SkillFlowSetup.ps1 `
  -SiteUrl "https://VOTRE_TENANT.sharepoint.com/sites/SkillFlow" `
  -Verbose
```

**Résultat attendu**: ✅ OK (tout vert)

✅ **Étape 2 complète!**

---

## ⏱️ MINUTE 3 : Compiler le code

```bash
# Terminal CMD/PowerShell

npm run build
```

**Résultat attendu**: 0 erreurs TypeScript

✅ **Étape 3 complète!**

---

## ⏱️ MINUTE 4 : Lancer en local

```bash
npm run serve
```

**Résultat attendu**: Application démarre sur http://localhost:4321

✅ **Étape 4 complète!**

---

## ⏱️ MINUTE 5 : Tester le widget

### Dans VS Code:

1. **Ajouter au webpart** (copier dans votre webpart):

```typescript
import RecommandationsWidget from '../../shared/components/RecommandationsWidget';

// Dans render():
<RecommandationsWidget
  context={this.context}
  employeId={1}  // ID d'un employé du test
  topN={5}
/>
```

2. **Vérifier dans le browser**:
   - Ouvrir http://localhost:4321
   - Voir les recommandations affichées
   - Voir les scores (🔴 haute / 🟡 moyenne / ⚪ basse)

✅ **Étape 5 complète!**

---

## 🎉 FAIT! En 5 minutes vous avez:

✅ 6 listes SharePoint créées  
✅ Données de test chargées  
✅ Code compilé  
✅ Application locale lancée  
✅ Widget affichant recommandations  

---

## 🤔 Ça ne marche pas?

### Problème 1: "PowerShell: Module not found"
```powershell
# Installer
Install-Module PnP.PowerShell -Force
```

### Problème 2: "SharePoint: Permission denied"
→ Vérifier vous êtes admin du site

### Problème 3: "npm: Command not found"
→ Installer NodeJS v16+ : https://nodejs.org

### Problème 4: "Aucune recommandation affichée"
→ Vérifier console browser (F12)  
→ Vérifier listes dans SharePoint existent

---

## 📚 Prochaines étapes?

**Après les 5 minutes**:
1. Lire [README_RECOMMANDATIONS.md](README_RECOMMANDATIONS.md) (15 min)
2. Lire [ALGORITHME_CHOISI.md](ALGORITHME_CHOISI.md) (20 min)
3. Intégrer dans votre webpart réel (30 min)
4. Tester avec vraies données (1h)
5. Déployer en production (suivre [PLAN_ACTION_2SEMAINES.md](PLAN_ACTION_2SEMAINES.md))

---

## 💡 Conseils

- **Pour voir rapidement les recommandations**: Éditez manuellement dans SharePoint employé ID=1
- **Pour comprendre l'algorithme**: Lire la page "Formule mathématique" dans [ALGORITHME_CHOISI.md](ALGORITHME_CHOISI.md)
- **Pour configurer autrement**: Modifier fichier [RecommandationConfig.ts](src/shared/services/RecommandationConfig.ts)

---

## 🎯 Résumé des fichiers clés

| Fichier | Utilité |
|---------|---------|
| `Initialize-SkillFlowLists.ps1` | Créer listes SharePoint |
| `Verify-SkillFlowSetup.ps1` | Vérifier tout va bien |
| `RecommandationService.ts` | Logique algorithme |
| `RecommandationsWidget.tsx` | Interface React |
| `README_RECOMMANDATIONS.md` | Documentation complète |

---

**🚀 Maintenant vous êtes prêt!**

Continuez avec [README_RECOMMANDATIONS.md](README_RECOMMANDATIONS.md) pour plus de détails.
