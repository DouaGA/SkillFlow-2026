#!/usr/bin/env python3
"""
Script Wrapper - Intégration complète PPTX + SharePoint
Génère le PPTX avec slide Ressources et synchronise avec SharePoint
"""

import subprocess
import sys
import os
import json
import argparse
from pathlib import Path
from datetime import datetime


class SkillFlowResourcesIntegration:
    """Orchestrateur pour la génération PPTX et sync SharePoint"""
    
    def __init__(self, config_file=None):
        self.config = self.load_config(config_file)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = f"resources_sync_{self.timestamp}.log"
    
    def load_config(self, config_file=None):
        """Charge la configuration depuis un fichier JSON"""
        config = {
            'models_path': '../02_MODELES/skillflow_clean_v3/skillflow_clean/models',
            'pptx_output': 'SkillFlow_IA_Resources.pptx',
            'json_export': 'resources_list.json',
            'site_url': 'https://tenant.sharepoint.com/sites/SkillFlow',
            'use_sharepoint': False,
            'dry_run': False
        }
        
        if config_file and Path(config_file).exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    config.update(user_config)
                    print(f"✅ Configuration chargée depuis: {config_file}")
            except Exception as e:
                print(f"⚠️  Erreur lors de la lecture du config: {e}")
        
        return config
    
    def print_header(self, title):
        """Affiche un header formaté"""
        print("\n" + "=" * 70)
        print(f"🚀 {title}")
        print("=" * 70)
    
    def log(self, message, level="INFO"):
        """Enregistre et affiche un message"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] [{level}] {message}"
        
        print(log_message)
        
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_message + "\n")
        except:
            pass
    
    def step_1_generate_pptx(self):
        """Étape 1: Générer le PPTX avec slide Ressources"""
        self.print_header("Étape 1: Génération du PPTX")
        
        self.log("Démarrage de la génération du PPTX...")
        
        cmd = [
            sys.executable,
            'generate_with_resources.py',
            '--output', self.config['pptx_output'],
            '--models-path', self.config['models_path'],
            '--export-json', self.config['json_export']
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            self.log("PPTX généré avec succès", "SUCCESS")
            print(result.stdout)
            return True
        except subprocess.CalledProcessError as e:
            self.log(f"Erreur lors de la génération: {e.stderr}", "ERROR")
            print(f"❌ Erreur: {e.stderr}")
            return False
    
    def step_2_export_resources(self):
        """Étape 2: Exporter les ressources en JSON"""
        self.print_header("Étape 2: Export des ressources")
        
        if not Path(self.config['json_export']).exists():
            self.log(f"Fichier JSON non trouvé: {self.config['json_export']}", "WARNING")
            return False
        
        try:
            with open(self.config['json_export'], 'r', encoding='utf-8') as f:
                resources = json.load(f)
            
            self.log(f"Ressources exportées: {len(resources)} éléments", "SUCCESS")
            
            # Afficher les ressources
            print(f"\n📋 Ressources trouvées ({len(resources)}):")
            for resource in resources:
                print(f"\n  • {resource['name']}")
                print(f"    Type: {resource['type']}")
                print(f"    Description: {resource['description']}")
                print(f"    Taille: {resource['size']}")
            
            return True
        except Exception as e:
            self.log(f"Erreur lors de l'export: {e}", "ERROR")
            return False
    
    def step_3_sync_sharepoint(self):
        """Étape 3: Synchroniser avec SharePoint (PowerShell)"""
        self.print_header("Étape 3: Synchronisation SharePoint")
        
        if not self.config['use_sharepoint']:
            self.log("Synchronisation SharePoint désactivée", "INFO")
            print("ℹ️  Synchronisation SharePoint désactivée")
            print("    Utilisez --sync-sharepoint pour l'activer")
            return True
        
        self.log("Démarrage de la synchronisation SharePoint...")
        
        # Construire la commande PowerShell
        dry_run_flag = "-DryRun" if self.config['dry_run'] else ""
        ps_script = f"""
        $SiteUrl = "{self.config['site_url']}"
        $ModelsPath = "{self.config['models_path']}"
        $DryRun = ${str(self.config['dry_run']).lower()}
        
        & .\\Sync-Resources.ps1 -SiteUrl $SiteUrl -ModelsPath $ModelsPath -AutoAuth
        """
        
        try:
            # Windows PowerShell ou PowerShell Core
            ps_cmd = ["powershell", "-NoProfile", "-Command", ps_script]
            
            result = subprocess.run(ps_cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                self.log("SharePoint synchronisé avec succès", "SUCCESS")
                print(result.stdout)
                return True
            else:
                self.log(f"Erreur PowerShell: {result.stderr}", "ERROR")
                print(f"❌ Erreur: {result.stderr}")
                return False
        
        except subprocess.TimeoutExpired:
            self.log("Timeout lors de la synchronisation SharePoint", "ERROR")
            return False
        except Exception as e:
            self.log(f"Erreur lors de la synchronisation: {e}", "ERROR")
            print(f"⚠️  Impossible d'exécuter le script PowerShell: {e}")
            print("    Essayez d'exécuter manuellement:")
            print(f"    powershell -NoProfile -File Sync-Resources.ps1 -SiteUrl {self.config['site_url']}")
            return False
    
    def run(self, skip_pptx=False, skip_sharepoint=False):
        """Exécute toutes les étapes"""
        self.print_header("Intégration Ressources SkillFlow")
        
        print("\n📋 Configuration:")
        print(f"  Chemin modèles: {self.config['models_path']}")
        print(f"  Sortie PPTX: {self.config['pptx_output']}")
        print(f"  Export JSON: {self.config['json_export']}")
        print(f"  Site SharePoint: {self.config['site_url']}")
        print(f"  Sync SharePoint: {'✅ Activée' if self.config['use_sharepoint'] else '❌ Désactivée'}")
        print(f"  Mode DryRun: {'🔍 Oui' if self.config['dry_run'] else '❌ Non'}")
        
        results = {
            'pptx': None,
            'resources': None,
            'sharepoint': None,
            'success': False
        }
        
        # Étape 1: Générer PPTX
        if not skip_pptx:
            results['pptx'] = self.step_1_generate_pptx()
            if not results['pptx']:
                self.log("Arrêt - Erreur lors de la génération du PPTX", "ERROR")
                return results
        
        # Étape 2: Export ressources
        results['resources'] = self.step_2_export_resources()
        
        # Étape 3: Sync SharePoint
        if not skip_sharepoint and self.config['use_sharepoint']:
            results['sharepoint'] = self.step_3_sync_sharepoint()
        
        results['success'] = all([v for k, v in results.items() if v is not None])
        
        # Résumé final
        self.print_header("Résumé Final")
        print("\n📊 Résultats:")
        print(f"  1. Génération PPTX: {'✅ Succès' if results['pptx'] else '⏭️  Skipped'}")
        print(f"  2. Export Ressources: {'✅ Succès' if results['resources'] else '❌ Échoué'}")
        print(f"  3. Sync SharePoint: {'✅ Succès' if results['sharepoint'] else '⏭️  Skipped/Échoué'}")
        print(f"\n  Statut Global: {'✅ Succès' if results['success'] else '⚠️  Partiel'}")
        print(f"\n📝 Logs: {self.log_file}")
        
        print("\n" + "=" * 70)
        
        return results


def main():
    parser = argparse.ArgumentParser(
        description="Intégration complète PPTX + SharePoint pour les ressources SkillFlow",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  
  # Générer PPTX uniquement
  python resources_integration.py --pptx-only
  
  # Générer PPTX + exporter ressources
  python resources_integration.py
  
  # Générer + synchroniser avec SharePoint (mode test)
  python resources_integration.py --sync-sharepoint --dry-run
  
  # Synchroniser avec SharePoint (réel)
  python resources_integration.py --sync-sharepoint
  
  # Utiliser un fichier de configuration
  python resources_integration.py --config skillflow_resources.json
        """
    )
    
    parser.add_argument(
        '--config',
        help='Fichier de configuration JSON (optionnel)'
    )
    
    parser.add_argument(
        '--output',
        help='Chemin du fichier PPTX de sortie'
    )
    
    parser.add_argument(
        '--models-path',
        help='Chemin du dossier des modèles LLM'
    )
    
    parser.add_argument(
        '--site-url',
        help='URL du site SharePoint'
    )
    
    parser.add_argument(
        '--sync-sharepoint',
        action='store_true',
        help='Synchroniser les ressources avec SharePoint'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Mode test (pas de modifications réelles)'
    )
    
    parser.add_argument(
        '--pptx-only',
        action='store_true',
        help='Générer seulement le PPTX (pas de SharePoint)'
    )
    
    parser.add_argument(
        '--skip-pptx',
        action='store_true',
        help='Sauter la génération du PPTX'
    )
    
    args = parser.parse_args()
    
    # Créer l'orchestrateur
    integration = SkillFlowResourcesIntegration(args.config)
    
    # Appliquer les arguments de ligne de commande
    if args.output:
        integration.config['pptx_output'] = args.output
    if args.models_path:
        integration.config['models_path'] = args.models_path
    if args.site_url:
        integration.config['site_url'] = args.site_url
    
    integration.config['use_sharepoint'] = args.sync_sharepoint
    integration.config['dry_run'] = args.dry_run
    
    # Exécuter
    results = integration.run(
        skip_pptx=args.skip_pptx,
        skip_sharepoint=args.pptx_only or not args.sync_sharepoint
    )
    
    # Exit code
    sys.exit(0 if results['success'] else 1)


if __name__ == '__main__':
    main()
