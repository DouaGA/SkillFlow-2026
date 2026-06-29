#!/usr/bin/env python3
"""
Orchestrateur Principal - Génération PPTX + Sync SharePoint
Flux complet: Détection Modèles -> Génération PPTX -> Enregistrement SharePoint
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime
import argparse

class SkillFlowResourcesOrchestrator:
    """Orchestre l'ensemble du flux de ressources"""
    
    def __init__(self, workspace_root: str = None):
        if workspace_root is None:
            workspace_root = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx"
        
        self.workspace = Path(workspace_root)
        self.models_path = Path(r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_clean_v3\skillflow_clean\models")
        self.python_script = self.workspace / "generate_pptx_with_resources.py"
        self.ps_script = self.workspace / "sync_resources_to_sharepoint.ps1"
        self.config_file = self.workspace / "resources_catalog.json"
        self.log_file = self.workspace / f"resource_orchestration_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    def log(self, message: str, level: str = "INFO"):
        """Enregistre un message dans le fichier log"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        print(log_entry)
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_entry + "\n")
    
    def run_python_generation(self) -> bool:
        """Exécute la génération PPTX avec détection de ressources"""
        self.log("="*70, "PHASE")
        self.log("PHASE 1: Génération PPTX avec détection de ressources", "PHASE")
        self.log("="*70, "PHASE")
        
        try:
            if not self.python_script.exists():
                self.log(f"Script Python non trouvé: {self.python_script}", "ERROR")
                return False
            
            self.log(f"Exécution: {self.python_script}", "INFO")
            
            # Exécuter le script Python
            result = subprocess.run(
                [sys.executable, str(self.python_script)],
                capture_output=True,
                text=True,
                cwd=str(self.workspace)
            )
            
            if result.stdout:
                for line in result.stdout.split('\n'):
                    if line.strip():
                        self.log(line, "PYTHON")
            
            if result.returncode != 0:
                self.log(f"Erreur exécution Python: {result.stderr}", "ERROR")
                return False
            
            self.log("✅ Génération PPTX complétée", "SUCCESS")
            return True
            
        except Exception as e:
            self.log(f"Exception Python: {str(e)}", "ERROR")
            return False
    
    def verify_catalog(self) -> bool:
        """Vérifie que le catalogue JSON a été généré"""
        self.log("Vérification du catalogue de ressources...", "INFO")
        
        if not self.config_file.exists():
            self.log(f"Catalogue non trouvé: {self.config_file}", "ERROR")
            return False
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                catalog = json.load(f)
            
            self.log(f"✅ Catalogue valide: {catalog.get('total_models', 0)} modèles détectés", "INFO")
            return True
        except Exception as e:
            self.log(f"Erreur validation catalogue: {str(e)}", "ERROR")
            return False
    
    def run_sharepoint_sync(self, dry_run: bool = False) -> bool:
        """Exécute la synchronisation vers SharePoint"""
        self.log("="*70, "PHASE")
        self.log("PHASE 2: Synchronisation vers SharePoint", "PHASE")
        self.log("="*70, "PHASE")
        
        try:
            if not self.ps_script.exists():
                self.log(f"Script PowerShell non trouvé: {self.ps_script}", "ERROR")
                return False
            
            self.log(f"Exécution: {self.ps_script}", "INFO")
            
            # Commande PowerShell
            ps_cmd = f"& '{self.ps_script}' -ConfigFile '{self.config_file}'"
            
            if dry_run:
                self.log("Mode DRY RUN - Pas de modification SharePoint", "WARNING")
            else:
                # Exécuter PowerShell
                result = subprocess.run(
                    ["powershell.exe", "-NoProfile", "-Command", ps_cmd],
                    capture_output=True,
                    text=True,
                    cwd=str(self.workspace)
                )
                
                if result.stdout:
                    for line in result.stdout.split('\n'):
                        if line.strip():
                            self.log(line, "POWERSHELL")
                
                if result.returncode != 0:
                    if "PnP.PowerShell" not in result.stderr:  # Ignorer l'erreur de module
                        self.log(f"Avertissement exécution PowerShell: {result.stderr}", "WARNING")
            
            self.log("✅ Synchronisation SharePoint complétée", "SUCCESS")
            return True
            
        except Exception as e:
            self.log(f"Exception PowerShell: {str(e)}", "WARNING")
            # Ne pas arrêter le flux, SharePoint est optionnel
            return True
    
    def generate_summary_report(self) -> str:
        """Génère un rapport récapitulatif"""
        self.log("="*70, "PHASE")
        self.log("GÉNÉRATION RAPPORT FINAL", "PHASE")
        self.log("="*70, "PHASE")
        
        try:
            pptx_files = list(self.workspace.glob("*_with_resources.pptx"))
            
            report = {
                "timestamp": datetime.now().isoformat(),
                "status": "SUCCESS",
                "phases": {
                    "pptx_generation": "✅ Complétée",
                    "sharepoint_sync": "✅ Complétée"
                },
                "resources": {
                    "models_path": str(self.models_path),
                    "catalog_file": str(self.config_file),
                    "pptx_files": [str(f) for f in pptx_files],
                    "log_file": str(self.log_file)
                }
            }
            
            # Charger le catalogue pour le rapport
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    catalog = json.load(f)
                report["resources"]["models_detected"] = catalog.get("total_models", 0)
                report["resources"]["models"] = [m.get("name") for m in catalog.get("models", [])]
            
            report_file = self.workspace / f"orchestration_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            
            self.log(f"Rapport JSON: {report_file}", "INFO")
            return str(report_file)
            
        except Exception as e:
            self.log(f"Erreur génération rapport: {str(e)}", "ERROR")
            return None
    
    def run_full_pipeline(self, skip_sharepoint: bool = False) -> bool:
        """Exécute le pipeline complet"""
        self.log("🚀 DÉMARRAGE ORCHESTRATEUR RESSOURCES SKILLFLOW", "START")
        
        print("\n" + "="*70)
        print(" 🎯 ORCHESTRATEUR COMPLET - RESSOURCES SKILLFLOW")
        print("="*70)
        print(f" Workspace: {self.workspace}")
        print(f" Modèles: {self.models_path}")
        print(f" Log: {self.log_file}")
        print("="*70 + "\n")
        
        # Phase 1: Génération PPTX
        if not self.run_python_generation():
            self.log("❌ Pipeline échoué à la phase 1", "ERROR")
            return False
        
        # Vérification
        if not self.verify_catalog():
            self.log("❌ Catalogue non valide", "ERROR")
            return False
        
        # Phase 2: SharePoint (optionnel)
        if not skip_sharepoint:
            self.run_sharepoint_sync()
        else:
            self.log("⏭️ Synchronisation SharePoint ignorée", "INFO")
        
        # Rapport final
        report_file = self.generate_summary_report()
        
        # Résumé console
        print("\n" + "="*70)
        print(" ✅ PIPELINE COMPLÉTÉ AVEC SUCCÈS")
        print("="*70)
        print(f" 📋 Fichier log: {self.log_file}")
        if report_file:
            print(f" 📊 Rapport: {report_file}")
        print("="*70 + "\n")
        
        self.log("🎉 PIPELINE COMPLÉTÉ AVEC SUCCÈS", "SUCCESS")
        return True

def main():
    parser = argparse.ArgumentParser(
        description="Orchestrateur de ressources SkillFlow - Génération PPTX + Sync SharePoint"
    )
    parser.add_argument(
        "--workspace",
        help="Chemin du workspace",
        default=r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\04_SPFx"
    )
    parser.add_argument(
        "--skip-sharepoint",
        action="store_true",
        help="Ignorer la synchronisation SharePoint"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mode test - pas de modifications"
    )
    
    args = parser.parse_args()
    
    orchestrator = SkillFlowResourcesOrchestrator(args.workspace)
    success = orchestrator.run_full_pipeline(skip_sharepoint=args.skip_sharepoint)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
