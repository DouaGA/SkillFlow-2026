# 📋 Intégration Automatique - Ressources SharePoint

## 🎯 Objectif

Enregistrer automatiquement chaque ressource (modèle LLM) détectée dans une **liste SharePoint "Ressources"**.

---

## 🔄 Flux automatique

```
1. Détection des modèles
   ↓
2. Génération catalogue JSON
   ↓
3. Création PPTX avec slide Ressources
   ↓
4. Lecture du catalogue JSON
   ↓
5. Connexion SharePoint
   ↓
6. Création/Vérification de la liste
   ↓
7. Synchronisation des items
   ↓
8. Génération du rapport
```

---

## 🏗️ Architecture SharePoint

### Liste "Ressources"

**Colonnes créées automatiquement :**

| Colonne | Type | Description |
|---------|------|-------------|
| **Title** | Texte | Nom du modèle (clé primaire) |
| **Nom Ressource** | Texte | Identifiant unique |
| **Type Modèle** | Texte | Classification (Vosk, Hugging Face, etc.) |
| **Framework** | Texte | Framework utilisé (PyTorch, TensorFlow, etc.) |
| **Taille** | Texte | Taille totale du modèle |
| **Chemin** | Texte | Chemin d'accès complet |
| **Date Création** | DateTime | Date de création du modèle |
| **Nombre Fichiers** | Number | Nombre total de fichiers |

---

## 🔐 Configuration SharePoint

### Prérequis

1. **Accès au site SharePoint**
   ```
   https://[TENANT].sharepoint.com/sites/SkillFlow
   ```

2. **Module PowerShell PnP**
   ```powershell
   Install-Module -Name "PnP.PowerShell" -AllowClobber -Force
   ```

3. **Autorisations**
   - Accès lecteur/écriture à la liste SharePoint
   - Permissions d'administration sur le site (pour créer la liste)

---

## 🚀 Exécution - 3 Méthodes

### Méthode 1: Mode interactif (Recommandé)

```bash
# Double-cliquer sur run_resources.bat
# OU en terminal:
python quick_start.py
```

**Menu interactif :**
```
1️⃣ Générer PPTX avec slide Ressources
2️⃣ Synchroniser vers SharePoint
3️⃣ Flux complet (PPTX + SharePoint)
4️⃣ Afficher le catalogue JSON
5️⃣ Voir le dernier rapport
0️⃣ Quitter
```

---

### Méthode 2: Mode ligne de commande

```bash
# PPTX uniquement
python quick_start.py --pptx

# SharePoint uniquement
python quick_start.py --sync --url "https://[TENANT].sharepoint.com/sites/SkillFlow"

# Flux complet
python quick_start.py --full --url "https://[TENANT].sharepoint.com/sites/SkillFlow"

# Afficher le catalogue
python quick_start.py --catalog
```

---

### Méthode 3: Direct PowerShell

```powershell
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx

.\sync_resources_to_sharepoint.ps1 `
    -SharePointSiteUrl "https://[TENANT].sharepoint.com/sites/SkillFlow" `
    -ListName "Ressources" `
    -ConfigFile "resources_catalog.json"
```

---

## 📊 Exemple d'item SharePoint créé

```json
{
  "ID": 1,
  "Title": "checkpoint-5",
  "Nom Ressource": "checkpoint-5",
  "Type Modèle": "Hugging Face (Safetensors Fine-tuned)",
  "Framework": "Hugging Face/PyTorch",
  "Taille": "2.05 GB",
  "Chemin": "C:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\02_MODELES\\skillflow_clean_v3\\skillflow_clean\\models\\checkpoint-5",
  "Date Création": "2026-04-30T03:18:29",
  "Nombre Fichiers": 25
}
```

---

## 🔄 Automatisation avec Power Automate

### Créer un flux automatisé

1. **Accéder à Power Automate** → https://flow.microsoft.com

2. **Créer un flux planifié** 

3. **Ajouter l'action "Exécuter un script"** (Python/PowerShell)

4. **Configuration :**

```yaml
Déclencheur: Hebdomadaire (lundi 09:00)
Action 1: Exécuter generate_pptx_with_resources.py
Action 2: Exécuter sync_resources_to_sharepoint.ps1
Action 3: Envoyer notification par email
```

---

## 📋 Rapport de synchronisation

Chaque synchronisation génère un rapport : `sync_report_YYYYMMDD_HHMMSS.txt`

**Exemple de rapport :**

```
=============================================================
 RAPPORT DE SYNCHRONISATION - RESSOURCES SHAREPOINT
=============================================================
Date: 2026-05-25 03:00:53
Site: https://votreentreprise.sharepoint.com/sites/SkillFlow
Liste: Ressources
Catalogue: 2026-05-25T03:00:53.445666

MODÈLES SYNCHRONISÉS (2):
  • checkpoint-5 (Hugging Face (Safetensors Fine-tuned))
    Taille: 2.05 GB | Fichiers: 25
    
  • vosk-model-small-fr-0.22 (Vosk (Speech Recognition FR))
    Taille: 65.31 MB | Fichiers: 19

=============================================================
```

---

## 🛡️ Dépannage

### Erreur: "Pas de connexion à SharePoint"

```powershell
# Vérifier la connexion interactif
Connect-PnPOnline -Url "https://[TENANT].sharepoint.com/sites/SkillFlow" -Interactive

# Vérifier les permissions
Get-PnPListItem -List "Ressources" -Connection $connection
```

---

### Erreur: "La liste n'existe pas"

Le script crée la liste automatiquement, mais sinon :

```powershell
# Créer manuellement
New-PnPList -Title "Ressources" -Template GenericList
```

---

### Erreur: "Modèle déjà existant"

Le script ignore les modèles existants pour éviter les doublons. Pour mettre à jour :

```powershell
# Supprimer l'item
Remove-PnPListItem -List "Ressources" -Identity 1

# Re-exécuter la synchronisation
.\sync_resources_to_sharepoint.ps1
```

---

## 📈 Suivi des modèles

### Vue SharePoint suggérée

**Colonnes affichées :**
- Title
- Type Modèle
- Framework
- Taille
- Date Création

**Filtres suggérés :**
- Par Type Modèle (Vosk, Hugging Face, PyTorch)
- Par Framework
- Modèles créés cette semaine

**Tri :** Date Création (décroissant)

---

## 🔍 Validation

### Avant synchronisation

```bash
# Vérifier le catalogue
python quick_start.py --catalog
```

### Après synchronisation

```powershell
# Vérifier les items dans SharePoint
Get-PnPListItem -List "Ressources" -PageSize 100
```

---

## 📊 Statistiques

**État actuel :**

| Métrique | Valeur |
|----------|--------|
| Modèles détectés | 2 |
| Modèles Vosk | 1 |
| Modèles Hugging Face | 1 |
| Taille totale | 2.12 GB |
| Dernière synchronisation | 2026-05-25 |
| Prochaine (planifiée) | À configurer |

---

## 📚 Fichiers de support

```
04_SPFx/
├── generate_pptx_with_resources.py     ← Générateur PPTX
├── sync_resources_to_sharepoint.ps1    ← Sync SharePoint
├── quick_start.py                      ← Interface rapide
├── run_resources.bat                   ← Lanceur Windows
├── resources_catalog.json              ← Catalogue courant
├── presentation_with_resources.pptx    ← Dernière présentation
├── sync_report_*.txt                   ← Rapports
└── RESSOURCES_INTEGRATION_AUTO.md      ← Ce fichier
```

---

## ✅ Checklist de configuration

- [ ] URL SharePoint configurée
- [ ] Module PnP.PowerShell installé
- [ ] Liste "Ressources" créée (automatique)
- [ ] Première synchronisation réussie
- [ ] Rapport généré
- [ ] Power Automate configuré (optionnel)
- [ ] Tests avec nouveaux modèles

---

## 🎓 Cas d'usage avancés

### Ajouter un nouveau modèle

```bash
# 1. Placer le modèle dans le répertoire
cp -r C:\mon_modele C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models\

# 2. Régénérer et synchroniser
python quick_start.py --full --url "https://..."
```

### Archiver un modèle

```powershell
# Marquer comme archivé dans SharePoint
# Créer une colonne "Statut" avec valeurs: Actif, Archivé
```

---

**Généré le :** 2026-05-25
**Version :** 1.0
**État :** Production Ready
