# ⚡ Commencer maintenant (2 minutes)

**Vous avez 2 minutes ? Voici comment faire.**

---

## 🎯 Mission 1: Générer PPTX avec slide Ressources

### En 3 commandes

```bash
# 1. Ouvrir terminal
cd c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx

# 2. Générer
python quick_start.py --pptx

# 3. Ouvrir
start presentation_with_resources.pptx
```

### ✅ Résultat
- PPTX généré avec une slide "Ressources"
- Tableau affichant 2 modèles détectés
- Informations : Type, Framework, Taille

---

## 🎯 Mission 2: Synchroniser vers SharePoint

### Configuration (1 minute)

```bash
# 1. Configurez votre URL SharePoint
# Éditez quick_start.py et remplacez:
site_url = "https://votreentreprise.sharepoint.com/sites/SkillFlow"

# 2. Installez PnP PowerShell (première fois uniquement)
# Run as Admin:
Install-Module -Name "PnP.PowerShell" -AllowClobber -Force
```

### Synchronisation (1 commande)

```bash
python quick_start.py --full --url "https://votreentreprise.sharepoint.com/sites/SkillFlow"
```

### ✅ Résultat
- Liste SharePoint "Ressources" créée
- 2 modèles synchronisés
- Rapport généré

---

## 🚀 Allternative: Menu interactif (Plus facile)

```bash
python quick_start.py
# Ou double-cliquer: run_resources.bat

# Choisir une option:
1️⃣ Générer PPTX
2️⃣ Synchroniser SharePoint
3️⃣ Flux complet
4️⃣ Afficher catalogue
5️⃣ Voir rapport
```

---

## 📊 Modèles détectés

```
✅ checkpoint-5 (2.05 GB) - Hugging Face/PyTorch
✅ vosk-model-small-fr-0.22 (65.31 MB) - Vosk
```

---

## 🎉 C'est tout!

Vous avez maintenant :
- ✅ PPTX avec slide Ressources
- ✅ Synchronisation SharePoint automatique
- ✅ Catalogue JSON
- ✅ Rapports

---

## 📚 Pour en savoir plus

👉 [README_RESSOURCES.md](README_RESSOURCES.md) - 5 min  
👉 [RESSOURCES_GUIDE_COMPLET.md](RESSOURCES_GUIDE_COMPLET.md) - 15 min  
👉 [INDEX_RESSOURCES.md](INDEX_RESSOURCES.md) - Navigation
