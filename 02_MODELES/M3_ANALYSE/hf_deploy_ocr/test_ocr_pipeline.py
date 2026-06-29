"""
TEST SCRIPT - OCR Pipeline Verification
Teste le pipeline complet OCR: upload → analyse → resultats
"""

import os
import sys
import json
import subprocess
from pathlib import Path

# Add M3_ANALYSE to path
M3_PATH = Path(__file__).parent
sys.path.insert(0, str(M3_PATH))

def test_ocr_pipeline():
    """Test complete OCR pipeline"""
    print("="*70)
    print("🧪 TEST OCR PIPELINE - SKILLFLOW IA")
    print("="*70)
    
    # 1. Verify environment
    print("\n1️⃣  VERIFICATION DE L'ENVIRONNEMENT")
    print("-"*70)
    
    # Check Tesseract
    tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(tesseract_path):
        print(f"✅ Tesseract trouvé: {tesseract_path}")
    else:
        print(f"❌ Tesseract NOT FOUND: {tesseract_path}")
        return False
    
    # Check Poppler
    poppler_path = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\poppler-25.12.0\Library\bin"
    if os.path.exists(poppler_path):
        print(f"✅ Poppler trouvé: {poppler_path}")
    else:
        print(f"❌ Poppler NOT FOUND: {poppler_path}")
    
    # 2. Check test image
    print("\n2️⃣  VERIFICATION DES FICHIERS DE TEST")
    print("-"*70)
    
    test_image = M3_PATH / "test.jpg"
    if not test_image.exists():
        print(f"❌ Image test non trouvée: {test_image}")
        print("   Créez une image test pour continuer")
        return False
    
    print(f"✅ Image test trouvée: {test_image}")
    print(f"   Taille: {test_image.stat().st_size} bytes")
    
    # 3. Test analyzer initialization
    print("\n3️⃣  TESTE INITIALISATION ANALYSEUR")
    print("-"*70)
    
    try:
        from analyseur_intelligent import AnalyseurIntelligent
        print("✅ Import AnalyseurIntelligent successful")
        
        analyzer = AnalyseurIntelligent()
        print("✅ Analyzer initialized successfully")
    except Exception as e:
        print(f"❌ Erreur initialisation: {e}")
        return False
    
    # 4. Test OCR analysis
    print("\n4️⃣  TESTE ANALYSE OCR")
    print("-"*70)
    
    try:
        result = analyzer.analyser(str(test_image))
        print("✅ OCR analysis completed")
        
        # Check result
        if result.get("success"):
            print(f"   ✅ Success: True")
            print(f"   📄 Document type: {result.get('type_document', 'N/A')}")
            print(f"   📝 Informations trouvées:")
            
            infos = result.get("informations", {})
            for key, value in infos.items():
                if value and key != "texte_complet":
                    print(f"      - {key}: {str(value)[:100]}")
            
            # Save result
            output_file = M3_PATH / "ocr_test_result.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"\n   💾 Résultat sauvegardé: {output_file}")
            
            return True
        else:
            print(f"   ❌ Success: False")
            print(f"   ❌ Erreur: {result.get('erreur', 'Unknown')}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur analyse OCR: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_subprocess_call():
    """Test OCR via subprocess (comme le fait l'API)"""
    print("\n\n5️⃣  TESTE APPEL SUBPROCESS (via API)")
    print("="*70)
    
    # Paths
    python_exe = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\venv\Scripts\python.exe"
    script_path = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\M3_ANALYSE\run_ocr_cli.py"
    test_image = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\M3_ANALYSE\test.jpg"
    
    if not os.path.exists(python_exe):
        print(f"❌ Python executable not found: {python_exe}")
        return False
    
    if not os.path.exists(script_path):
        print(f"❌ OCR script not found: {script_path}")
        return False
        
    if not os.path.exists(test_image):
        print(f"❌ Test image not found: {test_image}")
        return False
    
    print(f"✅ All files present")
    print(f"   Python: {python_exe}")
    print(f"   Script: {script_path}")
    print(f"   Image: {test_image}")
    
    # Run subprocess
    print("\n🚀 Lancement subprocess...")
    try:
        result = subprocess.run(
            [python_exe, script_path, test_image],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        print(f"Exit code: {result.returncode}")
        
        if result.returncode == 0:
            print("✅ Subprocess successful")
            
            # Extract JSON
            stdout = result.stdout
            if "---CERTIFICAT_JSON_START---" in stdout:
                json_str = stdout.split("---CERTIFICAT_JSON_START---")[1].split("---CERTIFICAT_JSON_END---")[0].strip()
                data = json.loads(json_str)
                
                print(f"\n✅ JSON parsed successfully")
                print(f"   Document type: {data.get('type_document', 'N/A')}")
                print(f"   Success: {data.get('success', False)}")
                
                if data.get("success"):
                    infos = data.get("informations", {})
                    print(f"\n   Informations found:")
                    for key, value in infos.items():
                        if value and key != "texte_complet":
                            print(f"      - {key}: {str(value)[:100]}")
                
                return True
            else:
                print(f"❌ JSON markers not found in output")
                print(f"STDOUT:\n{stdout[:500]}")
                return False
        else:
            print(f"❌ Subprocess failed")
            print(f"STDERR:\n{result.stderr}")
            print(f"STDOUT:\n{result.stdout}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"⏱️  Subprocess timeout (>30s)")
        return False
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False

if __name__ == "__main__":
    os.chdir(str(M3_PATH))
    
    # Test 1: Direct analyzer
    success1 = test_ocr_pipeline()
    
    # Test 2: Subprocess (API style)
    success2 = test_subprocess_call()
    
    # Summary
    print("\n\n" + "="*70)
    print("📊 TEST SUMMARY")
    print("="*70)
    print(f"Direct Analyzer: {'✅ PASS' if success1 else '❌ FAIL'}")
    print(f"Subprocess Call: {'✅ PASS' if success2 else '❌ FAIL'}")
    
    if success1 and success2:
        print("\n✅ OCR Pipeline is READY for production!")
        sys.exit(0)
    else:
        print("\n❌ OCR Pipeline has issues - see above for details")
        sys.exit(1)
