#!/usr/bin/env python3
"""
Génère une liste exhaustive de domaines de formation
basée sur les classifications ONISEP et les métiers existants.
100% local - aucune donnée externe requise.
"""

import json
from pathlib import Path

def generer_liste_domaines():
    """Génère la liste complète des domaines par famille"""
    
    # Structure complète basée sur les familles professionnelles
    domaines = {
        "techniques": {
            "description": "Informatique, ingénierie, technologies",
            "sous_domaines": [
                "Python", "JavaScript", "Java", "C++", "PHP", "Ruby",
                "Développement web", "Développement mobile", "Développement desktop",
                "Intelligence artificielle", "Machine Learning", "Deep Learning",
                "Data Science", "Big Data", "Data Engineering",
                "Cybersécurité", "Réseaux informatiques", "Cloud computing",
                "DevOps", "Administration systèmes", "Bases de données",
                "Blockchain", "IoT", "Robotique",
                "Génie civil", "Génie mécanique", "Génie électrique",
                "Aéronautique", "Automobile", "Matériaux",
                "Énergies renouvelables", "Thermique", "Mécatronique"
            ]
        },
        "gestion": {
            "description": "Commerce, marketing, finance, RH, management",
            "sous_domaines": [
                "Marketing digital", "Marketing stratégique", "Marketing produit",
                "E-commerce", "Commerce international", "Vente et négociation",
                "Comptabilité", "Finance d'entreprise", "Contrôle de gestion",
                "Audit", "Fiscalité", "Trésorerie",
                "Ressources humaines", "Recrutement", "Formation professionnelle",
                "Gestion de projet", "Management d'équipe", "Leadership",
                "Entrepreneuriat", "Création d'entreprise", "Business développement",
                "Logistique", "Supply chain", "Achats",
                "Assurance", "Banque", "Immobilier"
            ]
        },
        "creatif": {
            "description": "Arts, design, culture, création",
            "sous_domaines": [
                "Design graphique", "Design UX/UI", "Design produit",
                "Illustration", "Infographie", "Animation 3D",
                "Photographie", "Vidéo", "Montage",
                "Cinéma", "Réalisation", "Écriture scénario",
                "Théâtre", "Art dramatique", "Mise en scène",
                "Musique", "Composition", "Instruments",
                "Architecture", "Architecture d'intérieur", "Urbanisme",
                "Médiation culturelle", "Gestion du patrimoine", "Muséologie",
                "Mode", "Stylisme", "Textile"
            ]
        },
        "sante": {
            "description": "Médical, paramédical, bien-être",
            "sous_domaines": [
                "Médecine générale", "Médecine spécialisée", "Chirurgie",
                "Soins infirmiers", "Aide-soignant", "Ambulancier",
                "Pharmacie", "Préparation médicaments", "Biologie médicale",
                "Kinésithérapie", "Ergothérapie", "Ostéopathie",
                "Nutrition", "Diététique", "Sciences alimentaires",
                "Psychologie", "Psychiatrie", "Psychothérapie",
                "Santé publique", "Épidémiologie", "Prévention",
                "Médical esthétique", "Cosmétologie"
            ]
        },
        "langues": {
            "description": "Langues étrangères, traduction, communication",
            "sous_domaines": [
                "Anglais professionnel", "Anglais technique", "TOEIC",
                "Arabe", "Arabe littéraire", "Arabe dialectal",
                "Espagnol", "Allemand", "Italien", "Portugais", "Chinois",
                "Français langue étrangère (FLE)", "Français professionnel",
                "Traduction", "Interprétariat", "Localisation",
                "Lettres modernes", "Littérature", "Écriture créative",
                "Journalisme", "Communication d'entreprise", "Relations presse"
            ]
        },
        "social": {
            "description": "Travail social, éducation, accompagnement",
            "sous_domaines": [
                "Travail social", "Assistant de service social", "Éducateur spécialisé",
                "Animation sociale", "Médiation familiale", "Insertion professionnelle",
                "Petite enfance", "Aide à la personne", "Accompagnement handicap",
                "Pédagogie", "Enseignement", "Formation pour adultes",
                "Psychomotricité", "Art-thérapie", "Médiation animale"
            ]
        },
        "metiers_manuels": {
            "description": "Artisanat, métiers techniques, production",
            "sous_domaines": [
                "Boulangerie", "Pâtisserie", "Chocolaterie", "Cuisine",
                "Électricité", "Plomberie", "Chauffage", "Climatisation",
                "Menuiserie", "Ébénisterie", "Agencement",
                "Mécanique auto", "Mécanique poids lourds", "Motos",
                "Coiffure", "Esthétique", "Onglerie", "Maquillage",
                "Soudure", "Chaudronnerie", "Métallerie",
                "Agriculture", "Viticulture", "Élevage", "Jardinage"
            ]
        },
        "tourisme": {
            "description": "Tourisme, hôtellerie, restauration, événementiel",
            "sous_domaines": [
                "Management hôtelier", "Réception", "Gouvernante",
                "Restauration", "Service en salle", "Management restauration",
                "Tourisme durable", "Guide touristique", "Voyagiste",
                "Événementiel", "Organisation de salons", "Wedding planner",
                "Cuisine", "Pâtisserie de restaurant", "Sommelier"
            ]
        },
        "droit": {
            "description": "Droit, justice, administration",
            "sous_domaines": [
                "Droit des affaires", "Droit social", "Droit fiscal",
                "Droit pénal", "Droit civil", "Droit de la famille",
                "Droit international", "Droit européen",
                "Droit public", "Droit administratif",
                "Droit immobilier", "Droit de la construction",
                "Droit numérique", "RGPD", "Propriété intellectuelle",
                "Administration publique", "Collectivités territoriales"
            ]
        },
        "environnement": {
            "description": "Environnement, développement durable, agriculture",
            "sous_domaines": [
                "Écologie", "Biodiversité", "Conservation",
                "Gestion des déchets", "Recyclage", "Économie circulaire",
                "Énergies renouvelables", "Solaire", "Éolien", "Hydrogène",
                "Développement durable", "RSE", "Bilan carbone",
                "Agronomie", "Agriculture biologique", "Permaculture",
                "Gestion de l'eau", "Traitement des eaux"
            ]
        }
    }
    
    # Sauvegarder
    output_dir = Path("data/00_raw/domaines_list")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Version complète
    with open(output_dir / "domaines_complets.json", 'w', encoding='utf-8') as f:
        json.dump(domaines, f, ensure_ascii=False, indent=2)
    
    # Version plate (tous les domaines dans une liste)
    tous_domaines = []
    for famille, data in domaines.items():
        for domaine in data["sous_domaines"]:
            tous_domaines.append({
                "nom": domaine,
                "famille": famille,
                "description": data["description"]
            })
    
    with open(output_dir / "domaines_plats.json", 'w', encoding='utf-8') as f:
        json.dump(tous_domaines, f, ensure_ascii=False, indent=2)
    
    # Compter
    total = sum(len(data["sous_domaines"]) for data in domaines.values())
    print(f"✅ {total} domaines générés")
    print(f"   Répartition par famille :")
    for famille, data in domaines.items():
        print(f"   - {famille} : {len(data['sous_domaines'])} domaines")
    
    return domaines

if __name__ == "__main__":
    generer_liste_domaines()