#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ENRICH SHORT SECTIONS — Script batch pour enrichir les sections courtes
Scanne toutes les formations JSON et identifie les sections pauvres.

Usage:
    python scripts/enrich_short_sections.py --scan     # Analyser sans modifier
    python scripts/enrich_short_sections.py --enrich    # Enrichir via Scrapling
    python scripts/enrich_short_sections.py --test      # Test sur 1 fichier
"""

import json
import sys
import os
from pathlib import Path

# Fix Windows console encoding
sys.stdout.reconfigure(encoding='utf-8')

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from scrapling_enricher import enrich_all, enrich_formation, FORMATIONS_DIR, ALL_DOMAINS

# Patterns de contenu générique
GENERIC_PATTERNS = [
    "appliquez les concepts",
    "mettez en pratique",
    "la solution utilise les techniques",
    "les concepts sont complémentaires",
    "dans un mini-projet pratique",
]


def scan_all_formations():
    """Scanne toutes les formations et rapporte les sections pauvres."""
    print("=" * 70)
    print("📊 SCAN DES FORMATIONS — Identification des sections pauvres")
    print("=" * 70)
    
    stats = {
        "total_files": 0,
        "total_sections": 0,
        "short_sections": 0,
        "generic_sections": 0,
        "empty_sections": 0,
        "problems_by_domain": {},
    }
    
    for domain in ALL_DOMAINS:
        domain_path = FORMATIONS_DIR / domain
        if not domain_path.exists():
            continue
        
        domain_problems = []
        
        for filepath in sorted(domain_path.glob("*.json")):
            stats["total_files"] += 1
            
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except Exception as e:
                print(f"  ❌ Erreur lecture {filepath.name}: {e}")
                continue
            
            for chapitre in data.get("chapitres", []):
                for section in chapitre.get("sections", []):
                    stats["total_sections"] += 1
                    contenu = section.get("contenu", "")
                    titre = section.get("titre", "?")
                    
                    # Vérifier contenu vide
                    if not contenu or len(contenu.strip()) < 30:
                        stats["empty_sections"] += 1
                        domain_problems.append({
                            "file": filepath.name,
                            "section": titre,
                            "issue": "EMPTY",
                            "length": len(contenu)
                        })
                        continue
                    
                    # Vérifier contenu générique
                    is_generic = any(p in contenu.lower() for p in GENERIC_PATTERNS)
                    if is_generic:
                        stats["generic_sections"] += 1
                        domain_problems.append({
                            "file": filepath.name,
                            "section": titre,
                            "issue": "GENERIC",
                            "length": len(contenu)
                        })
                        continue
                    
                    # Vérifier contenu trop court (< 4 paragraphes)
                    paragraphs = [p for p in contenu.split('\n\n') if len(p.strip()) > 30]
                    if len(paragraphs) < 2:
                        stats["short_sections"] += 1
                        domain_problems.append({
                            "file": filepath.name,
                            "section": titre,
                            "issue": f"SHORT ({len(paragraphs)} para)",
                            "length": len(contenu)
                        })
        
        if domain_problems:
            stats["problems_by_domain"][domain] = domain_problems
    
    # Afficher le rapport
    print(f"\n📁 Fichiers scannés: {stats['total_files']}")
    print(f"📝 Sections totales: {stats['total_sections']}")
    print(f"❌ Sections vides: {stats['empty_sections']}")
    print(f"⚠️  Sections génériques: {stats['generic_sections']}")
    print(f"📏 Sections trop courtes: {stats['short_sections']}")
    
    total_problems = stats['empty_sections'] + stats['generic_sections'] + stats['short_sections']
    pct = (total_problems / max(stats['total_sections'], 1)) * 100
    print(f"\n🎯 Sections à améliorer: {total_problems}/{stats['total_sections']} ({pct:.1f}%)")
    
    for domain, problems in stats["problems_by_domain"].items():
        print(f"\n📂 {domain.upper()} — {len(problems)} problèmes:")
        for p in problems[:5]:  # Limiter l'affichage
            print(f"  • {p['file']} → {p['section']}: {p['issue']} ({p['length']} chars)")
        if len(problems) > 5:
            print(f"  ... et {len(problems) - 5} autres")
    
    return stats


def main():
    if "--scan" in sys.argv:
        scan_all_formations()
    
    elif "--enrich" in sys.argv:
        print("🚀 Enrichissement de toutes les formations via Scrapling...")
        print("⚠️  Cela peut prendre plusieurs minutes (scraping web)")
        results = enrich_all()
        
        # Rapport final
        print("\n" + "=" * 70)
        print("📊 RÉSULTAT DE L'ENRICHISSEMENT")
        print("=" * 70)
        for r in results:
            icon = "✅" if r["enriched"] > 0 else ("⚠️" if r["status"] == "no_urls" else "❌")
            print(f"  {icon} {r['file']}: {r['enriched']} sections enrichies ({r['status']})")
    
    elif "--test" in sys.argv:
        test_file = FORMATIONS_DIR / "tech" / "formation_docker.json"
        if test_file.exists():
            print(f"🧪 Test (dry run) sur {test_file.name}...")
            result = enrich_formation(str(test_file), dry_run=True)
            print(f"Résultat: {json.dumps(result, indent=2)}")
        else:
            print(f"Fichier test introuvable: {test_file}")
    
    else:
        print("Usage:")
        print("  python scripts/enrich_short_sections.py --scan     # Scanner les sections pauvres")
        print("  python scripts/enrich_short_sections.py --enrich   # Enrichir via Scrapling")
        print("  python scripts/enrich_short_sections.py --test     # Test dry-run")


if __name__ == "__main__":
    main()
