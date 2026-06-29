"""
core/pdf_gen.py
══════════════════════════════════════════════════════════════
Génération PDF avec ReportLab.
5 modes : cours complet, exercices, quiz, plan, chapitre seul.

Usage :
    from core.pdf_gen import PDFGenerator
    gen = PDFGenerator()
    pdf_bytes = gen.course(subject, level, days, data)
══════════════════════════════════════════════════════════════
"""

from __future__ import annotations

import io
from datetime import datetime
from typing import Any

# ReportLab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

# ── Palette couleurs ──────────────────────────────────────────────────────
NAVY   = colors.HexColor("#1B2559")
GOLD   = colors.HexColor("#F5A623")
LIGHT  = colors.HexColor("#F4F7FE")
GREEN  = colors.HexColor("#2E7D32")
RED    = colors.HexColor("#C00000")
GRAY   = colors.HexColor("#888888")

DIFF_COLORS: dict[str, str] = {
    "Débutant":      "#2E7D32",
    "Intermédiaire": "#F5A623",
    "Avancé":        "#C00000",
    "Expert":        "#1B2559",
}


def _styles() -> dict[str, ParagraphStyle]:
    """Construit et retourne le dictionnaire de styles ReportLab."""
    base = getSampleStyleSheet()
    N    = base["Normal"]

    def ps(name: str, **kw) -> ParagraphStyle:
        return ParagraphStyle(name, parent=N, **kw)

    return {
        "cover_title": ps("CT",  fontSize=26, textColor=NAVY, alignment=TA_CENTER, spaceAfter=8),
        "cover_sub":   ps("CS",  fontSize=13, textColor=GOLD, alignment=TA_CENTER, spaceAfter=4),
        "cover_badge": ps("CB",  fontSize=11, textColor=NAVY, alignment=TA_CENTER, spaceAfter=20),
        "chapter":     ps("CH",  fontSize=18, textColor=NAVY, spaceBefore=18, spaceAfter=8,
                          backColor=LIGHT, borderPadding=(8, 12, 8, 12)),
        "section":     ps("SEC", fontSize=13, textColor=GOLD, spaceBefore=12, spaceAfter=4),
        "body":        ps("BD",  fontSize=10, leading=16, spaceAfter=6),
        "code":        ps("COD", fontSize=8,  fontName="Courier", leading=13,
                          backColor=LIGHT, textColor=NAVY,
                          borderPadding=(8, 10, 8, 10), spaceAfter=8),
        "ex_title":    ps("ET",  fontSize=12, textColor=GOLD,
                          fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=4),
        "sol_title":   ps("ST",  fontSize=10, textColor=GREEN,
                          fontName="Helvetica-Bold", spaceAfter=4),
        "error":       ps("ERR", fontSize=9,  textColor=RED, leftIndent=10, spaceAfter=3),
        "quiz_q":      ps("QQ",  fontSize=11, textColor=NAVY,
                          fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=3),
        "quiz_a":      ps("QA",  fontSize=10, textColor=NAVY, leftIndent=20, spaceAfter=6),
        "plan_row":    ps("PR",  fontSize=10, leading=16, spaceAfter=4),
        "objective":   ps("OBJ", fontSize=10, textColor=GOLD, leftIndent=10, spaceAfter=3),
        "footer":      ps("FTR", fontSize=8,  textColor=GRAY, alignment=TA_CENTER),
    }


def _code_para(code: str, s: dict) -> Paragraph:
    """Convertit du code en Paragraph ReportLab (gestion des caractères spéciaux)."""
    safe = (
        code
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br/>")
        .replace("    ", "&nbsp;&nbsp;&nbsp;&nbsp;")
    )
    return Paragraph(safe, s["code"])


def _cover(story: list, subject: str, level: str, days: int, label: str, s: dict) -> None:
    """Ajoute une page de couverture."""
    story += [
        Spacer(1, 3 * cm),
        Paragraph("SKILLFLOW FORMATION IA", s["cover_sub"]),
        Spacer(1, 0.5 * cm),
        Paragraph(subject.upper(), s["cover_title"]),
        Spacer(1, 0.3 * cm),
        Paragraph(label, s["cover_sub"]),
        Spacer(1, 0.5 * cm),
        Paragraph(
            f"Niveau {level.capitalize()}  •  {days} jours  •  {datetime.now().strftime('%d/%m/%Y')}",
            s["cover_badge"],
        ),
        HRFlowable(width="100%", thickness=2, color=GOLD),
        PageBreak(),
    ]


def _add_resources_section(story: list, resources: dict, s: dict) -> None:
    """Ajoute une page complète de ressources et documentation."""
    if not resources:
        return
    
    story += [PageBreak(), Paragraph("📚 RESSOURCES & DOCUMENTATION", s["chapter"])]
    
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
            story.append(Paragraph(label, s["section"]))
            for item in items:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    title_str, url_str = item[0], item[1]
                elif isinstance(item, dict):
                    title_str = item.get("title", "")
                    url_str = item.get("url", "")
                else:
                    continue
                
                if title_str:
                    story.append(Paragraph(f"• {title_str}", s["body"]))
                if url_str:
                    story.append(Paragraph(f"  🔗 {url_str}", s["body"]))
            story.append(Spacer(1, 0.3 * cm))


def _footer_block(story: list, subject: str, s: dict) -> None:
    """Ajoute un pied de page."""
    story += [
        Spacer(1, 0.5 * cm),
        HRFlowable(width="100%", thickness=0.5, color=GRAY),
        Paragraph(
            f"Formation {subject} — SkillFlow Formation IA — {datetime.now().strftime('%d/%m/%Y')}",
            s["footer"],
        ),
    ]


def _build_pdf(story: list, subject: str, s: dict) -> bytes:
    """Compile la story ReportLab en bytes PDF."""
    _footer_block(story, subject, s)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        rightMargin=2 * cm, leftMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )
    doc.build(story)
    return buf.getvalue()


# ──────────────────────────────────────────────────────────────────────────
# Générateur principal
# ──────────────────────────────────────────────────────────────────────────
class PDFGenerator:
    """
    Génère les 5 modes PDF de SkillFlow.

    Chaque méthode retourne des bytes (à passer directement à st.download_button).
    """

    def course(self, subject: str, level: str, days: int, data: dict) -> bytes:
        """PDF — Cours complet avec table des matières."""
        s = _styles()
        story: list[Any] = []
        _cover(story, subject, level, days, "📖 COURS COMPLET", s)

        # Table des matières
        story.append(Paragraph("TABLE DES MATIÈRES", s["chapter"]))
        for i, ch in enumerate(data.get("chapters", []), 1):
            story.append(Paragraph(f"Chapitre {i} — {ch['title']}", s["plan_row"]))
        story.append(PageBreak())

        # Contenu
        import html
        def _safe_p(text, style):
            # Échappe les balises HTML pour éviter les crashs ReportLab (ex: <img> dans un cours React)
            safe_text = html.escape(str(text))
            return Paragraph(safe_text, style)

        for i, ch in enumerate(data.get("chapters", []), 1):
            story.append(_safe_p(f"CHAPITRE {i} — {ch['title']}", s["chapter"]))

            if ch.get("objectives"):
                story.append(_safe_p("🎯 Objectifs", s["section"]))
                for obj in ch["objectives"]:
                    story.append(_safe_p(f"✓ {obj}", s["objective"]))

            if ch.get("key_concepts"):
                story.append(_safe_p("🔑 Concepts : " + " • ".join(ch["key_concepts"]), s["body"]))

            for j, sec in enumerate(ch.get("sections", []), 1):
                story.append(_safe_p(f"{i}.{j} — {sec['title']}", s["section"]))
                story.append(_safe_p(sec.get("content", ""), s["body"]))
                if sec.get("code"):
                    story.append(_code_para(sec["code"], s))

            if ch.get("common_errors"):
                story.append(_safe_p("⚠️ Erreurs fréquentes", s["section"]))
                for err in ch["common_errors"]:
                    story.append(_safe_p(f"⚠ {err}", s["error"]))

            story.append(PageBreak())

        # Ajouter la section ressources
        resources = data.get("resources") or {}
        _add_resources_section(story, resources, s)

        return _build_pdf(story, subject, s)

    def exercises(self, subject: str, level: str, data: dict) -> bytes:
        """PDF — Cahier d'exercices avec corrigés."""
        s = _styles()
        story: list[Any] = []
        _cover(story, subject, level, 0, "🏋️ CAHIER D'EXERCICES", s)

        num = 0
        for i, ch in enumerate(data.get("chapters", []), 1):
            story.append(Paragraph(f"CHAPITRE {i} — {ch['title']}", s["chapter"]))
            for ex in ch.get("exercises", []):
                num += 1
                diff  = ex.get("difficulty", "Débutant")
                dc    = DIFF_COLORS.get(diff, "#1B2559")
                tbl   = Table(
                    [[f"Exercice {num} — {ex['title']}", diff, f"⏱ {ex.get('duration', '?')}"]],
                    colWidths=[11 * cm, 3 * cm, 3 * cm],
                )
                tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                    ("FONTNAME",   (0, 0), (0, 0),   "Helvetica-Bold"),
                    ("FONTSIZE",   (0, 0), (-1, -1),  10),
                    ("ALIGN",      (1, 0), (-1, -1),  "CENTER"),
                    ("BOX",        (0, 0), (-1, -1),  1.5, GOLD),
                    ("TEXTCOLOR",  (1, 0), (1, 0),    colors.HexColor(dc)),
                ]))
                story += [tbl, Spacer(1, 0.3 * cm)]
                story.append(Paragraph("📋 Énoncé :", s["ex_title"]))
                for line in ex.get("statement", "").split("\n"):
                    if line.strip():
                        story.append(Paragraph(line.strip(), s["body"]))
                if ex.get("hint"):
                    story.append(Paragraph(f"💡 Indice : {ex['hint']}", s["body"]))
                story.append(Paragraph("📝 Votre solution :", s["sol_title"]))
                for _ in range(8):
                    story += [
                        HRFlowable(width="100%", thickness=0.3, color=colors.HexColor("#D8D8D8")),
                        Spacer(1, 0.4 * cm),
                    ]
            story.append(PageBreak())

        # Corrigés
        story.append(Paragraph("CORRIGÉS", s["chapter"]))
        story.append(HRFlowable(width="100%", thickness=2, color=GOLD))
        num = 0
        for i, ch in enumerate(data.get("chapters", []), 1):
            story.append(Paragraph(f"Chapitre {i} — {ch['title']}", s["section"]))
            for ex in ch.get("exercises", []):
                num += 1
                story += [
                    Paragraph(f"✅ Corrigé {num} — {ex['title']}", s["sol_title"]),
                    _code_para(ex.get("solution", ""), s),
                    Spacer(1, 0.4 * cm),
                ]

        # Ajouter la section ressources
        resources = data.get("resources") or {}
        _add_resources_section(story, resources, s)

        return _build_pdf(story, subject, s)

    def quiz(self, subject: str, level: str, data: dict) -> bytes:
        """PDF — Questions + corrigé détaillé."""
        s = _styles()
        quiz_list = data.get("quiz", [])
        story: list[Any] = []
        _cover(story, subject, level, 0, f"❓ QUIZ — {len(quiz_list)} QUESTIONS", s)

        story.append(Paragraph("QUESTIONS", s["chapter"]))
        for k, item in enumerate(quiz_list, 1):
            q = item[0] if isinstance(item, tuple) else item.get("question", "")
            story.append(Paragraph(f"Q{k}. {q}", s["quiz_q"]))
            for _ in range(3):
                story += [
                    HRFlowable(width="100%", thickness=0.3, color=colors.HexColor("#D8D8D8")),
                    Spacer(1, 0.35 * cm),
                ]

        story.append(PageBreak())
        story.append(Paragraph("CORRIGÉ DÉTAILLÉ", s["chapter"]))
        for k, item in enumerate(quiz_list, 1):
            q = item[0] if isinstance(item, tuple) else item.get("question", "")
            r = item[1] if isinstance(item, tuple) else item.get("answer", "")
            story += [
                Paragraph(f"Q{k}. {q}", s["quiz_q"]),
                Paragraph(f"✅ {r}", s["quiz_a"]),
                HRFlowable(width="60%", thickness=0.3, color=colors.HexColor("#E0E0E0")),
            ]

        # Ajouter la section ressources
        resources = data.get("resources") or {}
        _add_resources_section(story, resources, s)

        return _build_pdf(story, subject, s)

    def plan(self, subject: str, level: str, days: int, data: dict) -> bytes:
        """PDF — Plan de formation jour par jour."""
        s = _styles()
        story: list[Any] = []
        _cover(story, subject, level, days, "🗓️ PLAN DE FORMATION", s)

        story.append(Paragraph("VUE D'ENSEMBLE", s["chapter"]))
        story.append(Paragraph(data.get("description", ""), s["body"]))

        n_chapters  = len(data.get("chapters", []))
        n_exercises = sum(len(ch.get("exercises", [])) for ch in data.get("chapters", []))
        n_quiz      = len(data.get("quiz", []))

        tbl = Table(
            [["📚 Chapitres", "🏋️ Exercices", "❓ Quiz", "📅 Durée"],
             [str(n_chapters), str(n_exercises), str(n_quiz), f"{days}j"]],
            colWidths=[4 * cm] * 4,
        )
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),  NAVY),
            ("TEXTCOLOR",  (0, 0), (-1, 0),  colors.white),
            ("FONTNAME",   (0, 0), (-1, 0),  "Helvetica-Bold"),
            ("ALIGN",      (0, 0), (-1, -1), "CENTER"),
            ("BACKGROUND", (0, 1), (-1, -1), LIGHT),
            ("GRID",       (0, 0), (-1, -1), 0.5, colors.HexColor("#9FA8DA")),
            ("TOPPADDING",    (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
        story += [tbl, Spacer(1, 0.5 * cm), Paragraph("PLANNING", s["chapter"])]

        schedule = data.get("schedule", [])
        if schedule:
            plan_data = [["Jour", "Thème", "Compétences"]]
            for row in schedule:
                if isinstance(row, (list, tuple)):
                    jour, theme = row[0], row[1] if len(row) > 1 else ""
                    skills = " | ".join(row[2]) if len(row) > 2 and row[2] else ""
                    plan_data.append([jour, theme, skills])
            tbl_p = Table(plan_data, colWidths=[2.5 * cm, 8 * cm, 5.5 * cm])
            tbl_p.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),  colors.HexColor("#3949AB")),
                ("TEXTCOLOR",  (0, 0), (-1, 0),  colors.white),
                ("FONTNAME",   (0, 0), (-1, 0),  "Helvetica-Bold"),
                ("FONTSIZE",   (0, 0), (-1, -1),  9),
                ("ALIGN",      (0, 0), (0, -1),  "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F4FF")]),
                ("GRID",       (0, 0), (-1, -1),  0.5, colors.HexColor("#9FA8DA")),
                ("TOPPADDING",    (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(tbl_p)

        # Ajouter la section ressources
        resources = data.get("resources") or {}
        _add_resources_section(story, resources, s)

        return _build_pdf(story, subject, s)

    def chapter(self, subject: str, level: str, chapter_num: int, ch: dict, resources: dict = None) -> bytes:
        """PDF — Un seul chapitre (avec cours + exercices + corrigés)."""
        s = _styles()
        story: list[Any] = [
            Spacer(1, 2 * cm),
            Paragraph(subject.upper(), s["cover_sub"]),
            Paragraph(f"CHAPITRE {chapter_num} — {ch['title']}", s["cover_title"]),
            Paragraph(f"Niveau {level}  •  {datetime.now().strftime('%d/%m/%Y')}", s["cover_badge"]),
            HRFlowable(width="100%", thickness=2, color=GOLD),
            PageBreak(),
            Paragraph("COURS", s["chapter"]),
        ]

        for j, sec in enumerate(ch.get("sections", []), 1):
            story.append(Paragraph(f"{chapter_num}.{j} — {sec['title']}", s["section"]))
            story.append(Paragraph(sec.get("content", ""), s["body"]))
            if sec.get("code"):
                story.append(_code_para(sec["code"], s))

        story += [PageBreak(), Paragraph("EXERCICES", s["chapter"])]
        for idx, ex in enumerate(ch.get("exercises", []), 1):
            story.append(Paragraph(f"Exercice {idx} — {ex['title']} [{ex.get('difficulty', '')}]", s["ex_title"]))
            for line in ex.get("statement", "").split("\n"):
                if line.strip():
                    story.append(Paragraph(line, s["body"]))
            for _ in range(6):
                story += [
                    HRFlowable(width="100%", thickness=0.3, color=colors.HexColor("#D8D8D8")),
                    Spacer(1, 0.35 * cm),
                ]

        story += [PageBreak(), Paragraph("CORRIGÉS", s["chapter"])]
        for idx, ex in enumerate(ch.get("exercises", []), 1):
            story += [
                Paragraph(f"✅ {idx} — {ex['title']}", s["sol_title"]),
                _code_para(ex.get("solution", ""), s),
            ]

        # Ajouter la section ressources si disponibles
        if resources:
            _add_resources_section(story, resources, s)

        return _build_pdf(story, subject, s)
