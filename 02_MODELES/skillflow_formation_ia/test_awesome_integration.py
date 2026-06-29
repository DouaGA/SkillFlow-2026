#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Integration test: Verify Awesome-first generation works end-to-end
"""

import sys
working_dir = r"C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\02_MODELES\skillflow_formation_ia"
sys.path.insert(0, working_dir)

def test_awesome_generator():
    """Test awesome_content_generator module"""
    print("\n=== Testing awesome_content_generator ===")
    try:
        from awesome_content_generator import generer_contenu_depuis_awesome, get_contenu_awesome_first
        
        for sujet in ["python", "javascript", "rust", "blockchain"]:
            content = generer_contenu_depuis_awesome(sujet)
            if content:
                print(f"\n[OK] {sujet.upper()}")
                print(f"  Titre: {content['titre']}")
                print(f"  Chapitres: {len(content['chapitres'])}")
                if content['chapitres']:
                    ch = content['chapitres'][0]
                    if ch.get('sections'):
                        lines = len(ch['sections'][0][1].split('\n'))
                        print(f"  First section lines: {lines}")
            else:
                print(f"[SKIP] {sujet.upper()} - No Awesome data")
        
        return True
    except Exception as e:
        print(f"[FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False


def test_skillflow_v3_integration():
    """Test Skillflow_v3.py get_contenu_par_domaine with Awesome"""
    print("\n=== Testing Skillflow_v3.py Integration ===")
    try:
        from Skillflow_v3 import get_contenu_par_domaine
        
        test_domains = ["python", "coiffure", "boulangerie", "javascript", "rust"]
        
        for domain in test_domains:
            content = get_contenu_par_domaine(domain)
            print(f"\n[DOMAIN] {domain.upper()}")
            print(f"  Title: {content['titre'][:50]}")
            print(f"  Chapters: {len(content.get('chapitres', []))}")
            
            # Check if it's from Awesome (contains "depuis Awesome") or hardcoded
            if "depuis Awesome" in content['titre']:
                print(f"  Source: Awesome Parser (Wikipedia-style)")
            else:
                print(f"  Source: Hardcoded/Generic")
        
        return True
    except Exception as e:
        print(f"[FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False


def test_skillflow_integration():
    """Test skillflow.py integration"""
    print("\n=== Testing skillflow.py Integration ===")
    try:
        from skillflow import detecter_domaine_et_contenu, generer_data_generique
        
        # Test detecter_domaine_et_contenu with Awesome
        for domain in ["python", "javascript"]:
            result = detecter_domaine_et_contenu(domain)
            print(f"\n[detecter_domaine] {domain.upper()}")
            if result:
                print(f"  Found: {str(result)[:80]}...")
            else:
                print(f"  Not found (will use generic fallback)")
        
        # Test generer_data_generique with Awesome
        print("\n[generer_data_generique] python")
        data = generer_data_generique("python", "débutant", 7)
        if data:
            print(f"  Title: {data.get('titre', 'N/A')[:50]}")
            print(f"  Chapters: {len(data.get('chapitres', []))}")
            if "depuis Awesome" in data.get('titre', ''):
                print(f"  Source: Awesome (SUCCESS)")
            else:
                print(f"  Source: Fallback/Generic")
        
        return True
    except Exception as e:
        print(f"[FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n" + "="*60)
    print("SKILLFLOW AWESOME INTEGRATION TEST")
    print("="*60)
    
    results = []
    results.append(("awesome_generator", test_awesome_generator()))
    results.append(("skillflow_v3", test_skillflow_v3_integration()))
    results.append(("skillflow", test_skillflow_integration()))
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"  {name}: {status}")
    
    all_pass = all(r[1] for r in results)
    print(f"\nOverall: {'SUCCESS' if all_pass else 'FAILURE'}")
    sys.exit(0 if all_pass else 1)
