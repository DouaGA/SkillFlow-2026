from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

def add_slide(prs, title, points, subtitle="SkillFlow IA - PFE 2026"):
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    
    # Title
    title_shape = slide.shapes.title
    title_shape.text = title
    
    # Subtitle/Footer style
    left = Inches(0.5)
    top = Inches(0.2)
    width = Inches(9)
    height = Inches(0.5)
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(10)
    p.font.italic = True
    
    # Body
    body_shape = slide.placeholders[1]
    tf = body_shape.text_frame
    tf.word_wrap = True
    for point in points:
        p = tf.add_paragraph()
        p.text = point
        p.level = 0
        if point.startswith("  "):
            p.level = 1
            p.text = point.strip()

prs = Presentation()

# --- PARTIE 1 : INTRODUCTION ---
add_slide(prs, "Soutenance de PFE : SkillFlow IA", ["Plateforme Intelligente de Gestion de la Formation", "Présenté par : [Votre Nom]", "Encadrant : [Nom Encadrant]", "Année Universitaire 2025-2026"])
add_slide(prs, "Sommaire", ["1. Introduction & Contexte", "2. Analyse des Besoins", "3. Méthodologie & Architecture", "4. Réalisation Technique (Sprints 1-4)", "5. Résultats & KPIs", "6. Conclusion & Perspectives"])
add_slide(prs, "Contexte du Projet", ["Entreprise : [Nom Entreprise]", "Secteur : Gestion des Ressources Humaines (GRH)", "Enjeu : Modernisation du suivi de la montée en compétences"])
add_slide(prs, "Problématique", ["Processus de demande de formation lent et manuel", "Difficulté de suivi budgétaire en temps réel", "Manque d'assistance intelligente pour les employés", "Traitement fastidieux des certificats papier"])
add_slide(prs, "Objectifs du Projet", ["Digitaliser 100% du workflow de formation", "Intégrer une Intelligence Artificielle locale (Confidentialité)", "Automatiser l'extraction de données (OCR)", "Fournir un dashboard décisionnel aux RH"])
add_slide(prs, "Analyse de l'Existant", ["Utilisation d'Excel ou outils legacy", "Absence de centralisation", "Perte d'information entre Manager et RH"])
add_slide(prs, "Solution Proposée : SkillFlow IA", ["Portail SPFx intégré à l'écosystème Microsoft 365", "Moteur IA local (TinyLlama) pour l'assistance", "Dashboard Power BI pour le pilotage financier"])

# --- PARTIE 2 : METHODOLOGIE & ARCHITECTURE ---
add_slide(prs, "Méthodologie Agile SCRUM", ["Cycle itératif (4 Sprints de 3 semaines)", "Rôles : Scrum Master, Product Owner, Dev Team", "Outils : Azure DevOps / Jira"])
add_slide(prs, "Product Backlog Global", ["Epic 1 : Gouvernance & Catalogue", "Epic 2 : Budget & Décision", "Epic 3 : Sessions & SkillBot", "Epic 4 : Workflows & OCR"])
add_slide(prs, "Architecture Technique", ["Frontend : React / SPFx / Fluent UI", "Backend : FastAPI (Python) / SharePoint REST API", "IA : TinyLlama (NLP) & Tesseract (OCR)"])
add_slide(prs, "Conception Modulaire", ["Modularité des Webparts", "Services partagés (Shared Services)", "Communication asynchrone avec le serveur IA"])
add_slide(prs, "Gouvernance des Données (RBAC)", ["Rôles : Admin, RH, Manager, Employé, Formateur", "Sécurité basée sur les listes SharePoint", "Respect du RGPD (Données locales)"])
add_slide(prs, "Schéma Conceptuel Global", ["[INSERER DIAGRAMME ARCHITECTURE ICI]", "Interaction entre le Cloud (SP) et le Local (AI Engine)"])

# --- PARTIE 3 : REALISATION SPRINT 1 ---
add_slide(prs, "Sprint 1 : Catalogue & Gouvernance", ["Objectif : Créer le socle de l'application", "Initialisation des listes SharePoint", "Mise en place du système de rôles"])
add_slide(prs, "Workflow : Proposition de formation", ["Manager : Propose une nouvelle thématique", "Admin/RH : Valide et publie dans le Master Catalogue"])
add_slide(prs, "Démo : Interface Administration", ["[VOTRE CAPTURE ECRAN : User Management]", "Gestion des accès et des permissions"])
add_slide(prs, "Démo : Master Catalogue", ["[VOTRE CAPTURE ECRAN : Catalogue Webpart]", "Affichage dynamique des formations disponibles"])

# --- PARTIE 4 : REALISATION SPRINT 2 ---
add_slide(prs, "Sprint 2 : Budget & Décision", ["Objectif : Pilotage financier intelligent", "Allocation budgétaire par département"])
add_slide(prs, "Focus IA : Calcul de Risque", ["Analyse prédictive du dépassement budgétaire", "Aide à la décision pour le Manager"])
add_slide(prs, "Démo : Dashboard de Validation", ["[VOTRE CAPTURE ECRAN : Validation Manager avec Score Risque]", "Interface décisionnelle"])
add_slide(prs, "Diagramme de Séquence : Flux Budgétaire", ["[INSERER DIAGRAMME SEQUENCE SPRINT 2 ICI]"])

# --- PARTIE 5 : REALISATION SPRINT 3 ---
add_slide(prs, "Sprint 3 : Sessions & SkillBot", ["Objectif : Animation et Assistance interactive"])
add_slide(prs, "Portail Formateur", ["Gestion des invitations aux sessions", "Suivi des présences (Feuille d'émargement)"])
add_slide(prs, "Focus IA : SkillBot NLP", ["Moteur TinyLlama local", "Recherche hybride : FAQ + SharePoint + IA"])
add_slide(prs, "Démo : Interaction SkillBot", ["[VOTRE CAPTURE ECRAN : Chatbot en action]", "Exemple de question naturelle sur une formation"])
add_slide(prs, "Démo : Calendrier Formateur", ["[VOTRE CAPTURE ECRAN : Planning du formateur]"])

# --- PARTIE 6 : REALISATION SPRINT 4 ---
add_slide(prs, "Sprint 4 : Workflows & OCR", ["Objectif : Automatisation de la certification", "Workflow de demande à 3 niveaux"])
add_slide(prs, "Extraction OCR (Tesseract)", ["Traitement d'image du certificat PDF/JPG", "Extraction automatique : Titre, Date, Organisme"])
add_slide(prs, "Démonstration : Workflow OCR", ["[VOTRE CAPTURE ECRAN : Interface d'upload et résultat OCR]"])
add_slide(prs, "Portefeuille de Compétences", ["Mise à jour automatique après validation du certificat", "Historique complet du parcours de l'employé"])
add_slide(prs, "Diagramme de Séquence : Workflow OCR", ["[INSERER DIAGRAMME SEQUENCE SPRINT 4 ICI]"])

# --- PARTIE 7 : RESULTATS & KPIS ---
add_slide(prs, "Dashboard Stratégique RH", ["Intégration Power BI", "Vision 360° sur la performance formation"])
add_slide(prs, "KPI 1 : Consommation Budget", ["Optimisation du taux d'utilisation", "Détection précoce des sous-consommations"])
add_slide(prs, "KPI 2 : Rapidité de Validation", ["Réduction du temps de cycle (5j -> 24h)", "Impact de la digitalisation sur l'agilité"])
add_slide(prs, "KPI 3 : Précision OCR & IA", ["Score de confiance moyen (92%)", "Volume de tâches manuelles économisées"])
add_slide(prs, "KPI 4 : Engagement SkillBot", ["Taux d'utilisation par les employés", "Diminution des tickets de support RH"])

# --- CONCLUSION ---
add_slide(prs, "Bilan du Projet", ["Objectifs atteints : 100%", "Respect des contraintes techniques (Full Local)", "Plateforme évolutive et sécurisée"])
add_slide(prs, "Difficultés & Solutions", ["Optimisation de la latence IA (TinyLlama)", "Prétraitement d'image pour l'OCR"])
add_slide(prs, "Perspectives d'Avenir", ["Application Mobile dédiée", "Génération de quiz automatiques via IA", "Connexion avec SAP/Oracle"])
add_slide(prs, "Merci de votre attention", ["Avez-vous des questions ?", "Contact : [Votre Email]"])

prs.save('SkillFlow_IA_Presentation_Detailed.pptx')
