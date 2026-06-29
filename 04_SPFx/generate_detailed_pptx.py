from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

def add_detailed_slide(prs, title, sections, notes=""):
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    
    # Title
    title_shape = slide.shapes.title
    title_shape.text = title
    
    # Body
    body_shape = slide.placeholders[1]
    tf = body_shape.text_frame
    tf.word_wrap = True
    
    for section_title, points in sections.items():
        p = tf.add_paragraph()
        p.text = section_title
        p.font.bold = True
        p.font.size = Pt(18)
        
        for point in points:
            sp = tf.add_paragraph()
            sp.text = f"• {point}"
            sp.level = 1
            sp.font.size = Pt(14)
            
    # Add Speaker Notes
    if notes:
        slide.notes_slide.notes_text_frame.text = notes

prs = Presentation()

# --- SLIDE 1 : TITRE ---
add_detailed_slide(prs, "SkillFlow IA : L'Intelligence Artificielle au service de la Formation", 
    {"Projet de Fin d'Études": ["Développement d'une plateforme SaaS intelligente", "Automatisation des processus RH et pédagogiques", "Innovation : IA Locale & OCR temps réel"],
     "Présenté par": ["Votre Nom & Prénom", "Spécialité : [Votre Spécialité]"]},
    "Introduction : Présentez le projet comme une réponse directe aux lenteurs administratives actuelles.")

# --- SLIDE 5 : OBJECTIFS (DETAILLÉ) ---
add_detailed_slide(prs, "Objectifs Stratégiques et Opérationnels", 
    {"Transformation Digitale": ["Migration des processus manuels vers un workflow 100% cloud", "Centralisation des données de formation sur SharePoint Online"],
     "Innovation Technologique": ["Intégration d'un LLM local (TinyLlama) pour la confidentialité", "Reconnaissance optique (OCR) pour la validation automatique"],
     "Pilotage & Performance": ["Aide à la décision via des indicateurs de risque IA", "Reporting stratégique via Power BI pour le suivi du ROI"]},
    "Détaillez ici que le projet n'est pas qu'une application, mais un écosystème intelligent.")

# --- SLIDE 10 : ARCHITECTURE (DETAILLÉ) ---
add_detailed_slide(prs, "Architecture Technique & Stack Technologique", 
    {"Frontend (Interface)": ["React.js & SPFx (SharePoint Framework)", "Fluent UI pour une expérience utilisateur Microsoft native"],
     "Backend & IA (Moteur)": ["FastAPI en Python pour la rapidité d'exécution", "TinyLlama (4bit quantization) pour l'inférence locale", "Tesseract Engine pour le traitement OCR"],
     "Stockage & Sécurité": ["SharePoint REST API pour la persistance des données", "Authentification Azure AD (Entra ID) intégrée"]},
    "Expliquez le choix du 'Full Local IA' : sécurité absolue des données de l'entreprise.")

# --- SLIDE 22 : SKILLBOT (FOCUS TECHNIQUE) ---
add_detailed_slide(prs, "Focus : Assistant Virtuel SkillBot (NLP)", 
    {"Architecture du Chatbot": ["Interface conversationnelle asynchrone (WebSockets)", "Logique de recherche hybride (FAQ locale + SharePoint)"],
     "Intelligence Artificielle": ["Traitement du Langage Naturel (NLP) via TinyLlama", "Génération de modules d'apprentissage personnalisés en JSON"],
     "Avantages Métier": ["Réduction des sollicitations directes du support RH", "Accès à l'information 24h/24 pour les employés"]},
    "C'est le moment de montrer votre expertise en IA et en intégration Python/React.")

# --- SLIDE 27 : OCR (FOCUS TECHNIQUE) ---
add_detailed_slide(prs, "Focus : Extraction Automatique par OCR", 
    {"Le Défi Technique": ["Traitement de documents variés (PDF, JPG, PNG)", "Nécessité d'une extraction structurée (Nom, Date, Score)"],
     "La Solution SkillFlow": ["Pipeline de prétraitement d'image (Grayscale, Denoising)", "Extraction via Tesseract OCR avec post-traitement Regex"],
     "Résultats": ["Gain de temps de 90% sur l'archivage des certificats", "Fiabilité accrue grâce au score de confiance calculé"]},
    "Expliquez le workflow : Upload -> Extraction -> Vérification -> Mise à jour du profil.")

# (Ajoutez d'autres slides détaillées de la même manière...)

prs.save('SkillFlow_IA_Premium_Content.pptx')
