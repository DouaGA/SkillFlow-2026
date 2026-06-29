#!/usr/bin/env python3
"""
Générateur PPTX SkillFlow avec Slide Ressources et Synchronisation SharePoint
Utilise les modèles LLM du dossier skillflow_clean/models/
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime
import requests
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

class ResourceManager:
    """Gère les ressources LLM et leur synchronisation avec SharePoint"""
    
    def __init__(self, models_path="../02_MODELES/skillflow_clean_v3/skillflow_clean/models"):
        self.models_path = Path(models_path)
        self.resources = []
        self.load_resources()
    
    def load_resources(self):
        """Charge les modèles LLM depuis le dossier models"""
        print(f"\n📦 Chargement des ressources depuis: {self.models_path}")
        
        if not self.models_path.exists():
            print(f"⚠️  Dossier modèles non trouvé: {self.models_path}")
            return
        
        # Scanner tous les dossiers et fichiers
        for item in self.models_path.iterdir():
            if item.is_dir():
                resource = {
                    'name': item.name,
                    'type': 'model',
                    'path': str(item),
                    'size': self.get_dir_size(item),
                    'created': datetime.fromtimestamp(item.stat().st_ctime).isoformat(),
                    'description': self.get_model_description(item.name)
                }
                self.resources.append(resource)
                print(f"  ✅ Modèle trouvé: {item.name} ({resource['size']})")
            elif item.suffix in ['.py', '.json', '.md', '.txt']:
                resource = {
                    'name': item.name,
                    'type': 'config' if item.suffix == '.json' else 'script',
                    'path': str(item),
                    'size': item.stat().st_size,
                    'created': datetime.fromtimestamp(item.stat().st_ctime).isoformat(),
                    'description': self.get_model_description(item.name)
                }
                self.resources.append(resource)
                print(f"  ✅ Ressource trouvée: {item.name}")
    
    def get_dir_size(self, path):
        """Calcule la taille totale d'un dossier"""
        total = 0
        try:
            for entry in Path(path).rglob('*'):
                if entry.is_file():
                    total += entry.stat().st_size
        except:
            pass
        return self.format_size(total)
    
    def format_size(self, bytes_size):
        """Formate la taille en MB/GB"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.2f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.2f} TB"
    
    def get_model_description(self, name):
        """Retourne une description selon le type de ressource"""
        descriptions = {
            'checkpoint-5': 'Modèle PyTorch fine-tuné - Checkpoint 5',
            'vosk-model-small-fr-0.22': 'Reconnaissance vocale français (Vosk)',
            'requirements.txt': 'Dépendances Python',
            'setup.py': 'Configuration d\'installation',
        }
        return descriptions.get(name, f'Ressource: {name}')
    
    def to_json(self):
        """Exporte les ressources en JSON"""
        return json.dumps(self.resources, indent=2, ensure_ascii=False)


class PPTXGeneratorWithResources:
    """Génère un PPTX avec slide Ressources"""
    
    def __init__(self, output_path="SkillFlow_IA_Resources.pptx", models_path=None):
        self.output_path = output_path
        self.prs = Presentation()
        self.prs.slide_width = Inches(10)
        self.prs.slide_height = Inches(7.5)
        self.resource_manager = ResourceManager(models_path or "../02_MODELES/skillflow_clean_v3/skillflow_clean/models")
    
    def add_title_slide(self):
        """Ajoute une slide titre"""
        slide_layout = self.prs.slide_layouts[0]
        slide = self.prs.slides.add_slide(slide_layout)
        
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        
        title.text = "SkillFlow IA"
        subtitle.text = "Plateforme de Formation Intelligente\nModèles LLM & Ressources"
        
        return slide
    
    def add_resources_slide(self):
        """Ajoute une slide complète avec les ressources"""
        slide_layout = self.prs.slide_layouts[1]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Titre
        title = slide.shapes.title
        title.text = "📦 Ressources - Modèles IA & Configuration"
        
        # Zone de contenu
        body_shape = slide.placeholders[1]
        tf = body_shape.text_frame
        tf.clear()
        tf.word_wrap = True
        
        # Header
        p = tf.paragraphs[0]
        p.text = "Modèles LLM et Composants Techniques"
        p.font.bold = True
        p.font.size = Pt(20)
        p.space_after = Pt(12)
        
        # Liste des ressources
        if self.resource_manager.resources:
            for resource in self.resource_manager.resources:
                p = tf.add_paragraph()
                p.text = f"• {resource['name']}"
                p.font.bold = True
                p.font.size = Pt(14)
                p.font.color.rgb = RGBColor(0, 51, 102)  # Bleu foncé
                p.space_after = Pt(4)
                
                # Description
                p = tf.add_paragraph()
                p.text = f"  {resource['description']}"
                p.font.size = Pt(12)
                p.level = 1
                p.space_after = Pt(2)
                
                # Détails
                p = tf.add_paragraph()
                detail_text = f"  Type: {resource['type']} | Taille: {resource['size']}"
                p.text = detail_text
                p.font.size = Pt(10)
                p.font.italic = True
                p.level = 1
                p.space_after = Pt(8)
        else:
            p = tf.add_paragraph()
            p.text = "⚠️  Aucune ressource trouvée"
            p.font.size = Pt(12)
            p.font.color.rgb = RGBColor(204, 0, 0)
        
        # Notes
        notes_text = "Les ressources LLM sont intégrées dans le microservice IA"
        notes_text += "\nDéployé sur Hugging Face Spaces et synchronisé avec SharePoint"
        slide.notes_slide.notes_text_frame.text = notes_text
        
        return slide
    
    def generate(self, include_title=True):
        """Génère le PPTX complet"""
        print(f"\n🎬 Génération du PPTX: {self.output_path}")
        
        if include_title:
            self.add_title_slide()
            print("  ✅ Slide titre ajoutée")
        
        self.add_resources_slide()
        print("  ✅ Slide Ressources ajoutée")
        
        # Sauvegarde
        self.prs.save(self.output_path)
        print(f"  ✅ PPTX sauvegardé: {self.output_path}")
        
        return {
            'success': True,
            'output': self.output_path,
            'resources_count': len(self.resource_manager.resources)
        }


class SharePointResourceSync:
    """Synchronise les ressources avec SharePoint"""
    
    def __init__(self, site_url, access_token):
        self.site_url = site_url
        self.access_token = access_token
        self.headers = {
            'Authorization': f'Bearer {access_token}',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }
    
    def register_resources(self, resources):
        """Enregistre les ressources dans la liste SharePoint"""
        print(f"\n📤 Synchronisation avec SharePoint: {self.site_url}")
        
        list_name = "Ressources"
        rest_endpoint = f"{self.site_url}/_api/web/lists/getbytitle('{list_name}')/items"
        
        registered = 0
        for resource in resources:
            try:
                payload = {
                    'Title': resource['name'],
                    'ResourceType': resource['type'],
                    'Description': resource['description'],
                    'ResourcePath': resource['path'],
                    'ResourceSize': resource['size'],
                    'CreatedDate': resource['created']
                }
                
                response = requests.post(rest_endpoint, json=payload, headers=self.headers)
                
                if response.status_code in [200, 201]:
                    print(f"  ✅ Ressource enregistrée: {resource['name']}")
                    registered += 1
                else:
                    print(f"  ⚠️  Erreur {response.status_code}: {resource['name']}")
                    print(f"     {response.text}")
            except Exception as e:
                print(f"  ❌ Erreur lors de l'enregistrement: {e}")
        
        print(f"\n📊 Résultat: {registered}/{len(resources)} ressources enregistrées")
        return registered


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Générer PPTX avec slide Ressources et synchroniser avec SharePoint"
    )
    
    parser.add_argument(
        "--output",
        default="SkillFlow_IA_Resources.pptx",
        help="Fichier PPTX de sortie (défaut: SkillFlow_IA_Resources.pptx)"
    )
    
    parser.add_argument(
        "--models-path",
        default="../02_MODELES/skillflow_clean_v3/skillflow_clean/models",
        help="Chemin vers le dossier des modèles LLM"
    )
    
    parser.add_argument(
        "--sync-sharepoint",
        action="store_true",
        help="Synchroniser les ressources avec SharePoint"
    )
    
    parser.add_argument(
        "--site-url",
        help="URL du site SharePoint (ex: https://tenant.sharepoint.com/sites/SkillFlow)"
    )
    
    parser.add_argument(
        "--token",
        help="Token Azure AD (ou utilisez AZURE_ACCESS_TOKEN env var)"
    )
    
    parser.add_argument(
        "--export-json",
        help="Exporter les ressources en JSON"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🚀 Générateur PPTX SkillFlow avec Ressources")
    print("=" * 60)
    
    # Générer le PPTX
    generator = PPTXGeneratorWithResources(args.output, args.models_path)
    result = generator.generate()
    
    # Exporter JSON si demandé
    if args.export_json:
        json_path = args.export_json
        with open(json_path, 'w', encoding='utf-8') as f:
            f.write(generator.resource_manager.to_json())
        print(f"\n✅ Ressources exportées en JSON: {json_path}")
    
    # Synchroniser avec SharePoint si demandé
    if args.sync_sharepoint:
        if not args.site_url:
            print("\n❌ Erreur: --site-url est obligatoire")
            sys.exit(1)
        
        token = args.token or os.getenv("AZURE_ACCESS_TOKEN")
        if not token:
            print("\n❌ Erreur: Token d'accès non fourni")
            sys.exit(1)
        
        sync = SharePointResourceSync(args.site_url, token)
        sync.register_resources(generator.resource_manager.resources)
    
    print("\n" + "=" * 60)
    print("✅ Génération terminée avec succès!")
    print("=" * 60)


if __name__ == "__main__":
    main()
