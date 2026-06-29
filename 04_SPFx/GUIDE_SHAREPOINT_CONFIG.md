# 🔄 Guide d'intégration - Liste SharePoint "Ressources"

**Date :** 2026-05-25  
**Liste SharePoint :** https://yml6.sharepoint.com/sites/SkillFlow/Lists/Ressources  
**État :** ✅ Prêt pour synchronisation

---

## 🎯 Votre configuration

### Site SharePoint
```
Tenant: yml6.sharepoint.com
Site: SkillFlow
Liste: Ressources
URL: https://yml6.sharepoint.com/sites/SkillFlow
```

### Modèles à synchroniser

| Modèle | Type | Framework | Taille |
|--------|------|-----------|--------|
| checkpoint-5 | Hugging Face (Safetensors) | PyTorch | 2.05 GB |
| vosk-model-small-fr-0.22 | Vosk (Speech Recognition FR) | Vosk | 65.31 MB |

---

## 📋 Items actuels dans SharePoint

La liste contient actuellement 2 items :
1. Guide React Expert PDF
2. algo

Nos **2 modèles LLM** seront **ajoutés** (pas de conflit) :
3. checkpoint-5 (nouveau)
4. vosk-model-small-fr-0.22 (nouveau)

---

## 🚀 Synchronisation en 2 étapes

### Étape 1: Préparer le catalogue

```bash
python quick_start.py --catalog
```

✅ Affiche les 2 modèles détectés

---

### Étape 2: Synchroniser vers SharePoint

#### Option A: Synchronisation simple (Recommandée)

```bash
python quick_start.py --sync
```

Le système utilisera automatiquement l'URL configurée : `https://yml6.sharepoint.com/sites/SkillFlow`

#### Option B: Avec URL explicite

```bash
python quick_start.py --sync --url "https://yml6.sharepoint.com/sites/SkillFlow"
```

#### Option C: Flux complet (PPTX + SharePoint)

```bash
python quick_start.py --full
```

---

## 🔧 Configuration des colonnes

Le script ajoute automatiquement ces colonnes à votre liste :

| Colonne | Type | Contenu |
|---------|------|---------|
| **Title** | Texte | Nom du modèle |
| **Nom Ressource** | Texte | checkpoint-5 / vosk-model-small-fr-0.22 |
| **Type Modèle** | Texte | Hugging Face / Vosk |
| **Framework** | Texte | PyTorch / Vosk |
| **Taille** | Texte | 2.05 GB / 65.31 MB |
| **Chemin** | Texte | Chemin complet |
| **Date Création** | DateTime | Date du modèle |
| **Nombre Fichiers** | Number | 25 / 19 |

---

## 📝 Items après synchronisation

### Item 3: checkpoint-5

```
Title: checkpoint-5
Nom Ressource: checkpoint-5
Type Modèle: Hugging Face (Safetensors Fine-tuned)
Framework: Hugging Face/PyTorch
Taille: 2.05 GB
Chemin: C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models\checkpoint-5
Date Création: 2026-04-30
Nombre Fichiers: 25
```

### Item 4: vosk-model-small-fr-0.22

```
Title: vosk-model-small-fr-0.22
Nom Ressource: vosk-model-small-fr-0.22
Type Modèle: Vosk (Speech Recognition FR)
Framework: Vosk
Taille: 65.31 MB
Chemin: C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models\vosk-model-small-fr-0.22
Date Création: 2026-04-30
Nombre Fichiers: 19
```

---

## ✅ Résultat attendu

Après synchronisation, votre liste SharePoint affichera :

```
📋 Ressources (4 items total)
├─ Guide React Expert PDF      (item existant)
├─ algo                         (item existant)
├─ checkpoint-5                 ✅ NOUVEAU
└─ vosk-model-small-fr-0.22     ✅ NOUVEAU
```

---

## 🔍 Vérifier la synchronisation

### Dans PowerShell

```powershell
Connect-PnPOnline -Url "https://yml6.sharepoint.com/sites/SkillFlow" -Interactive
Get-PnPListItem -List "Ressources" -PageSize 100
```

### Dans SharePoint

1. Ouvrir la liste : https://yml6.sharepoint.com/sites/SkillFlow/Lists/Ressources
2. Vérifier que les 2 nouveaux items sont présents
3. Vérifier que les colonnes sont remplies

---

## 🛡️ Sécurité

### Évite les doublons
- ✅ Vérifie si le modèle existe avant d'ajouter
- ✅ Ne crée qu'une seule fois
- ✅ Mises à jour ultérieures mettraient à jour l'item existant

### Permissions requises
- ✅ Accès lecteur/écriture à la liste
- ✅ Permissions d'administration pour créer des colonnes

---

## 📊 Commandes rapides

```bash
# Voir le catalogue
python quick_start.py --catalog

# Synchroniser
python quick_start.py --sync

# Menu interactif
python quick_start.py

# Ajouter automatiquement au PPTX + SharePoint
python quick_start.py --full
```

---

## 🎯 Automatisation future

### Tâche planifiée Windows (Optional)

```powershell
# Planifier la synchronisation hebdomadaire
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 09:00
$action = New-ScheduledTaskAction -Execute "python.exe" -Argument "quick_start.py --sync"
Register-ScheduledTask -TaskName "SkillFlow Resources Sync" -Trigger $trigger -Action $action
```

### Power Automate (Optional)

Créer un flux automatisé pour :
1. Exécuter le script Python
2. Envoyer une notification
3. Générer un rapport

---

## 📞 Support

### Question: Comment modifier un modèle après sync?

R: Modifier le fichier dans le dossier `models/`, puis re-exécuter la synchronisation.

### Question: Comment supprimer un modèle?

R: Supprimer manuellement dans SharePoint ou dans le dossier `models/`.

### Question: Comment ajouter un nouveau modèle?

R: 
1. Placer le modèle dans `C:\...\models\`
2. Exécuter : `python quick_start.py --full`

---

## ✅ Checklist

- [x] Catalogue généré et validé
- [x] URL SharePoint configurée
- [x] Liste "Ressources" existe
- [x] 2 modèles LLM prêts à syncer
- [ ] Synchronisation exécutée
- [ ] Items vérifiés dans SharePoint
- [ ] Colonnes remplies correctement

---

**Prêt à synchroniser ?**

```bash
python quick_start.py --sync
```

✨ Vos modèles LLM seront automatiquement enregistrés dans SharePoint!

---

**Configuration :** yml6.sharepoint.com/sites/SkillFlow  
**Liste :** Ressources  
**Modèles :** 2 (checkpoint-5 + vosk-model-small-fr-0.22)  
**État :** ✅ Prêt
