# 📚 Guide Complet - Ressources & Modèles LLM

## 🎯 Vue d'ensemble

Ce système automatise deux tâches essentielles :

1. **Génération d'une slide "Ressources"** dans votre présentation PPTX
   - Liste tous les modèles LLM disponibles
   - Affiche le type, la taille, et le nombre de fichiers
   - Formatage professionnel avec couleurs

2. **Enregistrement automatique dans SharePoint**
   - Crée la liste "Ressources" si elle n'existe pas
   - Ajoute chaque modèle comme item
   - Synchronisation intelligente (détecte les doublons)

---

## 📂 Structure des fichiers créés

```
04_SPFx/
├── generate_pptx_with_resources.py     ← Génération PPTX
├── sync_resources_to_sharepoint.ps1    ← Sync SharePoint
├── orchestrate_resources.py            ← Orchestrateur principal
├── resources_catalog.json              ← Catalogue généré
└── GUIDE_RESSOURCES.md                 ← Ce fichier
```

---

## 🚀 Utilisation - Options

### **Option 1: Pipeline Complet (RECOMMANDÉ)**

Génère le PPTX ET synchronise vers SharePoint en une commande :

```powershell
cd "C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx"
python orchestrate_resources.py
```

✅ Automatise tout le flux
✅ Logs complets
✅ Rapport final JSON

---

### **Option 2: Générer PPTX uniquement**

Si vous voulez juste la présentation :

```python
python generate_pptx_with_resources.py
```

📊 Produit: `presentation_with_resources.pptx`
📋 Produit: `resources_catalog.json`

---

### **Option 3: Synchroniser SharePoint uniquement**

Si vous avez déjà le catalogue JSON :

```powershell
.\sync_resources_to_sharepoint.ps1 -ConfigFile .\resources_catalog.json
```

💾 Crée/Met à jour la liste SharePoint
✅ Enregistre les modèles détectés

---

## 🔧 Configuration

### **Modifier le chemin des modèles**

Fichier: `generate_pptx_with_resources.py`

```python
MODELS_PATH = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models"
```

### **Modifier l'URL SharePoint**

Fichier: `sync_resources_to_sharepoint.ps1`

```powershell
[string]$SharePointSiteUrl = "https://[YOUR_TENANT].sharepoint.com/sites/SkillFlow"
```

### **Modifier les colonnes SharePoint**

Dans `sync_resources_to_sharepoint.ps1`, section `EnsureListExists()`:

```powershell
Add-PnPField -List $this.ListName -DisplayName "Ma Colonne" -Type Text
```

---

## 📊 Modèles Détectés Automatiquement

Basé sur votre structure `/02_MODELES/skillflow_clean_v3/models/`:

| Modèle | Type | Taille | Statut |
|--------|------|--------|--------|
| checkpoint-5 | PyTorch (Fine-tuned) | ~2.5 GB | ✅ Détecté |
| vosk-model-small-fr-0.22 | Vosk (Speech Recognition) | ~45 MB | ✅ Détecté |

---

## 🎨 Personnalisation du PPTX

### **Modifier les couleurs**

Fichier: `generate_pptx_with_resources.py`

```python
# Fond titre
fill.fore_color.rgb = RGBColor(25, 50, 100)  # Bleu

# Fond entête
RGBColor(25, 50, 100)  # Bleu marine

# Alternance lignes
RGBColor(240, 245, 250)  # Bleu clair
RGBColor(220, 235, 250)  # Bleu plus clair
```

### **Modifier les polices**

```python
title_frame.paragraphs[0].font.size = Pt(44)
title_frame.paragraphs[0].font.bold = True
```

### **Ajouter du contenu supplémentaire**

Modifiez la méthode `_add_models_section()` pour ajouter:
- Graphiques
- Descriptions détaillées
- Liens vers la documentation
- Diagrammes d'architecture

---

## 🔐 Configuration SharePoint

### **Prérequis**

1. **PnP PowerShell installé** (auto-installation au premier lancement)
   ```powershell
   Install-Module -Name "PnP.PowerShell" -AllowClobber -Force
   ```

2. **Accès administrateur** au site SharePoint
3. **Permissions sur la liste** "Ressources"

### **Première utilisation**

```powershell
# La liste "Ressources" est créée automatiquement avec:
# - Titre (clé primaire)
# - Nom Ressource
# - Type Modèle
# - Taille
# - Chemin
# - Date Création
# - Nombre Fichiers
```

---

## 📋 Flux Complet Expliqué

```
1️⃣ Orchestrateur démarre
   ↓
2️⃣ Détection des modèles dans /models/
   ↓
3️⃣ Génération PPTX avec slide Ressources
   ↓
4️⃣ Sauvegarde resources_catalog.json
   ↓
5️⃣ Connexion à SharePoint
   ↓
6️⃣ Création liste "Ressources" si besoin
   ↓
7️⃣ Synchronisation des modèles
   ↓
8️⃣ Génération rapports et logs
   ↓
9️⃣ Fin avec résumé
```

---

## 🐛 Dépannage

### **Problème: "Module PowerShell non trouvé"**
```powershell
Install-Module -Name "PnP.PowerShell" -AllowClobber -Force -Repository PSGallery
```

### **Problème: "SharePoint connection failed"**
- Vérifier l'URL du site
- Confirmer accès administrateur
- Essayer avec un compte différent

### **Problème: "Models not detected"**
```python
# Vérifier le chemin
print(Path(r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models").exists())
```

### **Problème: "PPTX vide ou sans données"**
```python
# Vérifier resources_catalog.json
cat resources_catalog.json
```

---

## 📈 Résultats Attendus

Après exécution:

```
✅ SUCCÈS - Résumé de la génération:
===========================================================
📊 Modèles détectés: 2
   • checkpoint-5 (PyTorch (Fine-tuned)) - 2.45 GB
   • vosk-model-small-fr-0.22 (Vosk (Speech Recognition)) - 45.23 MB

📄 Fichier généré: C:\...\presentation_with_resources.pptx
📋 Catalogue: C:\...\resources_catalog.json

✅ SYNCHRONISATION COMPLÉTÉE
   ✅ Ajoutés: 2
   ⏭️ Ignorés: 0

📄 Rapport: C:\...\sync_report_20260524_143022.txt
===========================================================
```

---

## 🔄 Utilisation Avancée

### **Intégration CI/CD**

```powershell
# Dans votre pipeline
- task: UsePythonVersion@0
  inputs:
    versionSpec: '3.11'
- script: python orchestrate_resources.py
  workingDirectory: '04_SPFx'
```

### **Automatisation quotidienne (Tâche programmée)**

```powershell
# Créer une tâche Windows
$trigger = New-ScheduledTaskTrigger -Daily -At 8:00am
$action = New-ScheduledTaskAction -Execute "python" -Argument "orchestrate_resources.py"
Register-ScheduledTask -TaskName "SkillFlow-Resources-Sync" -Trigger $trigger -Action $action
```

### **Monitorer les logs**

```powershell
# Voir les 100 dernières lignes
Get-Content .\resource_orchestration_*.log -Tail 100

# Filtrer les erreurs
Select-String "ERROR|FAIL" .\resource_orchestration_*.log
```

---

## 📞 Support & Documentation

- **PPTX** : Basé sur python-pptx
- **SharePoint** : PnP PowerShell
- **Catalogs** : JSON standard

Chaque exécution génère:
- `resource_orchestration_[timestamp].log` - Log détaillé
- `orchestration_report_[timestamp].json` - Rapport structuré
- `presentation_with_resources.pptx` - PPTX final

---

## ✅ Checklist Implémentation

- [ ] Vérifier chemins d'accès corrects
- [ ] Installer python-pptx: `pip install python-pptx`
- [ ] Installer PnP PowerShell (auto-install)
- [ ] Tester génération PPTX seule
- [ ] Tester sync SharePoint
- [ ] Vérifier résultats dans SharePoint
- [ ] Configurer les couleurs/polices selon vos préférences
- [ ] Mettre en place logs centralisés

---

**Créé**: 24 mai 2026  
**Version**: 1.0  
**Statut**: ✅ Production-ready
