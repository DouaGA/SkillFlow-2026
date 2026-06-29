# 📖 Guide d'Utilisation - Ressources SkillFlow

## 🎯 Objectif

Ce système automatise :
1. **Génération PPTX** avec une slide dédiée aux ressources (modèles LLM, configurations)
2. **Synchronisation SharePoint** pour enregistrer les ressources dans la liste "Ressources"

---

## 📦 Ressources Incluses

Les ressources sont chargées automatiquement depuis :
```
02_MODELES/skillflow_clean_v3/skillflow_clean/models/
```

### Ressources par défaut:
- **checkpoint-5** : Modèle PyTorch fine-tuné
- **vosk-model-small-fr-0.22** : Reconnaissance vocale français
- Scripts de configuration (.py, .json, etc.)

---

## 🚀 Démarrage Rapide

### Option 1: Générer seulement le PPTX

```bash
python generate_with_resources.py
```

**Résultat** : `SkillFlow_IA_Resources.pptx`

### Option 2: Générer + Exporter les ressources en JSON

```bash
python generate_with_resources.py --export-json resources_list.json
```

**Résultats** : 
- `SkillFlow_IA_Resources.pptx`
- `resources_list.json`

### Option 3: Utilisation complète (PPTX + SharePoint)

```bash
python resources_integration.py
```

### Option 4: Mode test sans modifications réelles

```bash
python resources_integration.py --sync-sharepoint --dry-run
```

---

## 🔧 Utilisation Avancée

### Personnaliser le chemin des modèles

```bash
python generate_with_resources.py \
  --models-path "C:\Mes\Modeles\LLM" \
  --output "Mon_PPTX_Personnalise.pptx"
```

### Synchroniser avec SharePoint

#### Étape 1: Obtenir un token Azure AD

```powershell
# Option A: Avec Azure CLI
az login
az account get-access-token --resource https://graph.microsoft.com

# Option B: Définir la variable d'environnement
$env:AZURE_ACCESS_TOKEN = "votre-token-ici"
```

#### Étape 2: Exécuter la synchronisation

**Mode test (recommandé d'abord)**:
```bash
python resources_integration.py --sync-sharepoint --dry-run
```

**Mode réel**:
```bash
python resources_integration.py --sync-sharepoint
```

### Utiliser un fichier de configuration personnalisé

```bash
# Modifier skillflow_resources_config.json
python resources_integration.py --config skillflow_resources_config.json
```

---

## 🔒 SharePoint - Configuration

### Créer la liste "Ressources"

Si la liste n'existe pas, créez-la manuellement sur SharePoint :

1. **Accédez au site** : https://tenant.sharepoint.com/sites/SkillFlow
2. **Créez une nouvelle liste** nommée "Ressources"
3. **Ajoutez les colonnes suivantes** :
   - `Title` (texte) - Nom de la ressource
   - `ResourceType` (texte) - Type (LLM_Model, Configuration, Script)
   - `Description` (texte) - Description
   - `ResourcePath` (texte) - Chemin local/URL
   - `ResourceSize` (texte) - Taille
   - `CreatedDate` (date) - Date de création

### Autoriser l'accès par Token

```powershell
# Enregistrer une application Azure AD
# Accorder les permissions: Sites.ReadWrite.All

# Utiliser le token pour l'authentification
$env:AZURE_ACCESS_TOKEN = "votre-token"
python resources_integration.py --sync-sharepoint
```

---

## 📊 Fichiers Générés

### 1. PPTX (Présentation PowerPoint)

**Fichier** : `SkillFlow_IA_Resources.pptx`

**Contenu** :
- Slide titre : Introduction SkillFlow
- Slide ressources : Liste détaillée avec :
  - Nom du modèle
  - Type et description
  - Taille et date de création

### 2. JSON (Export des ressources)

**Fichier** : `resources_list.json`

**Format** :
```json
[
  {
    "name": "checkpoint-5",
    "type": "model",
    "path": "/path/to/model",
    "size": "2.45 GB",
    "created": "2026-05-24T10:30:00.000000",
    "description": "Modèle PyTorch fine-tuné..."
  }
]
```

### 3. Logs

**Fichier** : `resources_sync_YYYYMMDD_HHMMSS.log`

**Contenu** : Trace complète des opérations

---

## 🐛 Dépannage

### Problème: "Dossier modèles non trouvé"

**Solution** : Vérifiez le chemin
```bash
# Depuis 04_SPFx/
python generate_with_resources.py \
  --models-path "../02_MODELES/skillflow_clean_v3/skillflow_clean/models"
```

### Problème: SharePoint retourne 404

**Solution** : Vérifiez :
1. L'URL du site est correcte
2. La liste "Ressources" existe
3. Le token est valide (az account get-access-token)

### Problème: "python-pptx not found"

**Solution** : Installer les dépendances
```bash
pip install python-pptx requests
```

### Problème: Script PowerShell ne s'exécute pas

**Solution** : Changer la politique d'exécution
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## 📋 Workflows d'Utilisation

### Workflow 1: Déploiement Initial

```bash
# 1. Générer le PPTX avec ressources
python generate_with_resources.py

# 2. Tester la synchronisation (dry-run)
python resources_integration.py --sync-sharepoint --dry-run

# 3. Exécuter la synchronisation réelle
python resources_integration.py --sync-sharepoint
```

### Workflow 2: Mise à jour des Ressources

```bash
# 1. Ajouter/modifier les modèles dans :
# 02_MODELES/skillflow_clean_v3/skillflow_clean/models/

# 2. Régénérer le PPTX
python generate_with_resources.py

# 3. Mettre à jour SharePoint
python resources_integration.py --sync-sharepoint
```

### Workflow 3: Développement Continu

```bash
# En boucle dev:
python resources_integration.py --pptx-only  # Juste le PPTX
# ... modifiez les fichiers ...
python resources_integration.py --pptx-only  # Régénérez
```

---

## 🔐 Sécurité

### Token Azure AD

- ✅ Stockez dans la variable d'environnement : `AZURE_ACCESS_TOKEN`
- ✅ Ne commitez PAS le token en dur dans le code
- ❌ N'utilisez pas de tokens personnels - préférez les service accounts

### Accès SharePoint

- Les permissions minimales requises : `Sites.ReadWrite.All`
- Utilisez un compte service pour la production
- Limitez l'accès à la liste "Ressources"

---

## 📈 Cas d'Usage

### 1. Documenter les ressources du projet

```bash
# Générer un PPTX listant tous les modèles du projet
python generate_with_resources.py --output "Documentation_Ressources.pptx"
```

### 2. Inventaire des modèles LLM

```bash
# Créer un inventaire JSON des modèles
python generate_with_resources.py --export-json "inventory.json"
```

### 3. Partage centralisé sur SharePoint

```bash
# Synchroniser automatiquement toutes les ressources
python resources_integration.py --sync-sharepoint
```

### 4. Audit des versions

```bash
# Générer un rapport JSON datée
python generate_with_resources.py --export-json "resources_audit_$(date +%Y%m%d).json"
```

---

## 🎓 Architecture

```
04_SPFx/
├── generate_with_resources.py      # Génération PPTX + export JSON
├── resources_integration.py         # Orchestrateur complet
├── Sync-Resources.ps1              # Synchronisation PowerShell
├── skillflow_resources_config.json  # Configuration
├── RESOURCES_USAGE_GUIDE.md         # Ce fichier
│
├── [Output]
├── SkillFlow_IA_Resources.pptx      # PPTX généré
├── resources_list.json              # Ressources exportées
└── resources_sync_*.log             # Logs
```

---

## 📞 Support

Pour des questions ou des améliorations :
1. Consultez les logs : `resources_sync_*.log`
2. Utilisez `--dry-run` pour tester sans risque
3. Vérifiez les chemins d'accès

---

## 🔄 Mise à jour Automatique (Optionnel)

Pour mettre à jour automatiquement les ressources :

### Option 1: Planificateur Windows

```bash
# Créer une tâche planifiée
schtasks /create /tn "SkillFlow-Resources-Sync" ^
  /tr "python C:\path\to\resources_integration.py --sync-sharepoint" ^
  /sc WEEKLY /d MON /st 09:00
```

### Option 2: GitHub Actions

```yaml
name: Sync SkillFlow Resources
on:
  schedule:
    - cron: '0 9 * * 1'  # Chaque lundi à 9h

jobs:
  sync:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - name: Sync Resources
        run: python resources_integration.py --sync-sharepoint
        env:
          AZURE_ACCESS_TOKEN: ${{ secrets.AZURE_ACCESS_TOKEN }}
```

---

**Dernière mise à jour** : 24/05/2026
