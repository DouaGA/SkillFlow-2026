#!/usr/bin/env python3
"""
Normalise toutes les formations générées vers un format standard.
"""

import json
import re
from pathlib import Path

class Normalisateur:
    def __init__(self, input_dir="data/01_generation_ia", output_dir="data/02_processed/formations_normalisees"):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def normaliser(self, contenu):
        """Extrait les sections standard"""
        
        sections = {}
        
        # Patterns pour chaque section
        patterns = {
            "presentation": r"(?:présentation|introduction|contexte).*?(?=##|\Z)",
            "objectifs": r"objectifs?.*?(?=##|\Z)",
            "programme": r"(?:programme|plan|déroulé).*?(?=##|\Z)",
            "exercices": r"exercices?.*?(?=##|\Z)",
            "quiz": r"(?:quiz|évaluation|questions).*?(?=##|\Z)",
            "ressources": r"ressources.*?(?=##|\Z)",
            "projet": r"(?:projet|application).*?(?=##|\Z)"
        }
        
        for nom, pattern in patterns.items():
            match = re.search(pattern, contenu, re.IGNORECASE | re.DOTALL)
            sections[nom] = match.group(0).strip() if match else ""
        
        return sections
    
    def traiter_tous(self):
        """Traite tous les fichiers"""
        
        for famille_dir in self.input_dir.iterdir():
            if not famille_dir.is_dir():
                continue
            
            output_famille = self.output_dir / famille_dir.name
            output_famille.mkdir(parents=True, exist_ok=True)
            
            for json_file in famille_dir.glob("*.json"):
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Normaliser
                data["sections"] = self.normaliser(data["contenu"])
                
                # Sauvegarder
                output_path = output_famille / json_file.name
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
                print(f"✅ {json_file.name}")
        
        print(f"\n✅ Normalisation terminée")

if __name__ == "__main__":
    normalisateur = Normalisateur()
    normalisateur.traiter_tous()