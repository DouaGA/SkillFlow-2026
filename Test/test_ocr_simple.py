"""
FICHIER: test_ocr_simple.py
ROLE: Premier test pour voir si EasyOCR fonctionne
"""

import easyocr
import cv2
import numpy as np
from pathlib import Path

print("=" * 60)
print("TEST SIMPLE D'EASYOCR")
print("=" * 60)

# 1. Initialiser le lecteur
print("\n1. Initialisation du lecteur EasyOCR...")
reader = easyocr.Reader(['fr', 'en'], gpu=False)
print("   ✅ Lecteur prêt !")

# 2. Créer une image de test (si vous n'en avez pas)
print("\n2. Création d'une image de test...")

# Créer une image blanche
img = np.ones((300, 800, 3), dtype=np.uint8) * 255

# Ajouter du texte avec OpenCV
font = cv2.FONT_HERSHEY_SIMPLEX
cv2.putText(img, "CERTIFICAT DE FORMATION", (50, 80), font, 1, (0,0,0), 2)
cv2.putText(img, "Jean Dupont", (50, 140), font, 1, (0,0,0), 2)
cv2.putText(img, "Python pour Data Science", (50, 200), font, 1, (0,0,0), 2)
cv2.putText(img, "Date: 15/03/2025", (50, 260), font, 1, (0,0,0), 2)

# Sauvegarder l'image
chemin_test = "certificats_test/test_certificat.png"
cv2.imwrite(chemin_test, img)
print(f"   ✅ Image créée: {chemin_test}")

# 3. Lire l'image avec EasyOCR
print("\n3. Analyse OCR de l'image...")
resultats = reader.readtext(chemin_test)

print(f"\n📝 RÉSULTATS OCR:")
print("-" * 40)
for i, detection in enumerate(resultats):
    texte = detection[1]
    confiance = detection[2]
    print(f"   Texte {i+1}: '{texte}' (confiance: {confiance:.2f})")

print("\n" + "=" * 60)
print("✅ TEST RÉUSSI !")
print("=" * 60)