from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def apply_dark_theme(slide):
    # Applique un fond sombre
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(15, 20, 35) # Bleu nuit sombre

def add_premium_slide(prs, title, points):
    slide_layout = prs.slide_layouts[5] # Layout vide pour contrôle total
    slide = prs.slides.add_slide(slide_layout)
    apply_dark_theme(slide)
    
    # Ajout d'une barre latérale stylisée (Sidebar)
    shape = slide.shapes.add_textbox(Inches(0), Inches(0), Inches(0.5), Inches(7.5))
    fill = shape.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(0, 120, 215) # Bleu néon
    
    # Titre avec style
    title_box = slide.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(36)
    p.font.color.rgb = RGBColor(255, 255, 255)
    
    # Corps du texte
    body_box = slide.shapes.add_textbox(Inches(1), Inches(1.8), Inches(8), Inches(5))
    tf = body_box.text_frame
    tf.word_wrap = True
    
    for point in points:
        p = tf.add_paragraph()
        p.text = f"▶  {point}"
        p.font.size = Pt(18)
        p.font.color.rgb = RGBColor(220, 220, 220)
        p.space_after = Pt(10)
        if point.startswith("  "):
            p.level = 1
            p.font.size = Pt(14)
            p.font.color.rgb = RGBColor(180, 180, 180)

prs = Presentation()

# On recrée les slides clés avec ce nouveau style
add_premium_slide(prs, "SkillFlow IA : Innovation RH", ["Projet de Fin d'Études 2026", "Plateforme Intelligente de Gestion de la Formation", "Intelligence Artificielle & Automatisation"])
add_premium_slide(prs, "Architecture & IA locale", ["Frontend : React.js & SPFx", "Backend : FastAPI & Python", "Moteur IA : TinyLlama (Local)", "Extraction : Tesseract OCR"])
add_premium_slide(prs, "Pilotage par les données", ["Dashboards Power BI interactifs", "Indicateurs de performance stratégiques", "Analyse de risque budgétaire par l'IA"])

prs.save('SkillFlow_IA_DESIGN_PREMIUM.pptx')
