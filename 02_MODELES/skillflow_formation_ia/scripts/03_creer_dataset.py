#!/usr/bin/env python3
"""
Crée le dataset JSONL pour le fine-tuning.
"""

import json
import random
from pathlib import Path

class DatasetCreator:
    def __init__(self, input_dir="data/02_processed/formations_normalisees", output_dir="data/02_processed/datasets"):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def creer_exemples(self, formation):
        """Crée des exemples pour le fine-tuning"""
        
        exemples = []
        domaine = formation["domaine"]
        niveau = formation["niveau"]
        contenu = formation["contenu"]
        sections = formation.get("sections", {})
        
        # 1. Formation complète
        exemples.append({
            "instruction": f"Génère une formation complète sur {domaine} pour niveau {niveau}.",
            "output": contenu[:3000],
            "text": f"### Instruction:\nGénère une formation complète sur {domaine} pour niveau {niveau}.\n\n### Response:\n{contenu[:3000]}",
            "type": "complete",
            "domaine": domaine
        })
        
        # 2. Par section
        for section_name, section_content in sections.items():
            if section_content and len(section_content) > 200:
                exemples.append({
                    "instruction": f"Explique la {section_name} d'une formation {domaine}.",
                    "output": section_content[:1500],
                    "text": f"### Instruction:\nExplique la {section_name} d'une formation {domaine}.\n\n### Response:\n{section_content[:1500]}",
                    "type": section_name,
                    "domaine": domaine
                })
        
        return exemples
    
    def creer_dataset(self):
        """Crée le dataset complet"""
        
        tous_exemples = []
        
        for famille_dir in self.input_dir.iterdir():
            if not famille_dir.is_dir():
                continue
            
            for json_file in famille_dir.glob("*.json"):
                with open(json_file, 'r', encoding='utf-8') as f:
                    formation = json.load(f)
                
                exemples = self.creer_exemples(formation)
                tous_exemples.extend(exemples)
                print(f"  {json_file.name} : {len(exemples)} exemples")
        
        # Mélanger
        random.shuffle(tous_exemples)
        
        # Split
        split = int(len(tous_exemples) * 0.9)
        train = tous_exemples[:split]
        val = tous_exemples[split:]
        
        # Sauvegarder
        train_path = self.output_dir / "training_data.jsonl"
        val_path = self.output_dir / "validation_data.jsonl"
        
        with open(train_path, 'w', encoding='utf-8') as f:
            for ex in train:
                f.write(json.dumps(ex, ensure_ascii=False) + '\n')
        
        with open(val_path, 'w', encoding='utf-8') as f:
            for ex in val:
                f.write(json.dumps(ex, ensure_ascii=False) + '\n')
        
        # Stats
        stats = {
            "total": len(tous_exemples),
            "train": len(train),
            "val": len(val),
            "types": {}
        }
        
        for ex in tous_exemples:
            t = ex["type"]
            stats["types"][t] = stats["types"].get(t, 0) + 1
        
        with open(self.output_dir / "stats.json", 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"\n✅ Dataset créé : {len(tous_exemples)} exemples")
        print(f"   Train : {len(train)} | Val : {len(val)}")
        
        return train_path, val_path

if __name__ == "__main__":
    creator = DatasetCreator()
    creator.creer_dataset()