"""
FICHIER: test_chandra.py
ROLE: Premier test avec Chandra OCR
AUTEUR: [Votre Nom]
DATE: Aujourd'hui
"""

import os
import cv2
import numpy as np
from chandra.model import InferenceManager
from chandra.input import load_image

print("=" * 60)
print("🧪 TEST DE CHANDRA OCR")
print("=" * 60)

# ÉTAPE 1: Créer une image de test simple
print("\n1. Création d'une image de test...")

# Créer une image blanche
img = np.ones((400, 800, 3), dtype=np.uint8) * 255

# Ajouter du texte avec OpenCV
font = cv2.FONT_HERSHEY_SIMPLEX
cv2.putText(img, "CERTIFICAT DE FORMATION", (50, 80), font, 1, (0,0,0), 2)
cv2.putText(img, "Nom: Jean Dupont", (50, 140), font, 0.8, (0,0,0), 2)
cv2.putText(img, "Formation: Python pour Data Science", (50, 200), font, 0.8, (0,0,0), 2)
cv2.putText(img, "Organisme: Alight Learning", (50, 260), font, 0.8, (0,0,0), 2)
cv2.putText(img, "Date: 15/03/2025", (50, 320), font, 0.8, (0,0,0), 2)
cv2.putText(img, "Note: 92%", (50, 380), font, 0.8, (0,0,0), 2)

# Sauvegarder l'image
image_path = "test_chandra.png"
cv2.imwrite(image_path, img)
print(f"   ✅ Image créée: {image_path}")

# ÉTAPE 2: Initialiser Chandra
print("\n2. Initialisation de Chandra (peut prendre 30 secondes au premier lancement)...")
print("   ⏳ Téléchargement du modèle...")

try:
    # Initialiser le gestionnaire d'inférence
    manager = InferenceManager(method="hf")  # "hf" pour HuggingFace (local)
    print("   ✅ Chandra initialisé !")

    # ÉTAPE 3: Charger et analyser l'image
    print("\n3. Analyse de l'image...")
    images = [load_image(image_path)]
    results = manager.generate(images)

    # ÉTAPE 4: Afficher les résultats
    print("\n📝 RÉSULTATS DE L'OCR:")
    print("-" * 40)

    for i, result in enumerate(results):
        print(f"\nPage {i+1}:")
        print(result.markdown)
        print("-" * 40)

    # ÉTAPE 5: Sauvegarder les résultats
    with open("resultat_chandra.md", "w", encoding='utf-8') as f:
        f.write(results[0].markdown)
    print("\n✅ Résultat sauvegardé dans 'resultat_chandra.md'")

except Exception as e:
    print(f"\n❌ ERREUR: {e}")
    print("\n📌 SOLUTIONS POSSIBLES:")
    print("   1. Vérifiez votre connexion internet (Chandra doit télécharger le modèle)")
    print("   2. Réessayez dans 2 minutes")
    print("   3. Si l'erreur persiste, exécutez: python -m pip install --upgrade chandra-ocr")

print("\n" + "=" * 60)