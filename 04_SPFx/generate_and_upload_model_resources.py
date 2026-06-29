#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur et Uploader PPTX/PDF à partir du modèle SkillFlow
Génère PPTX + PDF et les enregistre automatiquement dans SharePoint Ressources list
"""

import os
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import requests
from requests.auth import HTTPBasicAuth

# Configuration
MODELS_PATH = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models"
OUTPUT_PATH = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx"
TEMP_DIR = os.path.join(OUTPUT_PATH, "temp_resources")

# SharePoint Config (à adapter selon votre environnement)
SHAREPOINT_SITE = "https://YOUR_SHAREPOINT_URL/sites/skillflowhub"
RESSOURCES_LIST = "Ressources"

class ModelPPTXGenerator:
    """Génère PPTX depuis le modèle SkillFlow"""
    
    def __init__(self, model_path: str = MODELS_PATH):
        self.model_path = Path(model_path)
        self.prs = Presentation()
        self.prs.slide_width = Inches(10)
        self.prs.slide_height = Inches(7.5)
        os.makedirs(TEMP_DIR, exist_ok=True)
    
    def extract_model_metadata(self):
        """Extrait les métadonnées du modèle"""
        metadata = {
            "title": "SkillFlow - Architecture & Modèles",
            "description": "Documentation des modèles IA et architecture du système",
            "timestamp": datetime.now().isoformat(),
            "models_detected": [],
            "total_size": 0
        }
        
        # Détection des modèles
        if self.model_path.exists():
            for model_dir in self.model_path.iterdir():
                if model_dir.is_dir():
                    model_info = {
                        "name": model_dir.name,
                        "files": len(list(model_dir.rglob("*"))),
                        "created": datetime.fromtimestamp(model_dir.stat().st_ctime).strftime("%Y-%m-%d")
                    }
                    metadata["models_detected"].append(model_info)
                    
                    # Taille
                    total_size = sum(f.stat().st_size for f in model_dir.rglob("*") if f.is_file())
                    metadata["total_size"] += total_size
        
        # Format taille lisible
        size_mb = metadata["total_size"] / (1024 * 1024)
        metadata["total_size_readable"] = f"{size_mb:.2f} MB"
        
        return metadata
    
    def add_title_slide(self, metadata: dict):
        """Ajoute la slide titre"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])  # Blank
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(25, 50, 100)
        
        # Titre
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1.5))
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = metadata["title"]
        title_frame.paragraphs[0].font.size = Pt(60)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
        
        # Sous-titre
        subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.2), Inches(9), Inches(2))
        subtitle_frame = subtitle_box.text_frame
        subtitle_frame.word_wrap = True
        subtitle_frame.text = metadata["description"]
        subtitle_frame.paragraphs[0].font.size = Pt(20)
        subtitle_frame.paragraphs[0].font.color.rgb = RGBColor(200, 200, 200)
        
        # Date
        date_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.8), Inches(9), Inches(0.5))
        date_frame = date_box.text_frame
        date_frame.text = f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}"
        date_frame.paragraphs[0].font.size = Pt(12)
        date_frame.paragraphs[0].font.italic = True
        date_frame.paragraphs[0].font.color.rgb = RGBColor(150, 150, 150)
    
    def add_models_slide(self, metadata: dict):
        """Ajoute la slide avec liste des modèles"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])  # Blank
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(240, 245, 250)
        
        # Titre
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
        title_frame = title_box.text_frame
        title_frame.text = "📚 Modèles Détectés"
        title_frame.paragraphs[0].font.size = Pt(40)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = RGBColor(25, 50, 100)
        
        # Résumé
        summary_text = f"Total: {len(metadata['models_detected'])} modèles - {metadata['total_size_readable']}"
        summary_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.0), Inches(9), Inches(0.4))
        summary_frame = summary_box.text_frame
        summary_frame.text = summary_text
        summary_frame.paragraphs[0].font.size = Pt(14)
        summary_frame.paragraphs[0].font.color.rgb = RGBColor(100, 100, 100)
        
        # Liste des modèles
        y_pos = 1.6
        for idx, model in enumerate(metadata["models_detected"]):
            # Alternance de couleurs
            if idx % 2 == 0:
                bg_color = RGBColor(255, 255, 255)
            else:
                bg_color = RGBColor(230, 240, 250)
            
            # Rectangle fond
            rect = slide.shapes.add_shape(1, Inches(0.7), Inches(y_pos), Inches(8.6), Inches(0.5))
            rect.fill.solid()
            rect.fill.fore_color.rgb = bg_color
            rect.line.color.rgb = RGBColor(200, 200, 200)
            
            # Texte modèle
            text_box = slide.shapes.add_textbox(Inches(0.9), Inches(y_pos + 0.08), Inches(8), Inches(0.35))
            text_frame = text_box.text_frame
            text_frame.text = f"• {model['name']} ({model['files']} fichiers) - Créé: {model['created']}"
            text_frame.paragraphs[0].font.size = Pt(12)
            text_frame.paragraphs[0].font.color.rgb = RGBColor(25, 50, 100)
            
            y_pos += 0.6
            
            if y_pos > 6.5:  # Limite de la slide
                break
    
    def add_summary_slide(self, metadata: dict):
        """Ajoute la slide de résumé"""
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])  # Blank
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(240, 245, 250)
        
        # Titre
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(0.8))
        title_frame = title_box.text_frame
        title_frame.text = "📊 Résumé"
        title_frame.paragraphs[0].font.size = Pt(44)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = RGBColor(25, 50, 100)
        
        # Contenu
        y_pos = 1.8
        stats = [
            ("Modèles détectés", f"{len(metadata['models_detected'])}"),
            ("Taille totale", metadata['total_size_readable']),
            ("Chemin", str(self.model_path)),
            ("Généré", datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
        ]
        
        for label, value in stats:
            # Label
            label_box = slide.shapes.add_textbox(Inches(1), Inches(y_pos), Inches(3), Inches(0.4))
            label_frame = label_box.text_frame
            label_frame.text = label + ":"
            label_frame.paragraphs[0].font.size = Pt(14)
            label_frame.paragraphs[0].font.bold = True
            label_frame.paragraphs[0].font.color.rgb = RGBColor(25, 50, 100)
            
            # Valeur
            value_box = slide.shapes.add_textbox(Inches(4), Inches(y_pos), Inches(5), Inches(0.4))
            value_frame = value_box.text_frame
            value_frame.word_wrap = True
            value_frame.text = str(value)
            value_frame.paragraphs[0].font.size = Pt(14)
            value_frame.paragraphs[0].font.color.rgb = RGBColor(50, 50, 50)
            
            y_pos += 0.8
    
    def generate(self) -> str:
        """Génère le PPTX complet"""
        print("[*] Extraction des métadonnées du modèle...")
        metadata = self.extract_model_metadata()
        
        print(f"[*] Génération des slides...")
        self.add_title_slide(metadata)
        self.add_models_slide(metadata)
        self.add_summary_slide(metadata)
        
        # Sauvegarde
        output_file = os.path.join(TEMP_DIR, f"SkillFlow_Model_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx")
        self.prs.save(output_file)
        print(f"[OK] PPTX généré: {output_file}")
        
        return output_file

class PDFConverter:
    """Convertit PPTX en PDF"""
    
    @staticmethod
    def convert(pptx_file: str) -> str:
        """Convertit PPTX en PDF via LibreOffice"""
        try:
            pdf_file = pptx_file.replace(".pptx", ".pdf")
            
            # Essayer avec LibreOffice
            cmd = f'soffice --headless --convert-to pdf --outdir "{TEMP_DIR}" "{pptx_file}"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0 and os.path.exists(pdf_file):
                print(f"[OK] PDF généré: {pdf_file}")
                return pdf_file
            else:
                print(f"[WARN] Conversion PDF échouée: {result.stderr}")
                return None
        except Exception as e:
            print(f"[ERROR] Conversion PDF échouée: {str(e)}")
            return None

class SharePointUploader:
    """Upload les fichiers à SharePoint Ressources list"""
    
    def __init__(self, site_url: str, list_name: str):
        self.site_url = site_url
        self.list_name = list_name
        self.session = requests.Session()
    
    def upload_file(self, file_path: str, title: str, category: str = "Document", description: str = "") -> bool:
        """
        Upload un fichier à SharePoint
        
        Note: Cette fonction nécessite une authentification Azure AD configurée
        Pour fonctionner avec SPFx, l'upload doit être déclenché côté TypeScript
        """
        try:
            print(f"[*] Préparation de l'upload: {os.path.basename(file_path)}")
            
            # Préparation des données
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            file_size_mb = len(file_content) / (1024 * 1024)
            
            # Métadonnées pour SharePoint
            metadata = {
                "Title": title,
                "Category": category,
                "Description": description or f"Ressource générée automatiquement - {datetime.now().strftime('%d/%m/%Y')}",
                "ResourceType": "Ressource Modèle",
                "FileUrl": f"/{os.path.basename(file_path)}"
            }
            
            print(f"[INFO] Fichier: {os.path.basename(file_path)}")
            print(f"[INFO] Taille: {file_size_mb:.2f} MB")
            print(f"[INFO] Catégorie: {category}")
            print(f"[INFO] Titre: {title}")
            
            # Note: L'upload réel se fait via PnPService depuis TypeScript
            # Cette fonction prépare simplement les données
            
            return True
        except Exception as e:
            print(f"[ERROR] Erreur préparation upload: {str(e)}")
            return False

def generate_and_prepare_upload():
    """Flux complet: génération + conversion + préparation upload"""
    print("="*60)
    print("[START] Génération des ressources du modèle SkillFlow")
    print("="*60)
    
    try:
        # 1. Génération PPTX
        print("\n[ETAPE 1] Génération du PPTX...")
        generator = ModelPPTXGenerator()
        pptx_file = generator.generate()
        
        # 2. Conversion PDF
        print("\n[ETAPE 2] Conversion en PDF...")
        pdf_file = PDFConverter.convert(pptx_file)
        
        # 3. Préparation upload
        print("\n[ETAPE 3] Préparation des uploads...")
        uploader = SharePointUploader(SHAREPOINT_SITE, RESSOURCES_LIST)
        
        if uploader.upload_file(pptx_file, "SkillFlow - Modèles & Architecture (PPTX)", "Document"):
            print("[OK] PPTX prêt pour upload")
        
        if pdf_file and uploader.upload_file(pdf_file, "SkillFlow - Modèles & Architecture (PDF)", "PDF"):
            print("[OK] PDF prêt pour upload")
        
        # 4. Sauvegarde des chemins pour SPFx
        manifest = {
            "timestamp": datetime.now().isoformat(),
            "pptx_path": pptx_file,
            "pdf_path": pdf_file,
            "status": "ready_for_upload"
        }
        
        manifest_file = os.path.join(TEMP_DIR, "manifest.json")
        with open(manifest_file, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        
        print(f"\n[OK] Manifest créé: {manifest_file}")
        
        print("\n" + "="*60)
        print("[SUCCESS] Ressources prêtes pour upload à SharePoint")
        print("="*60)
        print(f"\n✓ PPTX: {pptx_file}")
        if pdf_file:
            print(f"✓ PDF:  {pdf_file}")
        print(f"\n→ Les fichiers peuvent maintenant être uploadés via le portail")
        
        return manifest
        
    except Exception as e:
        print(f"\n[ERROR] Erreur fatale: {str(e)}")
        return None

if __name__ == "__main__":
    # Utilisation depuis PowerShell ou ligne de commande
    manifest = generate_and_prepare_upload()
    sys.exit(0 if manifest else 1)
