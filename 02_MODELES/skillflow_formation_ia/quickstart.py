#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
QUICKSTART INTERACTIF - SKILLFLOW ENHANCEMENT
Lance l'interface de menu pour guider l'utilisateur
"""

import os
import subprocess
import sys
from pathlib import Path

class SkillFlowQuickStart:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.scripts_dir = self.project_root / "scripts"
    
    def print_banner(self):
        print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║         🎉 SKILLFLOW PROJECT ENHANCEMENT - QUICKSTART v2.0                ║
║                                                                            ║
║  Transformez vos 70+ formations génériques en contenu RICHE et COMPLET     ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
        """)
    
    def print_menu(self):
        print("""
┌────────────────────────────────────────────────────────────────────────────┐
│ CHOISISSEZ VOTRE PROCHAINE ACTION:                                         │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  1️⃣  DIAGNOSTIC COMPLET                                                   │
│     → Teste tout (dépendances, audio, vocal, formations)                 │
│     ⏱️  Durée: 15 min                                                     │
│                                                                            │
│  2️⃣  TESTER ASSISTANT VOCAL (Vosk + pyttsx3)                             │
│     → Diagnostique microphone, synthèse vocale, reconnaissance           │
│     ⏱️  Durée: 5 min                                                      │
│                                                                            │
│  3️⃣  ENRICHIR 1 FORMATION (MODE TEST)                                    │
│     → Teste enrichissement sur 1 formation avant de lancer sur tous      │
│     ⏱️  Durée: 2-5 min                                                    │
│                                                                            │
│  4️⃣  ENRICHIR FORMATIONS (PROGRESSIF)                                    │
│     → Enrichit 10 formations à la fois (plus safe que tous d'un coup)   │
│     ⏱️  Durée: 30 min par 10 formations                                   │
│                                                                            │
│  5️⃣  ENRICHIR TOUS LES 70+ (BATCH)                                       │
│     → Lance enrichissement complet (peut prendre 2-3h)                   │
│     ⏱️  Durée: 2-3h                                                       │
│                                                                            │
│  6️⃣  VALIDER QUALITÉ DES FORMATIONS                                      │
│     → Génère rapport de validation avec scores                           │
│     ⏱️  Durée: 5-10 min                                                   │
│                                                                            │
│  7️⃣  LANCER STREAMLIT (APP PRINCIPALE)                                   │
│     → Démarre l'interface avec formations enrichies                      │
│     ⏱️  Durée: instantané                                                │
│                                                                            │
│  8️⃣  CONSULTER DOCUMENTATION                                              │
│     → Ouvre les guides d'utilisation                                     │
│                                                                            │
│  0️⃣  QUITTER                                                              │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
        """)
    
    def run_command(self, cmd, description):
        """Lance une commande avec feedback"""
        print(f"\n⏳ Exécution: {description}...")
        print(f"   Commande: {' '.join(cmd)}\n")
        try:
            subprocess.run(cmd, cwd=str(self.project_root), check=False)
        except Exception as e:
            print(f"❌ Erreur: {str(e)}")
    
    def option_1_diagnostic(self):
        """Diagnostic complet"""
        print("\n" + "="*80)
        print("1️⃣  LANCEMENT DU DIAGNOSTIC COMPLET")
        print("="*80)
        
        self.run_command(
            [sys.executable, str(self.scripts_dir / "test_voice_assistant.py"), "--full"],
            "Diagnostic assistant vocal (full)"
        )
        
        self.run_command(
            [sys.executable, str(self.scripts_dir / "validate_formations.py")],
            "Validation formations"
        )
    
    def option_2_voice_test(self):
        """Test assistant vocal"""
        print("\n" + "="*80)
        print("2️⃣  TEST ASSISTANT VOCAL")
        print("="*80)
        
        self.run_command(
            [sys.executable, str(self.scripts_dir / "test_voice_assistant.py"), "--full"],
            "Diagnostic assistant vocal"
        )
    
    def option_3_test_enrich(self):
        """Test enrichissement (1 formation)"""
        print("\n" + "="*80)
        print("3️⃣  TEST ENRICHISSEMENT (1 FORMATION)")
        print("="*80)
        
        self.run_command(
            [sys.executable, str(self.scripts_dir / "enrich_formations_v2.py"), "--test"],
            "Enrichissement mode test"
        )
    
    def option_4_progressive_enrich(self):
        """Enrichissement progressif"""
        print("\n" + "="*80)
        print("4️⃣  ENRICHISSEMENT PROGRESSIF (10 À LA FOIS)")
        print("="*80)
        
        limite = input("\nNombre de formations à enrichir (défaut 10): ").strip()
        limite = limite if limite else "10"
        
        self.run_command(
            [sys.executable, str(self.scripts_dir / "enrich_formations_v2.py"), 
             "--limite", limite],
            f"Enrichissement de {limite} formations"
        )
    
    def option_5_batch_enrich(self):
        """Enrichissement tous"""
        print("\n" + "="*80)
        print("5️⃣  ENRICHISSEMENT COMPLET (TOUS LES 70+)")
        print("="*80)
        
        confirm = input("\n⚠️  Cela peut prendre 2-3h. Continuer? [y/N]: ").lower()
        if confirm == 'y':
            self.run_command(
                [sys.executable, str(self.scripts_dir / "enrich_formations_v2.py")],
                "Enrichissement batch complet"
            )
        else:
            print("Annulé.")
    
    def option_6_validate(self):
        """Validation"""
        print("\n" + "="*80)
        print("6️⃣  VALIDATION DES FORMATIONS")
        print("="*80)
        
        self.run_command(
            [sys.executable, str(self.scripts_dir / "validate_formations.py")],
            "Validation des formations"
        )
    
    def option_7_streamlit(self):
        """Lancer Streamlit"""
        print("\n" + "="*80)
        print("7️⃣  LANCEMENT STREAMLIT")
        print("="*80)
        
        self.run_command(
            [sys.executable, "-m", "streamlit", "run", "skillflow.py"],
            "Application Streamlit"
        )
    
    def option_8_docs(self):
        """Documentation"""
        print("\n" + "="*80)
        print("8️⃣  DOCUMENTATION")
        print("="*80)
        
        print("""
Fichiers documentation disponibles:

1. 📘 COMMENCE_ICI_FR.md
   → Guide français simplifié (à lire d'abord!)
   
2. 📗 GUIDE_AMELIORATION_COMPLET.md
   → Tutoriel détaillé avec exemples
   
3. 📕 RAPPORT_MISE_EN_PLACE.md
   → Rapport technique complet

Ouvrir un fichier [1-3]:
        """)
        
        choice = input("Choix (1-3): ").strip()
        files = {
            "1": "COMMENCE_ICI_FR.md",
            "2": "GUIDE_AMELIORATION_COMPLET.md",
            "3": "RAPPORT_MISE_EN_PLACE.md",
        }
        
        if choice in files:
            filepath = self.project_root / files[choice]
            if os.name == 'nt':  # Windows
                os.startfile(filepath)
            elif os.name == 'posix':  # Linux/macOS
                subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', str(filepath)])
    
    def run(self):
        """Boucle principale"""
        while True:
            self.print_banner()
            self.print_menu()
            
            choice = input("\nVotre choix [0-8]: ").strip()
            
            if choice == "1":
                self.option_1_diagnostic()
            elif choice == "2":
                self.option_2_voice_test()
            elif choice == "3":
                self.option_3_test_enrich()
            elif choice == "4":
                self.option_4_progressive_enrich()
            elif choice == "5":
                self.option_5_batch_enrich()
            elif choice == "6":
                self.option_6_validate()
            elif choice == "7":
                self.option_7_streamlit()
            elif choice == "8":
                self.option_8_docs()
            elif choice == "0":
                print("\n👋 Au revoir!")
                break
            else:
                print("❌ Choix invalide.")
            
            input("\n\nAppuyez sur ENTRÉE pour continuer...")

if __name__ == "__main__":
    quickstart = SkillFlowQuickStart()
    quickstart.run()
