"""
Extrait le texte des fichiers PowerPoint - VERSION CORRIGÉE
"""

from pptx import Presentation
from pathlib import Path
import re

class PPTXExtractor:
    def __init__(self, input_path):
        """
        Initialise l'extracteur avec le chemin du fichier
        
        Args:
            input_path: Chemin vers le fichier PowerPoint (str ou Path)
        """
        self.input_path = Path(input_path)
        
    def extract(self):
        """Extrait tout le texte du PowerPoint"""
        try:
            prs = Presentation(str(self.input_path))
            text_content = []
            
            for slide in prs.slides:
                slide_text = []
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text = shape.text.strip()
                        if text:
                            slide_text.append(text)
                
                if slide_text:
                    text_content.append("\n".join(slide_text))
            
            return "\n\n".join(text_content)
        
        except Exception as e:
            print(f"❌ Erreur lors de l'extraction de {self.input_path.name}: {e}")
            return ""
    
    def extract_structure(self):
        """Extrait la structure (titres, puces)"""
        try:
            prs = Presentation(str(self.input_path))
            
            structure = {
                "titre": prs.core_properties.title or self.input_path.stem,
                "slides": []
            }
            
            for slide in prs.slides:
                slide_data = {
                    "titre": slide.shapes.title.text if slide.shapes.title else "",
                    "contenu": [],
                    "type": self._detect_slide_type(slide)
                }
                
                # Extraire le contenu des autres formes
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape != slide.shapes.title:
                        text = shape.text.strip()
                        if text:
                            slide_data["contenu"].append(text)
                
                structure["slides"].append(slide_data)
            
            return structure
            
        except Exception as e:
            print(f"❌ Erreur lors de l'extraction de la structure: {e}")
            return {"titre": "", "slides": []}
    
    def _detect_slide_type(self, slide):
        """Détecte le type de slide"""
        titre = slide.shapes.title.text.lower() if slide.shapes.title else ""
        
        if "exercice" in titre or "tp" in titre or "travaux pratiques" in titre:
            return "exercice"
        elif "évaluation" in titre or "qcm" in titre or "test" in titre:
            return "evaluation"
        elif "objectif" in titre:
            return "objectifs"
        else:
            return "cours"

# Test
if __name__ == "__main__":
    # Test avec un fichier
    test_file = Path("../../data/00_raw/formations_entreprise/test_formation.pptx")
    if test_file.exists():
        extractor = PPTXExtractor(test_file)
        print("🔍 Test d'extraction...")
        text = extractor.extract()
        print(f"✅ Texte extrait: {len(text)} caractères")
        
        struct = extractor.extract_structure()
        print(f"✅ Structure extraite: {len(struct['slides'])} slides")
    else:
        print("⚠️ Aucun fichier test trouvé")