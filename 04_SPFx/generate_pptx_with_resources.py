#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur PPTX avec slide Ressources intégrée
Détecte automatiquement les modèles LLM et les enregistre dans SharePoint
"""

import os
import json
from pathlib import Path
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import sys

# Configuration
MODELS_PATH = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models"
OUTPUT_PATH = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx"
RESOURCES_CONFIG = os.path.join(OUTPUT_PATH, "resources_catalog.json")

class ResourcesDetector:
    """Détecte et catégorise les ressources (modèles LLM, assets, etc.)"""
    
    def __init__(self, models_path: str):
        self.models_path = Path(models_path)
        self.resources = {
            "models": [],
            "datasets": [],
            "scripts": [],
            "configs": []
        }
    
    def detect_models(self) -> list:
        """Détecte tous les modèles LLM disponibles"""
        models = []
        
        if not self.models_path.exists():
            print(f"[ERROR] Chemin modeles non trouve: {self.models_path}")
            return models
        
        for model_dir in self.models_path.iterdir():
            if model_dir.is_dir():
                model_info = {
                    "name": model_dir.name,
                    "type": self._detect_model_type(model_dir),
                    "path": str(model_dir),
                    "size": self._get_directory_size(model_dir),
                    "created": datetime.fromtimestamp(model_dir.stat().st_ctime).isoformat(),
                    "files_count": len(list(model_dir.rglob("*"))),
                    "description": self._get_model_description(model_dir),
                    "framework": self._detect_framework(model_dir)
                }
                models.append(model_info)
                print(f"[OK] Modele detecte: {model_info['name']} ({model_info['type']})")
        
        return models
    
    def _detect_model_type(self, model_dir: Path) -> str:
        """Détecte le type de modèle basé sur les fichiers contenus"""
        files = list(model_dir.glob("*"))
        file_names = [f.name.lower() for f in files]
        dir_name = model_dir.name.lower()
        
        # Détection Vosk
        if "vosk" in dir_name or any("vosk" in name for name in file_names):
            return "Vosk (Speech Recognition FR)"
        
        # Détection Hugging Face (config.json + model.safetensors ou pytorch_model.bin)
        if "config.json" in file_names:
            if "model.safetensors" in file_names:
                return "Hugging Face (Safetensors Fine-tuned)"
            elif "pytorch_model.bin" in file_names:
                return "Hugging Face (PyTorch Fine-tuned)"
            else:
                return "Hugging Face (Config-based)"
        
        # Détection checkpoint
        if "checkpoint" in dir_name:
            if any(".safetensors" in name for name in file_names):
                return "PyTorch Checkpoint (Safetensors)"
            elif any(".pt" in name or ".pth" in name for name in file_names):
                return "PyTorch Checkpoint"
        
        # Détection par extensions
        if any(".onnx" in name for name in file_names):
            return "ONNX Model"
        elif any("pytorch_model.bin" in name for name in file_names):
            return "PyTorch Model"
        elif any(".pt" in name or ".pth" in name for name in file_names):
            return "PyTorch Model"
        elif any(".pb" in name for name in file_names):
            return "TensorFlow Model"
        elif any(".h5" in name for name in file_names):
            return "Keras/TensorFlow Model"
        else:
            return "AI Model"
    
    def _detect_framework(self, model_dir: Path) -> str:
        """Détecte le framework utilisé"""
        files = list(model_dir.glob("*"))
        file_names = [f.name.lower() for f in files]
        
        if any("vosk" in name for name in file_names) or "vosk" in model_dir.name.lower():
            return "Vosk"
        elif "config.json" in file_names or "pytorch_model.bin" in file_names:
            return "Hugging Face/PyTorch"
        elif any(".safetensors" in name for name in file_names):
            return "Safetensors"
        elif any(".pt" in name or ".pth" in name for name in file_names):
            return "PyTorch"
        elif any(".pb" in name for name in file_names):
            return "TensorFlow"
        elif any(".h5" in name for name in file_names):
            return "Keras"
        else:
            return "Unknown"
    
    def _get_model_description(self, model_dir: Path) -> str:
        """Extrait la description du modèle"""
        readme_path = model_dir / "README.md"
        
        if readme_path.exists():
            try:
                with open(readme_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Prendre les 200 premiers caractères de la description
                    return content[:200].replace('\n', ' ').strip()
            except:
                pass
        
        # Description par défaut basée sur le nom
        name = model_dir.name.lower()
        if "vosk" in name:
            return "Modèle de reconnaissance vocale Vosk pour le français"
        elif "checkpoint" in name:
            return "Modèle fine-tuné avec checkpoints de formation"
        else:
            return "Modèle IA détecté"
    
    def _get_directory_size(self, directory: Path) -> str:
        """Calcule la taille totale du répertoire"""
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(directory):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                if os.path.exists(fp):
                    total_size += os.path.getsize(fp)
        
        # Convertir en format lisible
        for unit in ['B', 'KB', 'MB', 'GB']:
            if total_size < 1024.0:
                return f"{total_size:.2f} {unit}"
            total_size /= 1024.0
        return f"{total_size:.2f} TB"
    
    def get_all_resources(self) -> dict:
        """Récupère toutes les ressources détectées"""
        self.resources["models"] = self.detect_models()
        return self.resources

class PPTXResourcesGenerator:
    """Génère un PPTX avec slide Ressources"""
    
    def __init__(self, resources: dict):
        self.prs = Presentation()
        self.prs.slide_width = Inches(10)
        self.prs.slide_height = Inches(7.5)
        self.resources = resources
    
    def add_resources_slide(self):
        """Ajoute une slide complète dédiée aux ressources"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])  # Blank layout
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(240, 245, 250)
        
        # Titre
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.8))
        title_frame = title_box.text_frame
        title_frame.text = "📚 Ressources & Modèles LLM"
        title_frame.paragraphs[0].font.size = Pt(44)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = RGBColor(25, 50, 100)
        
        # Sous-titre
        subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.1), Inches(9), Inches(0.4))
        subtitle_frame = subtitle_box.text_frame
        subtitle_frame.text = f"Catalogue complet des modèles IA - Généré le {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        subtitle_frame.paragraphs[0].font.size = Pt(14)
        subtitle_frame.paragraphs[0].font.italic = True
        subtitle_frame.paragraphs[0].font.color.rgb = RGBColor(100, 100, 100)
        
        # Section Modèles
        if self.resources.get("models"):
            self._add_models_section(slide)
        else:
            print("⚠️ Aucun modèle détecté")
    
    def _add_models_section(self, slide):
        """Ajoute la section des modèles à la slide"""
        models = self.resources["models"]
        y_position = 1.6
        
        # Entête colonne
        headers = ["Modèle", "Type", "Framework", "Taille"]
        header_x = [Inches(0.5), Inches(2.5), Inches(5.5), Inches(8)]
        
        for i, header in enumerate(headers):
            header_box = slide.shapes.add_textbox(header_x[i], Inches(y_position), Inches(2), Inches(0.3))
            header_frame = header_box.text_frame
            header_frame.text = header
            header_frame.paragraphs[0].font.bold = True
            header_frame.paragraphs[0].font.size = Pt(11)
            header_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
            
            # Fond coloré pour l'entête
            shape = slide.shapes.add_shape(1, header_x[i], Inches(y_position), Inches(2), Inches(0.3))
            shape.fill.solid()
            shape.fill.fore_color.rgb = RGBColor(25, 50, 100)
            shape.line.color.rgb = RGBColor(25, 50, 100)
            slide.shapes._spTree.remove(shape._element)
            slide.shapes._spTree.insert(2, shape._element)
        
        y_position += 0.4
        
        # Données modèles
        for idx, model in enumerate(models):
            row_colors = [RGBColor(240, 245, 250), RGBColor(220, 235, 250)]
            bg_color = row_colors[idx % 2]
            
            # Fond ligne
            row_shape = slide.shapes.add_shape(1, Inches(0.5), Inches(y_position), Inches(9), Inches(0.35))
            row_shape.fill.solid()
            row_shape.fill.fore_color.rgb = bg_color
            row_shape.line.color.rgb = RGBColor(200, 200, 200)
            slide.shapes._spTree.remove(row_shape._element)
            slide.shapes._spTree.insert(2, row_shape._element)
            
            # Données
            data = [
                model["name"],
                model["type"],
                model.get("framework", "Unknown"),
                model["size"]
            ]
            
            for col_idx, value in enumerate(data):
                text_box = slide.shapes.add_textbox(header_x[col_idx] + Inches(0.1), Inches(y_position + 0.05), Inches(1.8), Inches(0.25))
                text_frame = text_box.text_frame
                text_frame.text = str(value)
                text_frame.word_wrap = True
                text_frame.paragraphs[0].font.size = Pt(9)
                text_frame.paragraphs[0].font.color.rgb = RGBColor(40, 40, 40)
            
            y_position += 0.4
        
        # Section Descriptions (si place disponible)
        if y_position < 6.5:
            y_position += 0.2
            desc_title_box = slide.shapes.add_textbox(Inches(0.5), Inches(y_position), Inches(9), Inches(0.3))
            desc_title_frame = desc_title_box.text_frame
            desc_title_frame.text = "📝 Descriptions"
            desc_title_frame.paragraphs[0].font.bold = True
            desc_title_frame.paragraphs[0].font.size = Pt(12)
            desc_title_frame.paragraphs[0].font.color.rgb = RGBColor(25, 50, 100)
            
            y_position += 0.35
            for model in models:
                if y_position < 6.8:
                    desc_text = f"• {model['name']}: {model.get('description', 'N/A')}"
                    desc_box = slide.shapes.add_textbox(Inches(0.7), Inches(y_position), Inches(8.6), Inches(0.35))
                    desc_frame = desc_box.text_frame
                    desc_frame.text = desc_text
                    desc_frame.word_wrap = True
                    desc_frame.paragraphs[0].font.size = Pt(9)
                    desc_frame.paragraphs[0].font.color.rgb = RGBColor(60, 60, 60)
                    y_position += 0.35
    
    def save(self, filename: str = "presentation_with_resources.pptx"):
        """Sauvegarde la présentation"""
        output_path = os.path.join(OUTPUT_PATH, filename)
        self.prs.save(output_path)
        print(f"[OK] PPTX genere: {output_path}")
        return output_path

def save_resources_catalog(resources: dict):
    """Sauvegarde le catalogue des ressources au format JSON"""
    catalog = {
        "timestamp": datetime.now().isoformat(),
        "total_models": len(resources.get("models", [])),
        "models": resources.get("models", []),
        "base_path": MODELS_PATH
    }
    
    with open(RESOURCES_CONFIG, 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    
    print(f"[OK] Catalogue sauvegarde: {RESOURCES_CONFIG}")
    return catalog

def main():
    """Flux principal"""
    print("[>] Demarrage de la generation PPTX avec ressources...")
    
    # Detection des ressources
    print("\n[*] Etape 1: Detection des ressources...")
    detector = ResourcesDetector(MODELS_PATH)
    resources = detector.get_all_resources()
    
    # Sauvegarde du catalogue
    print("\n[*] Etape 2: Sauvegarde du catalogue...")
    catalog = save_resources_catalog(resources)
    
    # Generation PPTX
    print("\n[*] Etape 3: Generation PPTX...")
    generator = PPTXResourcesGenerator(resources)
    generator.add_resources_slide()
    output_file = generator.save()
    
    # Resume
    print("\n" + "="*60)
    print("[OK] SUCCES - Resume de la generation:")
    print("="*60)
    print(f"[#] Modeles detectes: {catalog['total_models']}")
    for model in catalog['models']:
        print(f"   * {model['name']} ({model['type']}) - {model['size']}")
    print(f"\n[FILE] Fichier genere: {output_file}")
    print(f"[LIST] Catalogue: {RESOURCES_CONFIG}")
    print("="*60)
    
    return output_file, catalog

if __name__ == "__main__":
    main()
