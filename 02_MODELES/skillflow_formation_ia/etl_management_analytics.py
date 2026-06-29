import os
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Chemins des répertoires
BASE_DIR = Path(__file__).parent
EXPORT_DIR = BASE_DIR / ".." / ".." / "04_SPFx" / "src" / "shared" / "data" / "bi"

def run_management_etl():
    print(">>> Debut de l'ETL de GESTION (Catalogue, Budget, Demandes) pour Power BI...")
    
    os.makedirs(EXPORT_DIR, exist_ok=True)
    csv_file_path = EXPORT_DIR / "management_analytics_dataset.csv"
    
    # Domaines et Départements pour la simulation
    domaines = ["IT & Cloud", "Management", "Soft Skills", "Data & AI", "Finance", "Marketing"]
    departements = ["DSI", "Ressources Humaines", "Commercial", "Finance", "Production", "Marketing"]
    statuts = ["Approuvee", "Rejetee", "En Attente Manager", "En Attente RH"]
    
    dataset = []
    
    # Simulation de 200 demandes sur les 6 derniers mois
    start_date = datetime.now() - timedelta(days=180)
    
    print(f">>> Simulation de l'extraction des listes SharePoint (Demandes, Budget, Sessions)...")
    
    for i in range(1, 201):
        date_demande = start_date + timedelta(days=random.randint(0, 180))
        domaine = random.choice(domaines)
        departement = random.choice(departements)
        statut = random.choice(statuts)
        
        # Budget simulé par formation (entre 200 et 3000 DT)
        budget_demande = random.randint(20, 300) * 10
        budget_approuve = budget_demande if statut == "Approuvee" else 0
        
        # Temps de validation simulé (1 à 15 jours)
        jours_validation = random.randint(1, 15) if statut in ["Approuvee", "Rejetee"] else None
        
        row = {
            "ID_Demande": f"DEM-{i:03d}",
            "Date_Soumission": date_demande.strftime("%Y-%m-%d"),
            "Departement": departement,
            "Domaine": domaine,
            "Budget_Demande": budget_demande,
            "Budget_Approuve": budget_approuve,
            "Statut_Final": statut,
            "Jours_Validation": jours_validation if jours_validation else ""
        }
        dataset.append(row)
        
    # LOAD (PERSISTANCE)
    fieldnames = ["ID_Demande", "Date_Soumission", "Departement", "Domaine", "Budget_Demande", "Budget_Approuve", "Statut_Final", "Jours_Validation"]
    
    print(f">>> Sauvegarde de {len(dataset)} lignes de gestion dans : {csv_file_path}")
    with open(csv_file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';')
        writer.writeheader()
        for row in dataset:
            writer.writerow(row)
            
    print(">>> ETL MANAGEMENT Termine ! Pipeline pret pour Power BI Desktop.")

if __name__ == "__main__":
    run_management_etl()
