#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
EXTRACTION DES FORMATIONS RÉELLES
Ce script extrait le contenu de tes vraies formations (PPTX, PDF)
pour les utiliser dans l'enrichissement du modèle.
"""

import json
import re
from pathlib import Path
from datetime import datetime

# Configuration
DOSSIER_FORMATIONS = Path("data/00_raw/formations_entreprise")
DOSSIER_SORTIE = Path("data/01_processed")
DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("📥 EXTRACTION DES FORMATIONS RÉELLES")
print("=" * 60)

def extraire_pptx(chemin):
    """Extrait tout le texte d'un fichier PowerPoint"""
    try:
        from pptx import Presentation
        prs = Presentation(str(chemin))
        contenu = []
        
        for i, slide in enumerate(prs.slides, 1):
            contenu.append(f"\n--- SLIDE {i} ---\n")
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    contenu.append(shape.text)
                if hasattr(shape, "table") and shape.table:
                    for row in shape.table.rows:
                        ligne = " | ".join(cell.text for cell in row.cells)
                        contenu.append(ligne)
        
        return "\n".join(contenu)
    except Exception as e:
        print(f"❌ Erreur PPTX {chemin.name}: {e}")
        return ""

def extraire_pdf(chemin):
    """Extrait tout le texte d'un fichier PDF"""
    try:
        import pypdf
        reader = pypdf.PdfReader(str(chemin))
        contenu = []
        
        for i, page in enumerate(reader.pages, 1):
            texte = page.extract_text()
            if texte:
                contenu.append(f"\n--- PAGE {i} ---\n")
                contenu.append(texte)
        
        return "\n".join(contenu)
    except Exception as e:
        print(f"❌ Erreur PDF {chemin.name}: {e}")
        return ""

# Collecter toutes les formations
formations = []
fichiers_trouves = list(DOSSIER_FORMATIONS.glob("*"))
print(f"\n📁 {len(fichiers_trouves)} fichiers trouvés dans {DOSSIER_FORMATIONS}")

for fichier in fichiers_trouves:
    print(f"\n🔍 Traitement de: {fichier.name}")
    
    if fichier.suffix.lower() == ".pptx":
        contenu = extraire_pptx(fichier)
    elif fichier.suffix.lower() == ".pdf":
        contenu = extraire_pdf(fichier)
    else:
        print(f"⏭️  Format ignoré: {fichier.suffix}")
        continue
    
    if contenu and len(contenu) > 500:
        # Déterminer le sujet à partir du nom
        nom_base = fichier.stem.lower()
        sujet = "programmation"
        if "python" in nom_base:
            sujet = "python"
        elif "java" in nom_base:
            sujet = "java"
        elif "react" in nom_base:
            sujet = "react"
        elif "angular" in nom_base:
            sujet = "angular"
        elif "sql" in nom_base:
            sujet = "sql"
        
        formations.append({
            "nom": fichier.name,
            "sujet": sujet,
            "contenu": contenu,
            "longueur": len(contenu),
            "mots": len(contenu.split()),
            "pages": len(contenu) // 2000 + 1
        })
        print(f"✅ SUCCÈS: {len(contenu)} caractères, ~{len(contenu)//2000 + 1} pages")
    else:
        print(f"⚠️  Fichier trop court ou vide: {len(contenu) if contenu else 0} caractères")

# Statistiques
total_pages = sum(f["pages"] for f in formations)
total_mots = sum(f["mots"] for f in formations)

print("\n" + "=" * 60)
print("📊 RÉSUMÉ DE L'EXTRACTION")
print("=" * 60)
print(f"✅ Formations extraites: {len(formations)}")
print(f"📄 Total pages: {total_pages}")
print(f"📝 Total mots: {total_mots:,}")
print(f"📦 Total caractères: {sum(f['longueur'] for f in formations):,}")

# Sauvegarde
fichier_sortie = DOSSIER_SORTIE / "formations_reelles.json"
with open(fichier_sortie, "w", encoding="utf-8") as f:
    json.dump(formations, f, indent=2, ensure_ascii=False)

print(f"\n💾 Sauvegardé dans: {fichier_sortie}")
print("=" * 60)