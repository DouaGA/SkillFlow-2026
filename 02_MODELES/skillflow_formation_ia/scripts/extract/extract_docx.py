# scripts/extract/extract_docx.py
"""
Extrait le texte des fichiers Word
"""
from docx import Document
from pathlib import Path

class DOCXExtractor:
    def __init__(self, input_path):
        self.input_path = Path(input_path)
        
    def extract(self):
        """Extrait tout le texte"""
        doc = Document(self.input_path)
        return "\n".join([p.text for p in doc.paragraphs])
    
    def extract_exercises(self):
        """Extrait les exercices structurés"""
        doc = Document(self.input_path)
        exercises = []
        current_ex = None
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
                
            if "exercice" in text.lower() and ":" in text:
                if current_ex:
                    exercises.append(current_ex)
                current_ex = {
                    "titre": text,
                    "enonce": [],
                    "solution": []
                }
            elif current_ex:
                if "solution" in text.lower() or "correction" in text.lower():
                    current_ex["solution"].append(text)
                else:
                    current_ex["enonce"].append(text)
        
        if current_ex:
            exercises.append(current_ex)
        
        return exercises