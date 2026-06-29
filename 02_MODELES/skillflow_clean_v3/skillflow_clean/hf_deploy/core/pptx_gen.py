
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import io

class PPTXGenerator:
    """Générateur de présentations PowerPoint professionnelles."""

    def __init__(self):
        # Couleurs SkillFlow (Navy & Gold)
        self.color_bg   = RGBColor(27, 37, 89)   # #1B2559
        self.color_text = RGBColor(255, 255, 255) # White
        self.color_accent = RGBColor(245, 166, 35) # #F5A623

    def create_presentation(self, subject, level, data):
        """Crée un fichier PPTX à partir des données de formation."""
        prs = Presentation()
        
        # 1. Slide de Titre
        slide_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(slide_layout)
        self._set_bg(slide)
        
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        
        title.text = f"Formation : {subject.title()}"
        self._style_text(title, size=44, bold=True, color=self.color_accent)
        
        subtitle.text = f"Niveau : {level}\nGénéré par SkillFlow IA"
        self._style_text(subtitle, size=24, color=self.color_text)

        # 2. Parcours des chapitres
        chapters = data.get("chapters") or data.get("chapitres") or []
        for ch in chapters:
            self._add_chapter_slides(prs, ch)

        # 3. Slide de Ressources & Documentation (si disponibles)
        resources_raw = data.get("resources") or data.get("ressources") or {}
        
        # Normalisation sous forme de dictionnaire {catégorie: [[titre, url], ...]}
        resources_dict = {}
        if isinstance(resources_raw, dict):
            for cat, items in resources_raw.items():
                if isinstance(items, list):
                    resources_dict[cat] = []
                    for item in items:
                        if isinstance(item, (list, tuple)) and len(item) >= 2:
                            resources_dict[cat].append([item[0], item[1]])
                        elif isinstance(item, dict):
                            t = item.get("titre") or item.get("title") or "Ressource"
                            u = item.get("url") or "#"
                            resources_dict[cat].append([t, u])
        elif isinstance(resources_raw, list):
            for item in resources_raw:
                if isinstance(item, dict):
                    cat = str(item.get("type") or item.get("category") or "docs").lower()
                    t = item.get("titre") or item.get("title") or "Ressource"
                    u = item.get("url") or "#"
                    if cat not in resources_dict:
                        resources_dict[cat] = []
                    resources_dict[cat].append([t, u])

        if resources_dict:
            self._add_resources_slide(prs, subject, resources_dict)

        # 4. Sauvegarde en mémoire
        pptx_io = io.BytesIO()
        prs.save(pptx_io)
        pptx_io.seek(0)
        return pptx_io

    def _add_resources_slide(self, prs, subject, resources):
        """Ajoute une slide finale '📚 Ressources & Documentation' avec les liens pertinents."""
        # Slide de titre "Ressources"
        layout = prs.slide_layouts[2]  # Title only
        slide = prs.slides.add_slide(layout)
        self._set_bg(slide)

        title_shape = slide.shapes.title
        title_shape.text = "RESSOURCES & DOCUMENTATION"
        self._style_text(title_shape, size=36, bold=True, color=self.color_accent)
        title_shape.top = Inches(0.5)

        # Construire le texte des ressources
        lines = []
        category_labels = {
            "youtube": "📺 Vidéos",
            "docs":    "📖 Documentation",
            "github":  "💻 Dépôts GitHub",
            "courses": "🎓 Cours en ligne",
            "books":   "📚 Livres",
            "practice": "🏋️ Pratique",
        }

        for cat_key, label in category_labels.items():
            items = resources.get(cat_key, [])
            if items:
                lines.append(f"\n{label}")
                for item in items:
                    if isinstance(item, (list, tuple)) and len(item) >= 2:
                        title_str, url_str = item[0], item[1]
                    elif isinstance(item, dict):
                        title_str = item.get("title", "")
                        url_str = item.get("url", "")
                    else:
                        continue
                    lines.append(f"  • {title_str}")
                    lines.append(f"    {url_str}")

        if lines:
            from pptx.util import Emu
            left = Inches(0.8)
            top = Inches(1.5)
            width = Inches(8.5)
            height = Inches(5.5)
            txBox = slide.shapes.add_textbox(left, top, width, height)
            tf = txBox.text_frame
            tf.word_wrap = True

            for i, line in enumerate(lines):
                if i == 0:
                    p = tf.paragraphs[0]
                else:
                    p = tf.add_paragraph()
                p.text = line.strip()
                p.alignment = PP_ALIGN.LEFT
                for r in p.runs:
                    r.font.size = Pt(12)
                    r.font.name = "Arial"
                    if line.strip().startswith(("📺", "📖", "💻", "🎓", "📚", "🏋")):
                        r.font.color.rgb = self.color_accent
                        r.font.bold = True
                        r.font.size = Pt(14)
                    elif line.strip().startswith("http"):
                        r.font.color.rgb = RGBColor(100, 149, 237)  # Cornflower blue
                        r.font.size = Pt(10)
                    else:
                        r.font.color.rgb = self.color_text

    def _add_chapter_slides(self, prs, chapter):
        """Ajoute les slides pour un chapitre spécifique."""
        ch_title = chapter.get("title") or chapter.get("titre") or "Chapitre"
        sections = chapter.get("sections") or []
        
        # Slide de transition de chapitre
        layout = prs.slide_layouts[2] # Title only
        slide = prs.slides.add_slide(layout)
        self._set_bg(slide)
        
        title_shape = slide.shapes.title
        title_shape.text = ch_title.upper()
        self._style_text(title_shape, size=40, bold=True, color=self.color_accent)
        title_shape.top = Inches(3)

        # Slides de contenu
        for sec in sections:
            sec_title = sec.get("title") or sec.get("titre") or "Section"
            content = sec.get("content") or sec.get("contenu") or ""
            
            # On découpe le contenu si trop long pour une slide
            paragraphs = content.split("\n\n")
            current_text = ""
            
            for p in paragraphs:
                if len(current_text) + len(p) > 800:
                    self._add_content_slide(prs, sec_title, current_text)
                    current_text = p
                else:
                    current_text += "\n" + p
            
            if current_text:
                self._add_content_slide(prs, sec_title, current_text)

    def _add_content_slide(self, prs, title_str, text_str):
        layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(layout)
        self._set_bg(slide)
        
        title = slide.shapes.title
        title.text = title_str
        self._style_text(title, size=32, color=self.color_accent)
        
        body = slide.placeholders[1]
        body.text = text_str.strip()
        self._style_text(body, size=18, color=self.color_text)

    def _set_bg(self, slide):
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = self.color_bg

    def _style_text(self, shape, size=18, bold=False, color=None):
        if not shape.has_text_frame: return
        tf = shape.text_frame
        for p in tf.paragraphs:
            p.alignment = PP_ALIGN.LEFT
            for r in p.runs:
                r.font.size = Pt(size)
                r.font.bold = bold
                r.font.name = "Arial"
                if color:
                    r.font.color.rgb = color
