# 🚀 Générateur de Ressources - Guide Complet

## 📋 Vue d'ensemble

Le **Générateur de Ressources** automatise la création et l'upload des supports de formation (PPTX + PDF) depuis le modèle SkillFlow vers la liste SharePoint **Ressources**.

### Flux automatisé :
```
Modèle SkillFlow → Génération PPTX → Conversion PDF → Upload SharePoint
     ✓                   ✓                ✓                  ✓
```

---

## ⚙️ Architecture Technique

### Composants

1. **Script Python** : `generate_and_upload_model_resources.py`
   - Analyse le modèle SkillFlow
   - Génère PPTX avec slides réutilisables
   - Convertit en PDF via LibreOffice
   - Prépare les métadonnées SharePoint

2. **Service TypeScript** : `src/shared/services/ModelResourcesService.ts`
   - Interface API pour SPFx
   - Orchestration génération + upload
   - Intégration avec PnPService
   - Gestion de l'historique

3. **Composant UI React** : `ModelResourcesGenerator.tsx`
   - Bouton de déclenchement dans le portail
   - Mode compact (Settings) et mode complet (page dédiée)
   - Affichage du progès en temps réel
   - Résumé des uploads réussis

4. **Script PowerShell** : `Generate-ModelResources.ps1`
   - Orchestration locale
   - Vérification des dépendances
   - Logging complet
   - Exécution programmée possible

---

## 🎯 Utilisation

### Option 1 : Via l'Interface Web (Recommandé)

#### Dans les Settings Admin

```
AdminPortal → Settings → "Générer Ressources du Modèle"
                           ↓
                    [Générer maintenant]
                           ↓
                    Fichiers en upload...
                           ↓
                    ✓ Ressources générées
```

**Avantages** :
- ✓ Accessible aux administrateurs
- ✓ Suivi en temps réel
- ✓ Historique des uploads

### Option 2 : Via PowerShell (Développeur)

```powershell
# Génération + Upload complet
.\Generate-ModelResources.ps1 -Action both

# Génération uniquement
.\Generate-ModelResources.ps1 -Action generate

# Upload uniquement
.\Generate-ModelResources.ps1 -Action upload

# Nettoyage des fichiers temporaires
.\Generate-ModelResources.ps1 -Action clean

# Mode silencieux
.\Generate-ModelResources.ps1 -Silent
```

### Option 3 : Via Code TypeScript

```typescript
import ModelResourcesService from '@/shared/services/ModelResourcesService';

// Génération + Upload automatique
const result = await ModelResourcesService.generateAndUploadResources();

if (result.success) {
    console.log('✓ Ressources uploadées');
    console.log('PPTX:', result.pptx_url);
    console.log('PDF:', result.pdf_url);
} else {
    console.error('✗ Erreur:', result.error);
}

// Ou étapes individuelles
const manifest = await ModelResourcesService.generateModelResources();
const uploadResult = await ModelResourcesService.uploadGeneratedResources(manifest);
```

---

## 📁 Structure des Fichiers

```
04_SPFx/
├── generate_and_upload_model_resources.py      # Script principal
├── Generate-ModelResources.ps1                 # Orchestration PowerShell
├── src/
│   ├── shared/
│   │   └── services/
│   │       └── ModelResourcesService.ts         # Service TypeScript
│   └── webparts/
│       └── adminFormationPortal/
│           └── components/
│               └── ModelResourcesGenerator/
│                   ├── ModelResourcesGenerator.tsx
│                   └── ModelResourcesGenerator.module.scss
└── temp_resources/                             # Fichiers générés
    ├── manifest.json                           # Métadonnées
    ├── SkillFlow_Model_*.pptx                  # Présentations
    └── SkillFlow_Model_*.pdf                   # PDFs
```

---

## 🔧 Configuration

### Variables d'environnement requises

```python
# generate_and_upload_model_resources.py

MODELS_PATH = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models"
OUTPUT_PATH = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx"
SHAREPOINT_SITE = "https://YOUR_SHAREPOINT_URL/sites/skillflowhub"
RESSOURCES_LIST = "Ressources"
```

### Configuration SharePoint

La liste **Ressources** doit avoir les champs suivants :

| Champ | Type | Obligatoire | Notes |
|-------|------|-------------|-------|
| Title | Text | ✓ | Nom du document |
| Category | Choice | | PDF, Video, Link, Document |
| FileUrl | Text | | URL SharePoint |
| ResourceType | Text | | "Ressource Modèle" |
| Description | Text | | Métadescription |
| ResourcePath | Text | | Chemin stockage |
| ResourceSize | Text | | Taille fichier |
| CreatedDate | DateTime | | Auto-rempli |

---

## 📊 Flux de Données

### 1. Génération

```
Modèle directory
  ├── models/
  │   ├── checkpoint_1/
  │   ├── checkpoint_2/
  │   └── vosk_fr/
  └── data/
       └── formations/
            └── [ ~20 modèles détectés ]
                    ↓
           Extraction métadonnées
                    ↓
           Slides PPTX créées
                    ↓
           temp_resources/
           ├── SkillFlow_Model_20260601_120530.pptx
           └── manifest.json
```

### 2. Conversion PDF

```
PPTX généré
    ↓
LibreOffice command-line
    ↓
PDF généré
    ↓
temp_resources/
├── SkillFlow_Model_20260601_120530.pptx
└── SkillFlow_Model_20260601_120530.pdf
```

### 3. Upload SharePoint

```
Manifest chargé
    ↓
Fichiers lus en mémoire
    ↓
Métadonnées préparées
    ↓
PnPService.createListItem()
    ↓
Item SharePoint créé
    ├── Title: "SkillFlow - Modèles & Architecture (PPTX)"
    ├── FileUrl: "/Ressources/SkillFlow_Model_*.pptx"
    ├── Category: "Document"
    └── ResourceType: "Ressource Modèle"
```

---

## ⚡ Dépendances Requises

### Python Packages
```bash
pip install python-pptx requests pathlib
```

### Système
- **Python** 3.8+
- **LibreOffice** (pour conversion PDF)
- **PowerShell** 5.1+ (pour script orchestration)
- **PnP.JS** (côté SPFx, déjà configuré)

### Installation sur Windows

```powershell
# 1. Python-pptx
pip install python-pptx

# 2. LibreOffice Portable (si non installé)
choco install libreoffice -y

# 3. Vérification
python -c "import pptx; print('OK')"
soffice --version
```

---

## 🎨 Personnalisation des Slides

Modifiez les slide templates dans `ModelResourcesGenerator.py` :

```python
class ModelPPTXGenerator:
    def add_title_slide(self, metadata: dict):
        """Personnalisez les couleurs, polices, etc."""
        # Modifiez fill.fore_color.rgb = RGBColor(25, 50, 100)
        # Modifiez font.size = Pt(60)

    def add_models_slide(self, metadata: dict):
        """Slide avec liste des modèles détectés"""

    def add_summary_slide(self, metadata: dict):
        """Slide résumé avec statistiques"""
```

Couleurs disponibles :
- Bleu principal : `RGBColor(25, 50, 100)` (#193264)
- Bleu clair : `RGBColor(240, 245, 250)` (#f0f5fa)
- Vert succès : `RGBColor(16, 124, 16)` (#107c10)
- Rouge erreur : `RGBColor(197, 15, 31)` (#c50f1f)

---

## 🧪 Tests

### Test 1 : Génération PPTX

```powershell
.\Generate-ModelResources.ps1 -Action generate

# Vérifier temp_resources/SkillFlow_Model_*.pptx existe
```

### Test 2 : Conversion PDF

```powershell
# Vérifier LibreOffice
soffice --version

# Puis lancer
.\Generate-ModelResources.ps1 -Action both
```

### Test 3 : Upload SharePoint

```powershell
# Manuellement ajouter le fichier via l'UI
# Ou via TypeScript:

const result = await ModelResourcesService.generateAndUploadResources();
console.log(result);
```

### Test 4 : Intégration SPFx

```bash
# Dans la racine 04_SPFx
npm run build

# Puis en local
npm run dev

# Naviguer vers le Settings Admin
# Cliquer sur "Générer maintenant"
```

---

## 🐛 Dépannage

### ❌ "Python non trouvé"

```powershell
# Vérifier installation
python --version

# Sinon, installer via Windows Store
winget install Python.Python.3.11
```

### ❌ "LibreOffice non trouvé"

```powershell
# Installer via Chocolatey
choco install libreoffice -y

# Ou via Windows Package Manager
winget install TheDocumentFoundation.LibreOffice
```

### ❌ "Package python-pptx manquant"

```powershell
pip install python-pptx --upgrade
```

### ❌ "Erreur SharePoint 400 Bad Request"

→ Vérifier que la liste Ressources a tous les champs requis
→ Vérifier l'authentification Azure AD
→ Vérifier les permissions

### ❌ "Timeout: Génération non complétée"

→ Vérifier les logs dans `logs/generation_*.log`
→ Augmenter le timeout dans `ModelResourcesService.ts` (ligne 79)
→ Vérifier l'espace disque disponible

---

## 📈 Programmation Automatique

### Via Windows Task Scheduler

```powershell
# Créer une tâche planifiée
$action = New-ScheduledTaskAction -Execute "powershell.exe" `
    -Argument "-File 'C:\path\to\Generate-ModelResources.ps1' -Action both -Silent"

$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 02:00

Register-ScheduledTask -TaskName "SkillFlow-GenerateResources" `
    -Action $action -Trigger $trigger -RunLevel Highest
```

### Via Azure Function

```csharp
// Timer trigger - chaque lundi 2:00 AM
[FunctionName("GenerateSkillFlowResources")]
public static void Run(
    [TimerTrigger("0 0 2 ? * MON *")] TimerInfo myTimer,
    ILogger log)
{
    // Appeler le script Python via ProcessStart
    // Ou appeler directement ModelResourcesService
}
```

---

## 📊 Historique et Suivi

### Récupérer l'historique

```typescript
const history = await ModelResourcesService.getGenerationHistory();

history.forEach(item => {
    console.log(`${item.timestamp} - Item #${item.sharepoint_item_id}`);
    console.log(`   → ${item.pptx_path}`);
});
```

### Supprimer une ressource

```typescript
const success = await ModelResourcesService.deleteGeneratedResource(itemId);
```

---

## 📝 Logging et Débogage

### Fichiers de log

```
04_SPFx/
└── logs/
    ├── generation_20260601_120530.log
    ├── generation_20260601_140000.log
    └── ...
```

### Activer le logging détaillé

```powershell
# Dans le terminal PowerShell
$DebugPreference = "Continue"
.\Generate-ModelResources.ps1 -Action both
```

### Logs TypeScript

```typescript
// Console du navigateur (F12)
[ModelResourcesService] Démarrage de la génération...
[ModelResourcesService] Génération complétée...
[ModelResourcesService] Upload SharePoint...
```

---

## 🎯 Cas d'Usage

### 1️⃣ Upload Initial

L'admin décide de générer les ressources du modèle pour la première fois.

```
Admin → Settings → "Générer maintenant" → ✓ 2 fichiers uploadés
```

### 2️⃣ Mise à Jour Modèle

Le modèle SkillFlow a été amélioré. Regénérer automatiquement.

```
Chaque semaine (lundi 2:00 AM) → Génération automatique → Upload
```

### 3️⃣ Distribution aux Formateurs

Les formateurs accèdent directement aux ressources via la liste.

```
Formateur → RessourcesTab → [Liste PDF/PPTX du modèle]
```

---

## 🔐 Sécurité

### Permissions

- **Génération** : Niveau Admin uniquement
- **Upload** : Authentification Azure AD requise
- **Téléchargement** : Selon permissions liste SharePoint

### Authentification

```typescript
// Automatiquement gérée par SPFx context
const pageContext = this.context.pageContext;
const webAbsoluteUrl = pageContext.web.absoluteUrl;
```

---

## 📞 Support

### Issues Communes

1. **Impossible de trouver le modèle**
   - Vérifier `MODELS_PATH` dans le script

2. **PDF non généré**
   - LibreOffice doit être en PATH
   - `soffice --headless` doit fonctionner

3. **Upload échoue**
   - Vérifier les permissions SharePoint
   - Vérifier l'authentification Azure AD

### Contacts

- **Technique** : Tech Lead / DevOps
- **SharePoint** : Admin SharePoint
- **Modèle** : Data Science Team

---

## 📚 Ressources Additionnelles

- [python-pptx Documentation](https://python-pptx.readthedocs.io/)
- [SPFx PnP.JS](https://pnp.github.io/pnpjs/)
- [Microsoft 365 REST API](https://learn.microsoft.com/en-us/graph/overview)

---

**Dernière mise à jour** : 1er juin 2026
**Version** : 1.0
**Statut** : ✅ Production Ready
