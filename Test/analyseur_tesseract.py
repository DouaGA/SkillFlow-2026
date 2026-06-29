"""
FICHIER: analyseur_tesseract.py
ROLE: Analyseur de certificats avec Tesseract
AUTEUR: [Votre Nom]
"""

import cv2
import pytesseract
import re
from PIL import Image
import os
from datetime import datetime

# Configurer le chemin (ajustez si nécessaire)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


class AnalyseurCertificatTesseract:
    """Analyseur de certificats avec Tesseract."""
    
    def __init__(self):
        self.patterns = {
            'nom': [r"Nom[:\s]*([A-Za-zÀ-ÿ\s]+)", r"Décerné à[:\s]*([A-Za-zÀ-ÿ\s]+)"],
            'date': [r"(\d{2}[/-]\d{2}[/-]\d{4})", r"(\d{4}-\d{2}-\d{2})"],
            'organisme': [r"Organisme[:\s]*([A-Za-zÀ-ÿ\s]+)", r"(Alight|Microsoft|Google|Cisco|IBM)"],
            'formation': [r"Formation[:\s]*([A-Za-zÀ-ÿ\s]+)", r"formation ['\"]([^'\"]+)['\"]"],
            'note': [r"(\d{1,3}\s*%)", r"Note[:\s]*(\d{1,3})"],
        }
        self.seuil_confiance = 0.6
    
    def preprocess(self, chemin):
        """Améliore l'image pour l'OCR."""
        img = cv2.imread(chemin)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        return thresh
    
    def extraire_texte(self, chemin):
        """Extrait le texte avec Tesseract."""
        img = self.preprocess(chemin)
        texte = pytesseract.image_to_string(img, lang='fra+eng')
        return texte
    
    def analyser(self, chemin):
        """Analyse complète d'un certificat."""
        print(f"\n🔍 Analyse de {os.path.basename(chemin)}")
        
        # Extraire le texte
        texte = self.extraire_texte(chemin)
        
        # Extraire les informations
        infos = {}
        for champ, patterns in self.patterns.items():
            for pattern in patterns:
                match = re.search(pattern, texte, re.IGNORECASE)
                if match:
                    infos[champ] = match.group(1).strip() if match.groups() else match.group(0).strip()
                    break
        
        # Calculer confiance
        confiance = len([v for v in infos.values() if v]) / len(self.patterns)
        
        return {
            'infos': infos,
            'confiance': confiance,
            'statut': 'auto' if confiance >= self.seuil_confiance else 'manuel',
            'date': datetime.now().isoformat()
        }


# Test
if __name__ == "__main__":
    a = AnalyseurCertificatTesseract()
    
    # Si vous avez une image test
    if os.path.exists("certificat_test.png"):
        resultat = a.analyser("certificat_test.png")
        print("\n📋 RÉSULTAT:")
        for champ, valeur in resultat['infos'].items():
            if valeur:
                print(f"   {champ}: {valeur}")
        print(f"\n📊 Confiance: {resultat['confiance']:.2f}")
        print(f"   Statut: {resultat['statut']}")
    else:
        print("Créez d'abord une image test avec test_tesseract.py")