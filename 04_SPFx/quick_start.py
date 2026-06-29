#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de demarrage rapide - Ressources PPTX + SharePoint
Usage simple pour generer et synchroniser les ressources
"""

import sys
import subprocess
import os
from pathlib import Path
import argparse
from datetime import datetime

class QuickStart:
    """Lanceur rapide des tâches de ressources"""
    
    def __init__(self):
        self.workspace = Path(r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx")
        self.pptx_script = self.workspace / "generate_pptx_with_resources.py"
        self.ps_script = self.workspace / "sync_resources_to_sharepoint.ps1"
        
    def print_menu(self):
        """Affiche le menu principal"""
        print("\n" + "="*70)
        print("[>] RESSOURCES SKILLFLOW - Menu Principal".center(70))
        print("="*70)
        print("\n  1️⃣  Générer PPTX avec slide Ressources")
        print("  2️⃣  Synchroniser vers SharePoint")
        print("  3️⃣  Flux complet (PPTX + SharePoint)")
        print("  4️⃣  Afficher le catalogue JSON")
        print("  5️⃣  Voir le dernier rapport")
        print("  0️⃣  Quitter\n")
    
    def generate_pptx(self):
        """Génère le PPTX avec ressources"""
        print("\n[#] Generation PPTX...\n")
        
        try:
            result = subprocess.run(
                [sys.executable, str(self.pptx_script)],
                cwd=str(self.workspace),
                capture_output=True,
                text=True
            )
            
            print(result.stdout)
            
            if result.returncode != 0:
                print(f"❌ Erreur: {result.stderr}")
                return False
            
            return True
        except Exception as e:
            print(f"❌ Erreur d'exécution: {e}")
            return False
    
    def sync_sharepoint(self, site_url: str = None, list_name: str = "Ressources"):
        """Synchronise vers SharePoint"""
        print("\n☁️  Synchronisation SharePoint...\n")
        
        if not site_url:
            print("⚠️ Veuillez fournir l'URL du site SharePoint")
            site_url = input("URL du site (défaut: https://yml6.sharepoint.com/sites/SkillFlow): ").strip()
            if not site_url:
                site_url = "https://yml6.sharepoint.com/sites/SkillFlow"
        
        try:
            # PowerShell est requis pour SharePoint
            print("⚠️ Cette commande nécessite PowerShell sur Windows\n")
            
            ps_command = f"""
            . '{self.ps_script}'
            Main -SharePointSiteUrl '{site_url}' -ListName '{list_name}'
            """
            
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_command],
                capture_output=True,
                text=True
            )
            
            print(result.stdout)
            
            if result.returncode != 0:
                print(f"❌ Erreur: {result.stderr}")
                return False
            
            return True
        except Exception as e:
            print(f"❌ Erreur d'exécution: {e}")
            return False
    
    def show_catalog(self):
        """Affiche le catalogue JSON"""
        catalog_path = self.workspace / "resources_catalog.json"
        
        if not catalog_path.exists():
            print("\n[ERROR] Catalogue non trouve. Generez d'abord le PPTX.")
            return
        
        try:
            import json
            with open(catalog_path, 'r', encoding='utf-8') as f:
                catalog = json.load(f)
            
            print("\n" + "="*70)
            print("[LIST] CATALOGUE RESSOURCES".center(70))
            print("="*70)
            print(f"\nGénéré le: {catalog['timestamp']}")
            print(f"Modèles détectés: {catalog['total_models']}\n")
            
            for model in catalog['models']:
                print(f"📦 {model['name']}")
                print(f"   • Type: {model['type']}")
                print(f"   • Framework: {model.get('framework', 'N/A')}")
                print(f"   • Taille: {model['size']}")
                print(f"   • Fichiers: {model['files_count']}")
                print(f"   • Créé: {model['created']}\n")
            
            print("="*70)
        except Exception as e:
            print(f"[ERROR] Erreur lecture catalogue: {e}")
    
    def show_latest_report(self):
        """Affiche le dernier rapport de synchronisation"""
        reports = sorted(self.workspace.glob("sync_report_*.txt"), reverse=True)
        
        if not reports:
            print("\n[ERROR] Aucun rapport trouve. Executez d'abord une synchronisation.")
            return
        
        latest = reports[0]
        
        print(f"\n[FILE] Dernier rapport: {latest.name}\n")
        print("="*70)
        
        try:
            with open(latest, 'r', encoding='utf-8') as f:
                print(f.read())
            print("="*70)
        except Exception as e:
            print(f"[ERROR] Erreur lecture rapport: {e}")
    
    def full_workflow(self, site_url: str = None):
        """Exécute le flux complet"""
        print("\n🔄 Flux complet: PPTX + SharePoint\n")
        
        # Étape 1: Générer PPTX
        print("[*] Etape 1/2: Generation PPTX...")
        if not self.generate_pptx():
            print("[ERROR] La generation PPTX a echoue. Arret.")
            return
        
        # Étape 2: Synchroniser SharePoint
        print("\n[*] Etape 2/2: Synchronisation SharePoint...")
        if not self.sync_sharepoint(site_url):
            print("⚠️ La synchronisation SharePoint a échoué (optionnel)")
        
        print("\n[OK] Flux complet termine!\n")
    
    def interactive_menu(self):
        """Menu interactif"""
        while True:
            self.print_menu()
            choice = input("  Choisissez une option (0-5): ").strip()
            
            if choice == "1":
                self.generate_pptx()
            elif choice == "2":
                self.sync_sharepoint()
            elif choice == "3":
                site_url = input("\n  URL SharePoint (laisser vide pour ignorer): ").strip() or None
                self.full_workflow(site_url)
            elif choice == "4":
                self.show_catalog()
            elif choice == "5":
                self.show_latest_report()
            elif choice == "0":
                print("\n👋 À bientôt!\n")
                break
            else:
                print("\n[ERROR] Option invalide")
            
            input("\n[Appuyez sur Entrée pour continuer...]")

def main():
    """Point d'entrée principal"""
    parser = argparse.ArgumentParser(
        description="Gestionnaire de ressources SkillFlow PPTX + SharePoint"
    )
    parser.add_argument("--pptx", action="store_true", help="Générer PPTX uniquement")
    parser.add_argument("--sync", action="store_true", help="Synchroniser SharePoint uniquement")
    parser.add_argument("--full", action="store_true", help="Flux complet (PPTX + Sync)")
    parser.add_argument("--catalog", action="store_true", help="Afficher le catalogue")
    parser.add_argument("--url", type=str, default="https://yml6.sharepoint.com/sites/SkillFlow", help="URL du site SharePoint")
    
    args = parser.parse_args()
    
    quickstart = QuickStart()
    
    # Mode commande
    if args.pptx:
        quickstart.generate_pptx()
    elif args.sync:
        quickstart.sync_sharepoint(args.url)
    elif args.full:
        quickstart.full_workflow(args.url)
    elif args.catalog:
        quickstart.show_catalog()
    else:
        # Mode interactif
        quickstart.interactive_menu()

if __name__ == "__main__":
    main()
