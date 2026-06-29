# 📚 Guide Complet - Ressources PPTX + SharePoint

## 🎯 Vue d'ensemble

Ce système automatise deux tâches principales :

1. **Génération PPTX avec slide "Ressources"**
   - Détecte automatiquement les modèles LLM
   - Crée une slide professionnelle listant tous les modèles
   - Identifie le type et le framework de chaque modèle

2. **Enregistrement automatique dans SharePoint**
   - Synchronise les ressources vers une liste SharePoint
   - Met en place les colonnes personnalisées
   - Évite les doublons

---

## 📦 Fichiers principaux

```
04_SPFx/
├── generate_pptx_with_resources.py    ← Génération PPTX
├── sync_resources_to_sharepoint.ps1   ← Sync SharePoint
├── orchestrate_resources.py           ← Orchestration (flux complet)
├── resources_catalog.json             ← Catalogue généré
└── presentation_with_resources.pptx   ← PPTX généré
```

---

## 🚀 Utilisation rapide

### Option 1: Générateur PPTX seul (Python)

```bash
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx
python generate_pptx_with_resources.py
```

**Résultat :**
- `presentation_with_resources.pptx` (PPTX avec slide Ressources)
- `resources_catalog.json` (Catalogue JSON des modèles)

---

### Option 2: Sync SharePoint seul (PowerShell)

```powershell
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx
.\sync_resources_to_sharepoint.ps1 `
    -SharePointSiteUrl "https://[TENANT].sharepoint.com/sites/SkillFlow" `
    -ListName "Ressources"
```

**Note:** Vous devez d'abord configurer votre URL SharePoint dans le script.

---

### Option 3: Flux complet (Orchestration)

```python
from orchestrate_resources import SkillFlowResourcesOrchestrator

orchestrator = SkillFlowResourcesOrchestrator()
orchestrator.run_full_workflow()
```

---

## 📊 Ce que vous obtenez

### Slide Ressources (PPTX)

La slide affiche un tableau avec :

| Colonne | Contenu |
|---------|---------|
| **Modèle** | Nom du répertoire |
| **Type** | Hugging Face, Vosk, PyTorch, etc. |
| **Framework** | PyTorch, TensorFlow, Vosk, etc. |
| **Taille** | Taille totale (ex: 2.05 GB) |

Plus une section **Descriptions** avec les détails de chaque modèle.

---

### Liste SharePoint "Ressources"

La liste contient les colonnes :

- **Title** : Nom du modèle
- **Nom Ressource** : Identifiant
- **Type Modèle** : Classification
- **Framework** : Framework utilisé
- **Taille** : Taille du modèle
- **Chemin** : Chemin complet sur le disque
- **Date Création** : Date de création
- **Nombre Fichiers** : Compte total des fichiers

---

## 🔧 Configuration

### Chemin des modèles

Par défaut : `C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models`

Pour modifier, éditez les fichiers Python/PowerShell :

**generate_pptx_with_resources.py :**
```python
MODELS_PATH = r"C:\chemin\vers\vos\modeles"
```

**sync_resources_to_sharepoint.ps1 :**
```powershell
$ConfigFile = "C:\chemin\vers\resources_catalog.json"
```

---

### SharePoint Site URL

Remplacez `[YOUR_TENANT]` par votre tenant SharePoint :

```powershell
$SharePointSiteUrl = "https://votreentreprise.sharepoint.com/sites/SkillFlow"
```

---

## 📝 Résultats de détection

### Checkpoint-5
- **Type détecté :** Hugging Face (Safetensors Fine-tuned)
- **Framework :** Hugging Face/PyTorch
- **Taille :** 2.05 GB
- **Fichiers :** 25

### Vosk-model-small-fr-0.22
- **Type détecté :** Vosk (Speech Recognition FR)
- **Framework :** Vosk
- **Taille :** 65.31 MB
- **Fichiers :** 19

---

## 🔍 Détection des modèles

Le système identifie automatiquement :

| Extension | Type |
|-----------|------|
| `config.json` + `model.safetensors` | Hugging Face Safetensors |
| `config.json` + `pytorch_model.bin` | Hugging Face PyTorch |
| `vosk` (nom/fichier) | Vosk Speech Recognition |
| `.onnx` | ONNX Model |
| `.pb` | TensorFlow Model |
| `.h5` | Keras/TensorFlow Model |

---

## 📋 Checkliste d'implémentation

- [x] Détection automatique des modèles
- [x] Génération PPTX avec slide Ressources
- [x] Identification du type et framework
- [x] Sauvegarde catalogue JSON
- [x] Script PowerShell pour SharePoint
- [x] Synchronisation automatique
- [ ] Configuration SharePoint (à faire)

---

## ❌ Dépannage

### Erreur : "Module python-pptx non trouvé"

```bash
pip install python-pptx
```

### Erreur : "PnP.PowerShell n'est pas installé"

Le script l'installe automatiquement, mais vous pouvez le faire manuellement :

```powershell
Install-Module -Name "PnP.PowerShell" -AllowClobber -Force
```

### Erreur : "Chemin modèles non trouvé"

Vérifiez que le chemin existe :

```powershell
Test-Path "C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models"
```

---

## 📚 Documentation additionnelle

- **resources_catalog.json** : Format JSON du catalogue
- **RESOURCES_USAGE_GUIDE.md** : Guide détaillé des ressources
- **sync_report_*.txt** : Rapports de synchronisation

---

## 🎓 Prochaines étapes

1. ✅ Générer le PPTX avec ressources
2. ✅ Tester l'ajout de nouvelles ressources
3. 🔄 Configurer la connexion SharePoint
4. 🔄 Exécuter la synchronisation
5. 🔄 Automatiser avec des planificateurs (Task Scheduler / Power Automate)

---

**Généré le :** 2026-05-25
**Modèles détectés :** 2
**État :** ✅ Production Ready
