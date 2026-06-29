# 📖 Guide d'Installation - API OCR + Power Automate

## 🎯 Objectif

Créer un workflow automatisé qui :
1. Détecte un fichier uploadé dans SharePoint (bibliothèque ou pièce jointe)
2. Envoie le fichier à l'API OCR locale via ngrok
3. Analyse le document avec Tesseract
4. Retourne les informations extraites dans SharePoint

---

## 📋 Prérequis

### 1. Python et dépendances
```bash
# Vérifier que Python est installé
python --version

# Installer les dépendances
cd C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\M3_ANALYSE
pip install -r requirements.txt

# Si Flask et Flask-CORS ne sont pas dans requirements.txt, les ajouter :
pip install flask flask-cors
```

### 2. Tesseract OCR
- Télécharger depuis : https://github.com/UB-Mannheim/tesseract/wiki
- Installer dans `C:\Program Files\Tesseract-OCR`
- Vérifier : `tesseract --version`

### 3. Poppler (pour PDF)
- Télécharger : https://github.com/oschwartz10612/poppler-windows/releases
- Extraire dans : `C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\poppler-25.12.0`
- Ajouter au PATH ou configurer dans `analyseur_intelligent.py`

### 4. ngrok
```bash
# Option 1: Télécharger manuellement
# Aller sur https://ngrok.com/download
# Télécharger et extraire ngrok.exe

# Option 2: Avec Chocolatey
choco install ngrok

# Vérifier l'installation
ngrok --version
```

---

## 🚀 Étape 1 : Démarrer l'API OCR

```bash
# Terminal 1
cd C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\M3_ANALYSE
python api_ocr.py
```

**Sortie attendue :**
```
================================================================================
🚀 DÉMARRAGE DE L'API OCR FLASK
================================================================================
📍 URL de base: http://localhost:5000
📍 Route principale: POST /api/analyser
📍 Test de connexion: GET /api/ping
📍 Health check: GET /api/health
================================================================================
✅ Analyseur OCR initialisé avec succès
 * Serving Flask app "api_ocr"
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://<ton-ip>:5000
```

**Tester l'API :**
Ouvre ton navigateur et va sur : http://localhost:5000/api/ping

**Réponse attendue :**
```json
{
  "status": "ok",
  "timestamp": "2026-04-17T07:00:00.000000",
  "message": "API OCR prête à analyser les documents"
}
```

---

## 🌐 Étape 2 : Exposer avec ngrok

```bash
# Terminal 2 (laisser le Terminal 1 ouvert)
ngrok http 5000
```

**Sortie attendue :**
```
Session Status                online
Account                       (plan: Free)
Version                       2.x.x
Region                        Europe (de)
List                          1/1
Forwarding                    https://abc123.ngrok.io -> http://localhost:5000
Forwarding                    http://abc123.ngrok.io -> http://localhost:5000
```

**📋 Copie l'URL HTTPS** (exemple : `https://abc123.ngrok.io`)

**Tester l'URL ngrok :**
Ouvre ton navigateur et va sur : `https://abc123.ngrok.io/api/ping`

---

## ⚡ Étape 3 : Créer le Workflow Power Automate

### 3.1 Accéder à Power Automate
1. Va sur https://make.powerautomate.com
2. Connecte-toi avec ton compte Microsoft 365 (yml6b.sharepoint.com)

### 3.2 Créer un flux automatisé
1. Clique sur **"Créer"** → **"Flux cloud automatisé"**
2. Nomme-le : `OCR - Analyse Certificats`
3. Choisis le déclencheur : **"Lorsqu'un fichier est créé (propriétés uniquement)"** (SharePoint)
4. Configure :
   - **Adresse du site** : `https://yml6b.sharepoint.com/sites/SkillFlow`
   - **Nom de la bibliothèque** : `Documents` (ou ta bibliothèque)
   - **Dossier** : `/` (racine) ou un dossier spécifique

### 3.3 Ajouter l'action HTTP vers ngrok
1. Clique sur **"+ Nouvelle étape"**
2. Recherche **"HTTP"** et sélectionne **"HTTP"** (HTTP with Azure)
3. Configure :
   - **Méthode** : `POST`
   - **URI** : `https://abc123.ngrok.io/api/analyser` (remplace par ton URL ngrok)
   - **En-têtes** :
     ```
     Content-Type: multipart/form-data
     ```
   - **Corps** : 
     - Clique sur **"Ajouter un fichier"**
     - Sélectionne **"Fichier"** (contenu du fichier) depuis le déclencheur
     - **Nom du fichier** : `fichier` (important pour l'API)

### 3.4 Analyser la réponse JSON
1. Ajoute une action **"Composer"** (Data Operation)
2. Dans **"Entrées"**, utilise cette expression pour extraire les données :
   ```
   body('HTTP')
   ```

### 3.5 Mettre à jour SharePoint
1. Ajoute une action **"Créer un élément"** (SharePoint)
2. Configure :
   - **Adresse du site** : `https://yml6b.sharepoint.com/sites/SkillFlow`
   - **Nom de la liste** : `Certifications` (ou ta liste)
   - **Title** : `outputs('Composer')?['informations']?['titre']` (ou un champ extrait)
   - **Organisme** : `outputs('Composer')?['informations']?['organisme']`
   - **DateObtention** : `outputs('Composer')?['informations']?['date_obtention']`
   - **ConfianceIA** : `mul(float(outputs('Composer')?['confiance']), 100)`
   - **Statut** : `En_Attente_Validation`

### 3.6 Enregistrer et tester
1. Clique sur **"Enregistrer"**
2. Upload un fichier PDF dans la bibliothèque SharePoint
3. Vérifie que l'élément est créé dans la liste Certifications

---

## 🧪 Étape 4 : Tester l'intégration complète

### Test 1 : API locale
```bash
# Avec curl
curl -X POST http://localhost:5000/api/analyser \
  -F "fichier=@certificats_test/test1.jpg"
```

### Test 2 : Via ngrok
```bash
# Remplace par ton URL ngrok
curl -X POST https://abc123.ngrok.io/api/analyser \
  -F "fichier=@certificats_test/test1.jpg"
```

### Test 3 : Power Automate
1. Upload un fichier dans SharePoint
2. Attends 30 secondes
3. Vérifie la liste "Certifications" dans SharePoint

---

## 🛠️ Dépannage

### Problème : ngrok se déconnecte
**Solution** : ngrok gratuit change d'URL à chaque redémarrage. Pour une URL fixe :
- Crée un compte ngrok (gratuit)
- Configure ton token : `ngrok config add-authtoken <ton_token>`
- Utilise un domaine réservé (payant) ou accepte de mettre à jour Power Automate

### Problème : API ne répond pas
**Vérifications** :
```bash
# Vérifier que le port 5000 est ouvert
netstat -an | findstr :5000

# Tester localement
curl http://localhost:5000/api/ping

# Vérifier les logs dans le Terminal 1
```

### Problème : Power Automate échoue
**Vérifications** :
1. L'URL ngrok est correcte dans l'action HTTP
2. Le fichier est bien uploadé dans la bonne bibliothèque
3. La liste "Certifications" existe dans SharePoint
4. Les noms de colonnes correspondent (Title, Organisme, DateObtention, etc.)

### Problème : OCR ne détecte rien
**Solutions** :
1. Vérifie que Tesseract est bien installé
2. Teste en ligne de commande :
   ```bash
   tesseract certificats_test/test1.jpg stdout
   ```
3. Vérifie les logs de l'API dans le Terminal 1

---

## 📊 Structure de réponse de l'API

```json
{
  "success": true,
  "fichier": "test1.jpg",
  "type_document": "certificat",
  "date_analyse": "2026-04-17T07:00:00.000000",
  "confiance": 0.85,
  "statut": "automatique",
  "informations": {
    "type_document": "certificat",
    "nom": "Dupont",
    "prenom": "Jean",
    "formation": "Python Developer",
    "organisme": "DataCamp",
    "date_obtention": "2024-03-15",
    "note": "95%",
    "certificat_id": "123456",
    "duree": "40 HRS"
  }
}
```

---

## 🔄 Workflow complet

```
SharePoint (fichier uploadé)
    ↓
Power Automate (déclencheur)
    ↓
HTTP POST → ngrok → localhost:5000/api/analyser
    ↓
Flask API (api_ocr.py)
    ↓
Analyseur Intelligent (analyseur_intelligent.py)
    ↓
Tesseract OCR + Extraction
    ↓
JSON response → ngrok → Power Automate
    ↓
Créer élément dans liste SharePoint "Certifications"
```

---

## 📞 Support

Si tu rencontres des problèmes :
1. Vérifie les logs dans les Terminaux 1 et 2
2. Consulte la documentation de Power Automate
3. Teste chaque composant séparément (API, ngrok, Power Automate)

**Bon courage ! 🚀**