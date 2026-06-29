# 📋 GUIDE: REMPLIR VOS LISTES SHAREPOINT

**Problème rencontré**: PowerShell 5.1 n'est pas compatible avec PnP.PowerShell v3.x

**SOLUTION**: Utilisez PowerShell 7 (gratuit, moderne, performant) ✅

---

## 🚀 OPTION 1: PowerShell 7 (RECOMMANDÉ)

### Étape 1: Installer PowerShell 7

1. Ouvrez **Windows Terminal** (Ctrl+Alt+T ou cherchez "Windows Terminal")
2. Ou installez depuis: https://github.com/PowerShell/PowerShell/releases (pwsh.exe)
3. Téléchargez et installez la version latest

### Étape 2: Ouvrir PowerShell 7 Terminal

```powershell
# Dans Windows Terminal, sélectionnez "PowerShell" au lieu de "Command Prompt"
```

### Étape 3: Installer PnP.PowerShell

```powershell
Install-Module -Name PnP.PowerShell -Repository PSGallery -Force
```

### Étape 4: Exécuter les scripts

```powershell
# Naviguer au dossier
cd "c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx\scripts"

# Exécuter les 3 scripts
.\populate-competences-data.ps1
.\populate-rh-data.ps1
.\populate-formateur-data.ps1
```

**Quand les scripts demandent "Authentification":**
- Cliquez sur le lien qui s'affiche
- Connectez-vous avec votre compte Microsoft/SharePoint
- Autorisez PnP à accéder à SharePoint
- Le script continue automatiquement

---

## 🔄 OPTION 2: REST API (PowerShell 5.1)

Si vous devez rester sur PowerShell 5.1:

```powershell
# Naviguer au dossier
cd "c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx\scripts"

# Exécuter avec REST API
.\populate-competences-rest.ps1
```

**Quand demandé:**
- Entrez votre email SharePoint
- Entrez votre mot de passe
- Le script remplit les listes

---

## 📝 OPTION 3: Manuel via SharePoint (Fallback)

Si les scripts ne fonctionnent pas:

### Remplir Competences (12 items)

1. Allez sur: https://yml6b.sharepoint.com/sites/SkillFlow
2. Cliquez sur **Competences** (dans la barre de navigation)
3. Cliquez sur **+ Nouveau** et ajoutez:

```
1. Title: "Excel Avance"
   Categorie: "Informatique"
   Niveau: "Expert"
   Description: "Maitrise Excel avec fonctions avancees"
   Status: "Active"

2. Title: "Power BI"
   Categorie: "Data Analytics"
   Niveau: "Intermediaire"
   Description: "Creation de dashboards et rapports BI"
   Status: "Active"

3. Title: "Python"
   Categorie: "Programmation"
   Niveau: "Intermediaire"
   Description: "Programmation Python et scripting"
   Status: "Active"

4. Title: "Leadership"
   Categorie: "Management"
   Niveau: "Expert"
   Description: "Competences de management et leadership"
   Status: "Active"

5. Title: "Gestion de Projet"
   Categorie: "Gestion"
   Niveau: "Expert"
   Description: "Methodes Agile et Waterfall"
   Status: "Active"

6. Title: "Communication"
   Categorie: "Soft Skills"
   Niveau: "Intermediaire"
   Description: "Communication orale et ecrite"
   Status: "Active"

7. Title: "Cybersecurite"
   Categorie: "Securite"
   Niveau: "Intermediaire"
   Description: "Principes et pratiques de cybersecurite"
   Status: "Active"

8. Title: "Azure Cloud"
   Categorie: "Cloud"
   Niveau: "Intermediaire"
   Description: "Infrastructure et services cloud Azure"
   Status: "Active"

9. Title: "SQL Server"
   Categorie: "Base de Donnees"
   Niveau: "Expert"
   Description: "Bases de donnees et requetes SQL"
   Status: "Active"

10. Title: "Negociation"
    Categorie: "Soft Skills"
    Niveau: "Intermediaire"
    Description: "Techniques de negociation commerciale"
    Status: "Active"

11. Title: "Creativite"
    Categorie: "Soft Skills"
    Niveau: "Intermediaire"
    Description: "Pensee creative et innovation"
    Status: "Active"

12. Title: "Travail en Equipe"
    Categorie: "Soft Skills"
    Niveau: "Intermediaire"
    Description: "Collaboration et esprit d'equipe"
    Status: "Active"
```

### Remplir Sessions (5 items)

```
1. Title: "Session Excel Avance"
   FormationTitre: "Excel Avance"
   PlacesMax: 20
   PlacesOccupees: 15
   Statut: "Confirmee"

2. Title: "Session Leadership"
   FormationTitre: "Leadership Management"
   PlacesMax: 15
   PlacesOccupees: 12
   Statut: "Confirmee"

3. Title: "Session PowerBI"
   FormationTitre: "Power BI Dashboard"
   PlacesMax: 10
   PlacesOccupees: 8
   Statut: "Programmee"

4. Title: "Session Python Debutant"
   FormationTitre: "Python pour les Debutants"
   PlacesMax: 12
   PlacesOccupees: 10
   Statut: "Confirmee"

5. Title: "Session Gestion de Projet"
   FormationTitre: "Gestion de Projet Agile"
   PlacesMax: 20
   PlacesOccupees: 18
   Statut: "Terminee"
```

### Remplir SessionParticipants (10+ items)

Voir le contenu de: `populate-formateur-data.ps1` pour les données

---

## ✅ CHECKLIST

- [ ] PowerShell 7 installé (ou REST API)
- [ ] PnP.PowerShell installé
- [ ] Scripts exécutés sans erreurs
- [ ] ✅ Competences: 12 items (confirmé dans SharePoint)
- [ ] ✅ Sessions: 5 items (confirmé dans SharePoint)
- [ ] ✅ SessionParticipants: 10+ items (confirmé dans SharePoint)

---

## 🆘 SI ÇA NE FONCTIONNE PAS

**Erreur: "Connect-PnPOnline: The term is not recognized"**
→ Installez PnP.PowerShell avec: `Install-Module -Name PnP.PowerShell -Force`

**Erreur: "Authentification échouée"**
→ Vérifiez que vous utilisez le bon email et password SharePoint

**Erreur: "Liste non trouvée"**
→ Vérifiez que les listes existent dans SharePoint (CatalogueFormations, Sessions, etc.)

**Erreur: "PowerShell 5.1 incompatible"**
→ Installez PowerShell 7 (gratuit, moderne)

---

## 🎯 RÉSUMÉ FINAL

**État Actuel**:
- ✅ Architecture: 100%
- ✅ Code: 100%
- ⏳ Data: 50% (il manque Competences, Sessions, SessionParticipants)

**Après ces scripts**:
- ✅ Architecture: 100%
- ✅ Code: 100%
- ✅ Data: 90% (pratiquement complet!)

**Vous serez prêt pour**: RELEASE 1 - Module 1 Testing! 🚀

---

Besoin d'aide? Voir: `VOTRE_DIAGNOSTIC_PERSONNEL.md`
