# ⚡ Synchroniser vos modèles vers SharePoint (5 minutes)

**Votre liste SharePoint :** https://yml6.sharepoint.com/sites/SkillFlow/Lists/Ressources

---

## 🎯 Objectif

Ajouter automatiquement vos **2 modèles LLM** à votre liste SharePoint existante :

| Modèle | Taille | Framework |
|--------|--------|-----------|
| checkpoint-5 | 2.05 GB | PyTorch |
| vosk-model-small-fr-0.22 | 65.31 MB | Vosk |

---

## 🚀 Option 1: Synchronisation simple (2 étapes)

### Étape 1: Générer le catalogue

```bash
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx
python quick_start.py --pptx
```

✅ Cela crée le fichier `resources_catalog.json` avec vos 2 modèles

---

### Étape 2: Synchroniser vers SharePoint

#### Option A: PowerShell (Recommandée)

```powershell
# Ouvrir PowerShell
# Puis exécuter:
.\SYNC_NOW.ps1
```

✅ Ouvre une fenêtre d'authentification  
✅ Synchronise les modèles  
✅ Ouvre la liste dans le navigateur

---

#### Option B: Python (Plus rapide)

```bash
python quick_start.py --sync
```

---

#### Option C: Menu interactif

```bash
python quick_start.py
# Choisir option 2 ou 3
```

---

## 🔐 Authentification

La première fois, vous devrez vous authentifier :

1. Un navigateur s'ouvre
2. Connectez-vous avec votre compte Microsoft
3. Autorisez l'accès à SharePoint
4. La synchronisation démarre automatiquement

---

## ✅ Ce qui se passe

### Avant synchronisation
```
Ressources (2 items)
├─ Guide React Expert PDF
└─ algo
```

### Après synchronisation
```
Ressources (4 items) ✨
├─ Guide React Expert PDF
├─ algo
├─ checkpoint-5                ✅ NOUVEAU
└─ vosk-model-small-fr-0.22    ✅ NOUVEAU
```

---

## 📊 Colonnes créées automatiquement

| Colonne | Contenu |
|---------|---------|
| **Title** | checkpoint-5 / vosk-model-small-fr-0.22 |
| **Type Modèle** | Hugging Face / Vosk |
| **Framework** | PyTorch / Vosk |
| **Taille** | 2.05 GB / 65.31 MB |
| **Chemin** | Chemin complet du modèle |
| **Date Création** | Date de création |
| **Nombre Fichiers** | 25 / 19 |

---

## 🎯 Résumé des étapes

```
1. Terminal:
   python quick_start.py --pptx
   ✅ Créé: resources_catalog.json

2. PowerShell:
   .\SYNC_NOW.ps1
   ✅ Authentification
   ✅ Synchronisation
   ✅ 2 items ajoutés

3. Vérifier:
   https://yml6.sharepoint.com/sites/SkillFlow/Lists/Ressources
   ✅ 4 items visibles
```

---

## 💡 Conseils

### Pour ajouter plus tard un nouveau modèle

```bash
# 1. Placer le modèle
cp -r C:\nouveau_modele C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models\

# 2. Régénérer et synchroniser
python quick_start.py --full
```

---

### Pour automatiser la synchronisation

Exécuter toutes les semaines :

```bash
# Dans Task Scheduler Windows:
python quick_start.py --sync
# Chaque lundi à 09:00
```

---

## 🆘 En cas d'erreur

### "Module PnP.PowerShell not found"

Exécutez PowerShell **EN TANT QU'ADMINISTRATEUR** :

```powershell
Install-Module -Name "PnP.PowerShell" -AllowClobber -Force
```

Puis réessayez : `.\SYNC_NOW.ps1`

---

### "Authentification échouée"

1. Vérifiez votre connexion internet
2. Vérifiez que vous avez accès au site SharePoint
3. Vérifiez l'URL : `https://yml6.sharepoint.com/sites/SkillFlow`

---

### "Catalogue non trouvé"

Générez d'abord le catalogue :

```bash
python quick_start.py --pptx
```

---

## 🎉 C'est tout!

Vos modèles LLM sont maintenant enregistrés automatiquement dans SharePoint! 

**Vérifiez :** https://yml6.sharepoint.com/sites/SkillFlow/Lists/Ressources

---

## 📋 Commandes rapides

```bash
# Vérifier le catalogue
python quick_start.py --catalog

# Synchroniser
python quick_start.py --sync

# Ou avec PowerShell
.\SYNC_NOW.ps1

# Menu complet
python quick_start.py
```

---

**Prêt ?** → `python quick_start.py --pptx && .\SYNC_NOW.ps1`

✨ Synchronisation automatique en cours...
