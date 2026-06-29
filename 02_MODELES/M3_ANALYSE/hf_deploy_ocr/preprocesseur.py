"""
FICHIER: preprocesseur.py
ROLE: Prétraitement agressif pour améliorer l'OCR
"""

import cv2
import numpy as np

class Preprocesseur:
    """Prétraitement agressif pour maximiser la reconnaissance"""
    
    def preprocess(self, image):
        """Pipeline de prétraitement agressif"""
        
        # 1. Convertir en gris
        if len(image.shape) == 3:
            gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gris = image
        
        # 2. Agrandir l'image (important pour petits textes)
        gris = cv2.resize(gris, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        
        # 3. Débruitage
        gris = cv2.medianBlur(gris, 3)
        
        # 4. Seuillage adaptatif (convertir en noir et blanc PUR)
        binaire = cv2.adaptiveThreshold(
            gris, 255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # 5. Inverser si nécessaire (texte noir sur fond blanc)
        # (Tesseract préfère texte noir sur fond blanc)
        moyenne = np.mean(binaire)
        if moyenne > 127:  # Si fond est blanc
            binaire = cv2.bitwise_not(binaire)
        
        return binaire