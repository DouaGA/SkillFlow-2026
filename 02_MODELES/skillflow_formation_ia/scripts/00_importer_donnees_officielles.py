# scripts/00_importer_donnees_officielles.py
import csv
import json
from pathlib import Path

def importer_nsf():
    """Importe la nomenclature NSF (domaines de formation officiels)"""
    nsf_file = Path("data/00_raw/domaines_officiels.csv")
    if not nsf_file.exists():
        print("⚠️ Fichier NSF non trouvé. Téléchargez-le depuis opendata.caissedesdepots.fr")
        return []
    
    domaines = []
    with open(nsf_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            # Adapter les noms de colonnes selon le fichier réel
            code = row.get('Code NSF', row.get('code_nsf', ''))
            libelle = row.get('Libellé', row.get('libelle', ''))
            if code and libelle:
                domaines.append({
                    "code": code,
                    "nom": libelle,
                    "source": "NSF_INSEE"
                })
    print(f"✅ {len(domaines)} domaines NSF importés")
    return domaines

def importer_formations_regionales():
    """Importe les formations de la région Pays de la Loire"""
    reg_file = Path("data/00_raw/formations_paysdelaloire.csv")
    if not reg_file.exists():
        print("⚠️ Fichier régional non trouvé")
        return []
    
    formations = []
    with open(reg_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            # Adapter selon la structure réelle du fichier
            formation = {
                "nom": row.get('libelle_formation', row.get('intitule', '')),
                "domaine": row.get('domaine_formation', row.get('domaine', '')),
                "niveau": row.get('niveau_formation', ''),
                "etablissement": row.get('etablissement', ''),
                "source": "Pays_de_la_Loire"
            }
            if formation["nom"]:
                formations.append(formation)
    print(f"✅ {len(formations)} formations régionales importées")
    return formations

def generer_liste_unifiee():
    """Génère une liste unifiée de domaines pour la génération IA"""
    
    # Récupérer toutes les sources
    domaines_nsf = importer_nsf()
    formations_reg = importer_formations_regionales()
    
    # Fusionner et dédupliquer
    tous_domaines = {}
    
    for d in domaines_nsf:
        nom = d["nom"].strip().lower()
        if nom and nom not in tous_domaines:
            tous_domaines[nom] = {
                "nom": d["nom"],
                "code": d.get("code", ""),
                "source": "NSF"
            }
    
    for f in formations_reg:
        nom = f["nom"].strip().lower()
        if nom and nom not in tous_domaines:
            tous_domaines[nom] = {
                "nom": f["nom"],
                "domaine": f.get("domaine", ""),
                "source": "Region"
            }
    
    # Sauvegarder
    output_file = Path("data/00_raw/domaines_list/domaines_officiels.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(list(tous_domaines.values()), f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Liste unifiée : {len(tous_domaines)} domaines")
    return tous_domaines

if __name__ == "__main__":
    generer_liste_unifiee()