# 🔗 Guide d'Intégration - SharePoint et Services Existants

## 📌 Vue d'ensemble

Ce guide montre comment intégrer le système de ressources avec :
- ✅ SharePoint Online (listes et bibliotèques)
- ✅ Power Automate (workflows)
- ✅ Power BI (reporting)
- ✅ SPFx WebParts (intégration dans SharePoint)

---

## 🔌 Architecture d'Intégration

```
┌─────────────────────────────────────────────────────────────┐
│                    Système de Ressources                     │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐        ┌──────────────┐                   │
│  │ Models Path  │        │ JSON Export  │                   │
│  │ (LLM)        │───────→│ resources.   │                   │
│  └──────────────┘        │ json         │                   │
│                          └──────────────┘                    │
│                                │                              │
│          ┌────────────────────┼────────────────────┐        │
│          ▼                    ▼                    ▼        │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │ PPTX Gen     │    │ SharePoint   │    │ Power        │  │
│  │ Slide        │    │ List Sync    │    │ Automate     │  │
│  │ Resources    │    │ (REST API)   │    │ Workflow     │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│                          │
└──────────────────────────┼──────────────────────────────────┘
                           │
                    SharePoint Online
                    (Ressources List)
```

---

## 🛠️ Intégration avec SharePoint Online

### 1️⃣ Configuration initiale

#### Créer la liste SharePoint

```powershell
# Script PowerShell pour créer la liste "Ressources"
Connect-PnPOnline -Url "https://tenant.sharepoint.com/sites/SkillFlow"

# Créer la liste
New-PnPList -Title "Ressources" -Template GenericList

# Ajouter les colonnes
Add-PnPField -List "Ressources" -DisplayName "ResourceType" -InternalName "ResourceType" -Type Text
Add-PnPField -List "Ressources" -DisplayName "Description" -InternalName "Description" -Type Text
Add-PnPField -List "Ressources" -DisplayName "ResourcePath" -InternalName "ResourcePath" -Type Text
Add-PnPField -List "Ressources" -DisplayName "ResourceSize" -InternalName "ResourceSize" -Type Text
Add-PnPField -List "Ressources" -DisplayName "CreatedDate" -InternalName "CreatedDate" -Type DateTime
```

#### Donner les permissions

```powershell
# Ajouter un utilisateur ou groupe
Add-PnPListItem -List "Ressources" -Values @{
    "Title" = "Test"
    "ResourceType" = "LLM_Model"
}

# Donner accès à un groupe
Set-PnPListItemPermission -List "Ressources" -Identity 1 -Group "SkillFlow_Contributors" -AddRole Editor
```

### 2️⃣ Synchronisation automatique

#### Via REST API

```python
# Exemple: Synchroniser via REST API
import requests
import json

site_url = "https://tenant.sharepoint.com/sites/SkillFlow"
list_endpoint = f"{site_url}/_api/web/lists/getbytitle('Ressources')/items"

headers = {
    'Authorization': f'Bearer {access_token}',
    'Accept': 'application/json'
}

# Lire la liste des ressources
response = requests.get(list_endpoint, headers=headers)
print(json.dumps(response.json(), indent=2))

# Ajouter une ressource
resource = {
    'Title': 'checkpoint-5',
    'ResourceType': 'LLM_Model',
    'Description': 'Modèle PyTorch fine-tuné'
}
requests.post(list_endpoint, json=resource, headers=headers)
```

#### Via PnP PowerShell

```powershell
# Approche alternative avec PnP
Connect-PnPOnline -Url "https://tenant.sharepoint.com/sites/SkillFlow" -Interactive

# Récupérer toutes les ressources
Get-PnPListItem -List "Ressources"

# Ajouter une ressource
Add-PnPListItem -List "Ressources" -Values @{
    "Title" = "vosk-model-small-fr-0.22"
    "ResourceType" = "Speech_Recognition"
    "Description" = "Reconnaissance vocale français"
    "ResourcePath" = "../02_MODELES/skillflow_clean_v3/skillflow_clean/models/vosk-model-small-fr-0.22"
    "ResourceSize" = "45 MB"
}
```

---

## ⚙️ Intégration avec Power Automate

### Workflow: Synchroniser les ressources

#### Créer le flux automatisé

1. **Déclencheur** : À la demande (manuel) ou Planifié (chaque jour)

2. **Actions** :

```json
{
  "actions": [
    {
      "name": "Initialize_array",
      "type": "InitializeVariable",
      "inputs": {
        "variables": [
          {
            "name": "ResourcesList",
            "type": "array"
          }
        ]
      }
    },
    {
      "name": "Read_resources_JSON",
      "type": "ReadJsonFile",
      "inputs": {
        "path": "/04_SPFx/resources_list.json"
      }
    },
    {
      "name": "For_each_resource",
      "type": "Foreach",
      "foreach": "@outputs('Read_resources_JSON')",
      "actions": [
        {
          "name": "Create_item_in_SharePoint",
          "type": "SharePoint_CreateItem",
          "inputs": {
            "host": {
              "connectionName": "shared_sharepointonline"
            },
            "method": "post",
            "path": "/sites/SkillFlow/_api/web/lists/getbytitle('Ressources')/items",
            "body": {
              "Title": "@items('For_each_resource').name",
              "ResourceType": "@items('For_each_resource').type",
              "Description": "@items('For_each_resource').description",
              "ResourceSize": "@items('For_each_resource').size"
            }
          }
        }
      ]
    }
  ]
}
```

#### Template Power Automate (Cloud Flow)

```yaml
name: Sync-SkillFlow-Resources
description: Synchronise les ressources LLM dans SharePoint
trigger:
  type: manual

steps:
  - name: Read Resource File
    action: python_execute
    script: |
      import json
      with open('resources_list.json') as f:
        return json.load(f)
  
  - name: Sync to SharePoint
    foreach: @steps.Read Resource File.output
    action: sharepoint_create_item
    params:
      site: "https://tenant.sharepoint.com/sites/SkillFlow"
      list: "Ressources"
      item:
        Title: @item.name
        ResourceType: @item.type
        Description: @item.description
        ResourceSize: @item.size
```

---

## 📊 Intégration avec Power BI

### Dataset: Ressources

#### Créer le rapport

1. **Source de données** : SharePoint - Liste "Ressources"

2. **Colonnes visibles** :
   - Title (Nom de la ressource)
   - ResourceType (Type)
   - ResourceSize (Taille)
   - CreatedDate (Date)

3. **Visualisations** :

```json
{
  "visualizations": [
    {
      "type": "table",
      "title": "Inventory des Ressources",
      "fields": ["Title", "ResourceType", "ResourceSize", "CreatedDate"]
    },
    {
      "type": "pie",
      "title": "Distribution par Type",
      "values": "ResourceType",
      "legend": true
    },
    {
      "type": "column",
      "title": "Ressources par Type",
      "axis_x": "ResourceType",
      "axis_y": "Count"
    },
    {
      "type": "card",
      "title": "Total Ressources",
      "value": "COUNT(Title)"
    }
  ]
}
```

#### DAX Measures

```dax
// Nombre total de ressources
Total Resources = COUNTROWS('Ressources')

// Taille moyenne
Average Size = AVERAGEVALUE('Ressources'[ResourceSize])

// Ressources par type
Resources by Type = 
    SUMMARIZE('Ressources', 'Ressources'[ResourceType], "Count", COUNTA('Ressources'[Title]))

// Ressources créées ce mois
Recent Resources = 
    CALCULATE(
        COUNTROWS('Ressources'),
        FILTER('Ressources', MONTH('Ressources'[CreatedDate]) = MONTH(TODAY()))
    )
```

---

## 🧩 Intégration avec SPFx WebParts

### WebPart: Ressources Viewer

#### Structure du composant

```typescript
// components/ResourcesViewer.tsx
import React from 'react';
import { DetailsList, IColumn } from '@fluentui/react';

interface IResourcesViewerProps {
  resourcesUrl: string;
}

export const ResourcesViewer: React.FC<IResourcesViewerProps> = ({ resourcesUrl }) => {
  const [resources, setResources] = React.useState([]);

  React.useEffect(() => {
    // Charger depuis SharePoint
    fetch(`${resourcesUrl}/_api/web/lists/getbytitle('Ressources')/items`)
      .then(r => r.json())
      .then(data => setResources(data.value));
  }, [resourcesUrl]);

  const columns: IColumn[] = [
    { key: 'Title', name: 'Nom', fieldName: 'Title', minWidth: 150 },
    { key: 'ResourceType', name: 'Type', fieldName: 'ResourceType', minWidth: 100 },
    { key: 'ResourceSize', name: 'Taille', fieldName: 'ResourceSize', minWidth: 100 },
    { key: 'CreatedDate', name: 'Créée', fieldName: 'CreatedDate', minWidth: 150 }
  ];

  return (
    <DetailsList
      items={resources}
      columns={columns}
      setKey="Title"
      layoutMode={DetailsListLayoutMode.fixedColumns}
    />
  );
};
```

#### Web Part Property Pane

```typescript
const groupFields: IPropertyPaneField<any>[] = [
  PropertyPaneTextField('resourcesUrl', {
    label: 'URL du site SharePoint',
    placeholder: 'https://tenant.sharepoint.com/sites/SkillFlow'
  }),
  PropertyPaneCheckbox('showChart', {
    text: 'Afficher les graphiques'
  })
];
```

---

## 🔄 Workflows d'Intégration Complets

### Workflow 1: Synchronisation Quotidienne

```mermaid
graph LR
    A["Python: Scan Modèles"] --> B["Générer PPTX"]
    B --> C["Exporter JSON"]
    C --> D["Power Automate:<br/>Lire JSON"]
    D --> E["SharePoint:<br/>Créer Items"]
    E --> F["Power BI:<br/>Rafraîchir Data"]
```

### Workflow 2: Audit et Reporting

```mermaid
graph LR
    A["SharePoint:<br/>Ressources List"] --> B["Power BI:<br/>Dataset"]
    B --> C["Tableaux de Bord"]
    C --> D["Rapports PDF"]
    D --> E["Distribution Email"]
```

### Workflow 3: Déploiement Continu

```mermaid
graph LR
    A["Git Commit:<br/>Modèles"] --> B["GitHub Actions"]
    B --> C["python<br/>resources_integration.py"]
    C --> D["SharePoint Sync"]
    D --> E["Slack Notification"]
```

---

## 🚀 Déploiement Complet

### Option 1: Manuel (Développement)

```bash
# 1. Générer PPTX et JSON
python generate_with_resources.py

# 2. Vérifier les fichiers
ls *.pptx *.json

# 3. Synchroniser avec SharePoint (mode test)
python resources_integration.py --sync-sharepoint --dry-run

# 4. Synchroniser réellement
python resources_integration.py --sync-sharepoint
```

### Option 2: Automatisé (Production)

#### GitHub Actions

```yaml
name: Sync Resources to SharePoint
on:
  push:
    paths:
      - '02_MODELES/**'
  schedule:
    - cron: '0 9 * * *'

jobs:
  sync:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - run: pip install -r requirements.txt
      - run: cd 04_SPFx && python resources_integration.py --sync-sharepoint
        env:
          AZURE_ACCESS_TOKEN: ${{ secrets.AZURE_TOKEN }}
      - uses: 8398a7/action-slack@v3
        if: always()
        with:
          webhook_url: ${{ secrets.SLACK_WEBHOOK }}
          text: '✅ Resources synchronized to SharePoint'
```

#### Azure DevOps Pipeline

```yaml
trigger:
  paths:
    include:
      - 02_MODELES/**

schedules:
  - cron: "0 9 * * *"
    displayName: Daily Sync
    branches:
      include:
        - main
    always: false

pool:
  vmImage: 'windows-latest'

steps:
  - task: UsePythonVersion@0
    inputs:
      versionSpec: '3.10'
  
  - script: |
      pip install python-pptx requests
      cd 04_SPFx
      python resources_integration.py --sync-sharepoint
    displayName: 'Sync Resources'
    env:
      AZURE_ACCESS_TOKEN: $(AzureAccessToken)
  
  - task: PublishBuildArtifacts@1
    inputs:
      PathtoPublish: '04_SPFx'
      ArtifactName: 'resources'
```

---

## 📋 Checklist d'Intégration

- [ ] Liste SharePoint "Ressources" créée
- [ ] Colonnes correctement configurées
- [ ] Permissions attribuées aux utilisateurs
- [ ] Token Azure AD généré
- [ ] Python script testé (--dry-run)
- [ ] PowerShell script testé
- [ ] Power Automate workflow créé
- [ ] Power BI dataset connecté
- [ ] SPFx WebPart déployé
- [ ] Tests en production validés
- [ ] Documentation mise à jour

---

## 🔐 Sécurité & Bonnes Pratiques

### ✅ À FAIRE

- Utiliser un service account pour les synchronisations automatiques
- Stocker les tokens dans Azure Key Vault (production)
- Audit les changements dans SharePoint
- Valider les données avant l'insertion
- Utiliser des permissions granulaires

### ❌ À NE PAS FAIRE

- Commiter les tokens en dur
- Utiliser un compte personnel
- Ignorer les erreurs de synchronisation
- Modifier directement la liste depuis PowerBI
- Donner des accès admin inutiles

---

## 🆘 Dépannage d'Intégration

### Problème: "List not found"

```powershell
# Vérifier que la liste existe
Get-PnPList | Where-Object { $_.Title -eq "Ressources" }

# Créer si elle n'existe pas
New-PnPList -Title "Ressources" -Template GenericList
```

### Problème: "401 Unauthorized"

```powershell
# Vérifier le token
$token = az account get-access-token --query accessToken -o tsv
$env:AZURE_ACCESS_TOKEN = $token

# Tester l'accès
python resources_integration.py --sync-sharepoint --dry-run
```

### Problème: "Power Automate timeout"

- Augmenter le timeout du flux
- Diviser les ressources en batches
- Utiliser des triggers planifiés au lieu de manuels

---

## 📞 Contacts & Support

- **SharePoint Admin** : admin@company.com
- **Power Automate** : pac-dev@company.com
- **Power BI** : pbi-team@company.com
- **Documentation** : wiki.company.com/skillflow

---

**Dernière mise à jour** : 24/05/2026
