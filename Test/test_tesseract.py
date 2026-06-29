"""
FICHIER: test_tesseract.py
ROLE: Test OCR avec Tesseract (SANS conflit DLL)
AUTEUR: [Votre Nom]
"""

import cv2
import numpy as np
import pytesseract
from PIL import Image
import os

print("=" * 60)
print("🧪 TEST OCR AVEC TESSERACT")
print("=" * 60)

# Configurer le chemin de Tesseract (à modifier si nécessaire)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Vérifier que Tesseract est accessible
try:
    version = pytesseract.get_tesseract_version()
    print(f"✅ Tesseract trouvé: version {version}")
except Exception as e:
    print(f"❌ Tesseract non trouvé: {e}")
    print("\n📌 SOLUTION:")
    print("1. Vérifiez que Tesseract est installé")
    print("2. Vérifiez le chemin dans le code")
    print("3. Ou ajoutez au PATH: C:\\Program Files\\Tesseract-OCR")
    exit()

# ÉTAPE 1: Créer une image de test
print("\n1. Création de l'image de test...")

# Créer une image blanche
img = np.ones((400, 900, 3), dtype=np.uint8) * 255
font = cv2.FONT_HERSHEY_SIMPLEX

# Ajouter du texte (comme un vrai certificat)
cv2.putText(img, "CERTIFICAT DE FORMATION", (50, 80), font, 1, (0,0,0), 2)
cv2.putText(img, "Nom: Jean Dupont", (50, 140), font, 0.8, (0,0,0), 2)
cv2.putText(img, "Formation: Python pour Data Science", (50, 200), font, 0.8, (0,0,0), 2)
cv2.putText(img, "Organisme: Alight Learning", (50, 260), font, 0.8, (0,0,0), 2)
cv2.putText(img, "Date: 15/03/2025", (50, 320), font, 0.8, (0,0,0), 2)
cv2.putText(img, "Note: 92%", (50, 380), font, 0.8, (0,0,0), 2)

# Sauvegarder
cv2.imwrite("test_tesseract.png", img)
print("   ✅ Image créée: test_tesseract.png")

# Afficher l'image (optionnel)
print("   👁️ Image créée avec succès")

# ÉTAPE 2: OCR avec Tesseract
print("\n2. Lancement de l'OCR...")

# Lire l'image avec PIL
image = Image.open("test_tesseract.png")

# Extraire le texte
texte = pytesseract.image_to_string(image, lang='fra+eng')

print("\n📝 TEXTE EXTRAIT:")
print("-" * 40)
print(texte)
print("-" * 40)

# ÉTAPE 3: Extraction simple des informations
print("\n3. Extraction des informations...")

infos = {
    'nom': None,
    'formation': None,
    'organisme': None,
    'date': None,
    'note': None
}

# Recherche simple (vous améliorerez plus tard)
lignes = texte.split('\n')
for ligne in lignes:
    if 'Nom:' in ligne:
        infos['nom'] = ligne.replace('Nom:', '').strip()
    elif 'Formation:' in ligne:
        infos['formation'] = ligne.replace('Formation:', '').strip()
    elif 'Organisme:' in ligne:
        infos['organisme'] = ligne.replace('Organisme:', '').strip()
    elif 'Date:' in ligne:
        infos['date'] = ligne.replace('Date:', '').strip()
    elif 'Note:' in ligne:
        infos['note'] = ligne.replace('Note:', '').strip()

print("\n📋 INFORMATIONS EXTRAITES:")
for champ, valeur in infos.items():
    if valeur:
        print(f"   ✅ {champ}: {valeur}")
    else:
        print(f"   ⚠️ {champ}: Non trouvé")

# ÉTAPE 4: Sauvegarder le résultat
with open("resultat_tesseract.txt", "w", encoding='utf-8') as f:
    f.write(texte)

print("\n✅ Résultat sauvegardé dans 'resultat_tesseract.txt'")
print("=" * 60)