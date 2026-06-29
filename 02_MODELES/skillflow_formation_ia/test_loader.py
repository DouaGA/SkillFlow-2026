"""Quick test for FormationLoader"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from modules.formation_loader import get_formation_loader

fl = get_formation_loader()
print(f"Total: {fl.count()} formations")
print(f"Domaines: {list(fl.lister_domaines().keys())}")

tests = ["python", "docker", "artificial intelligence", "finance", "ux ui", "anglais", "excel"]
for t in tests:
    r = fl.trouver_formation(t)
    if r:
        titre = r.get("sujet", r.get("titre", "?"))
        nb = len(r.get("chapitres", []))
        print(f"  OK '{t}' -> {titre} ({nb} chapitres)")
    else:
        print(f"  MISS '{t}' -> NOT FOUND")
