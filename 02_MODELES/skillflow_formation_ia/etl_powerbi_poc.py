import os
import json
import csv
from pathlib import Path

# Chemins des répertoires
BASE_DIR = Path(__file__).parent
JSON_DATA_DIR = BASE_DIR / "data" / "dataset_skillflow" / "formations_json"
EXPORT_DIR = BASE_DIR / "export_bi"

def run_etl_poc():
    print(">>> Debut de l'ETL (Extraction, Transformation, Load) pour Power BI...")
    
    # 1. Création du dossier d'export s'il n'existe pas
    os.makedirs(EXPORT_DIR, exist_ok=True)
    csv_file_path = EXPORT_DIR / "formations_powerbi_dataset.csv"
    
    # Liste pour stocker toutes nos données transformées
    dataset_formations = []
    
    # 2. EXTRACTION : Parcourir tous les sous-dossiers et fichiers JSON
    print(f">>> Lecture des donnees depuis : {JSON_DATA_DIR}")
    for root, dirs, files in os.walk(JSON_DATA_DIR):
        for file in files:
            if file.endswith('.json'):
                file_path = os.path.join(root, file)
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    try:
                        data = json.load(f)
                        
                        # 3. TRANSFORMATION : Nettoyage et aplatissement (Flatten) pour Power BI
                        titre = data.get('titre', 'Sans Titre')
                        domaine = data.get('domaine', 'Non spécifié')
                        niveau = data.get('niveau', 'Débutant')
                        duree = data.get('duree_estimee_heures', 0)
                        
                        # Agréger le nombre de chapitres
                        chapitres = data.get('chapitres', [])
                        nb_chapitres = len(chapitres)
                        
                        # Agréger le nombre de questions de quiz
                        quiz = data.get('quiz', [])
                        nb_questions_quiz = len(quiz)
                        
                        # On prépare la ligne (le "Fait")
                        formation_row = {
                            "Fichier_Source": file,
                            "Titre_Formation": titre,
                            "Domaine": domaine,
                            "Niveau": niveau,
                            "Duree_Heures": duree,
                            "Nombre_Chapitres": nb_chapitres,
                            "Nombre_Questions_Quiz": nb_questions_quiz
                        }
                        
                        dataset_formations.append(formation_row)
                        
                    except json.JSONDecodeError:
                        print(f"[!] Erreur de lecture sur le fichier : {file}")
                        
    # 4. LOAD (PERSISTANCE) : Écriture dans le fichier CSV pour Power BI
    if dataset_formations:
        fieldnames = ["Fichier_Source", "Titre_Formation", "Domaine", "Niveau", "Duree_Heures", "Nombre_Chapitres", "Nombre_Questions_Quiz"]
        
        print(f">>> Sauvegarde de {len(dataset_formations)} formations dans : {csv_file_path}")
        with open(csv_file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=';') # Séparateur Point-virgule idéal pour Excel/PowerBI FR
            
            writer.writeheader()
            for row in dataset_formations:
                writer.writerow(row)
                
        print(">>> ETL Termine avec succes ! Le fichier est pret a etre importe dans Power BI.")
    else:
        print("[!] Aucune donnee trouvee.")

if __name__ == "__main__":
    run_etl_poc()
