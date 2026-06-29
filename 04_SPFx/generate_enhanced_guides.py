#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour générer des guides PDF enrichis et extrêmement détaillés pour chaque rôle dans SkillFlow AI.
Chaque guide fait office de base de connaissances complète pour les interactions de chaque interface.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
import os
from datetime import datetime

# Classe Canvas pour gérer l'en-tête, le pied de page et la numérotation des pages dynamique
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        # Ne pas dessiner d'en-tête/pied de page sur la page de couverture (page 1)
        if self._pageNumber == 1:
            return
            
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor('#4A5568'))
        
        # En-tête
        self.drawString(54, 800, "SkillFlow AI — Plateforme de Gestion de Formation Intelligente")
        self.setStrokeColor(colors.HexColor('#E2E8F0'))
        self.setLineWidth(0.5)
        self.line(54, 792, 541, 792)  # A4 largeur utile = 595 - 54*2 = 487 (54 à 541)
        
        # Pied de page
        page_text = f"Page {self._pageNumber} sur {page_count}"
        self.drawRightString(541, 40, page_text)
        self.drawString(54, 40, "Confidentialité : Interne Alight MEA Tunisie")
        self.line(54, 52, 541, 52)
        
        self.restoreState()


def get_custom_styles():
    styles = getSampleStyleSheet()
    
    # Modifier ou ajouter des styles uniques pour éviter les collisions
    styles.add(ParagraphStyle(
        name='CoverTitle',
        parent=styles['Heading1'],
        fontSize=32,
        textColor=colors.HexColor('#1A365D'),
        spaceAfter=15,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    ))
    
    styles.add(ParagraphStyle(
        name='CoverSubtitle',
        parent=styles['Heading2'],
        fontSize=18,
        textColor=colors.HexColor('#2B6CB0'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica'
    ))
    
    styles.add(ParagraphStyle(
        name='GuideSectionTitle',
        parent=styles['Heading2'],
        fontSize=15,
        textColor=colors.HexColor('#2B6CB0'),
        spaceBefore=18,
        spaceAfter=10,
        fontName='Helvetica-Bold'
    ))

    styles.add(ParagraphStyle(
        name='GuideSubSectionTitle',
        parent=styles['Heading3'],
        fontSize=12,
        textColor=colors.HexColor('#2D3748'),
        spaceBefore=12,
        spaceAfter=6,
        fontName='Helvetica-Bold'
    ))
    
    styles.add(ParagraphStyle(
        name='GuideBody',
        parent=styles['BodyText'],
        alignment=TA_JUSTIFY,
        fontSize=10,
        leading=14,
        spaceAfter=8,
        textColor=colors.HexColor('#2D3748')
    ))

    styles.add(ParagraphStyle(
        name='GuideBodyBold',
        parent=styles['BodyText'],
        alignment=TA_JUSTIFY,
        fontSize=10,
        leading=14,
        spaceAfter=8,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor('#2D3748')
    ))
    
    styles.add(ParagraphStyle(
        name='BulletItem',
        parent=styles['Normal'],
        leftIndent=20,
        firstLineIndent=-10,
        fontSize=10,
        leading=14,
        spaceAfter=4,
        textColor=colors.HexColor('#2D3748')
    ))

    styles.add(ParagraphStyle(
        name='CalloutBox',
        parent=styles['Normal'],
        leftIndent=15,
        rightIndent=15,
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor('#2C5282'),
        fontName='Helvetica-Oblique',
        backColor=colors.HexColor('#EBF8FF'),
        borderColor=colors.HexColor('#BEE3F8'),
        borderWidth=1,
        borderPadding=8,
        spaceBefore=10,
        spaceAfter=10
    ))
    
    return styles


def build_pdf_document(filename, title, subtitle, content_generator):
    """Fonction générique pour assembler un PDF"""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    # Marges standardisées (0.75 in = 54 pt)
    doc = SimpleDocTemplate(
        filename, 
        pagesize=A4, 
        leftMargin=54, 
        rightMargin=54, 
        topMargin=72, 
        bottomMargin=72
    )
    
    story = []
    styles = get_custom_styles()
    
    # 1. Page de Couverture
    story.append(Spacer(1, 150))
    story.append(Paragraph("SKILLFLOW AI", styles['CoverTitle']))
    story.append(Paragraph(title, styles['CoverSubtitle']))
    story.append(Paragraph(subtitle, styles['Normal']))
    
    story.append(Spacer(1, 100))
    # Tableau informatif pour la couverture
    info_data = [
        [Paragraph("<b>Date de publication :</b>", styles['GuideBody']), Paragraph(datetime.now().strftime('%d %B %Y'), styles['GuideBody'])],
        [Paragraph("<b>Statut du document :</b>", styles['GuideBody']), Paragraph("Officiel — Base de Connaissances", styles['GuideBody'])],
        [Paragraph("<b>Éditeur :</b>", styles['GuideBody']), Paragraph("Alight MEA Tunisie — Département L&D", styles['GuideBody'])],
        [Paragraph("<b>Système cible :</b>", styles['GuideBody']), Paragraph("SharePoint M365 & SPFx Framework", styles['GuideBody'])],
    ]
    info_table = Table(info_data, colWidths=[150, 200])
    info_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(info_table)
    
    story.append(PageBreak())
    
    # 2. Exécuter le générateur de contenu spécifique
    content_generator(story, styles)
    
    # 3. Construire le document
    doc.build(story, canvasmaker=NumberedCanvas)


# =========================================================================
# 1. PORTAIL EMPLOYÉ
# =========================================================================
def generate_employee_content(story, styles):
    story.append(Paragraph("Table des Matières", styles['CoverSubtitle']))
    toc = [
        "1. Introduction au Portail Employé",
        "2. Interface d'Accueil & Dashboard Personnel",
        "3. Recherche & Exploration du Catalogue de Formations",
        "4. Processus de Demande de Formation Personnalisée",
        "5. Inscription & Gestion des Sessions de Formation",
        "6. SkillBot : Votre Assistant IA Hybride en Temps Réel",
        "7. Portfolio de Compétences & OCR de Certificats",
        "8. Résolution des Problèmes Courants (FAQ)",
    ]
    for item in toc:
        story.append(Paragraph(f"• {item}", styles['GuideBodyBold']))
    story.append(PageBreak())

    # Section 1
    story.append(Paragraph("1. Introduction au Portail Employé", styles['CoverSubtitle']))
    story.append(Paragraph(
        "Bienvenue dans le guide utilisateur officiel du <b>Portail Employé SkillFlow AI</b>. Cette plateforme moderne intégrée à "
        "SharePoint Online vous permet de prendre le contrôle de votre parcours de formation et de développement de compétences chez Alight MEA. "
        "Grâce à des modules intelligents (comme l'OCR de certificats et l'assistant SkillBot), SkillFlow simplifie "
        "toutes vos démarches administratives d'apprentissage.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "Ce guide détaille l'ensemble des interactions disponibles, les étapes précises pour y accéder et la logique "
        "de fonctionnement interne. Conservez-le comme document de référence.",
        styles['GuideBody']
    ))
    story.append(Spacer(1, 10))

    # Section 2
    story.append(Paragraph("2. Interface d'Accueil & Dashboard Personnel", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Lorsque vous vous connectez au portail, vous arrivez sur l'onglet <b>Accueil</b>. Cette interface a été conçue pour "
        "vous donner une vue synthétique et instantanée de vos activités.",
        styles['GuideBody']
    ))
    
    story.append(Paragraph("Éléments clés de l'interface :", styles['GuideSubSectionTitle']))
    ui_elements = [
        "<b>Cartes de KPIs :</b> Trois indicateurs majeurs s'affichent en haut de votre écran : "
        "<i>Formations en cours</i> (les cours auxquels vous êtes activement inscrit), "
        "<i>Demandes en attente</i> (l'état d'avancement de vos demandes de validation), "
        "et <i>Certificats validés</i> (vos acquis enregistrés).",
        
        "<b>Section Recommandations :</b> Un carrousel dynamique affiche des suggestions personnalisées générées par "
        "notre algorithme d'IA, basé sur votre rôle actuel, vos lacunes de compétences et les tendances populaires du département.",
        
        "<b>Liste d'Activités Récentes :</b> Affiche l'historique de vos dernières actions (ex: validation de demande, import de certificat)."
    ]
    for el in ui_elements:
        story.append(Paragraph(f"• {el}", styles['BulletItem']))
    
    story.append(Paragraph(
        "<b>Comment y accéder :</b> L'onglet Accueil est sélectionné par défaut à la connexion. Vous pouvez également y retourner "
        "à tout moment en cliquant sur le logo 'SkillFlow' ou l'onglet 'Accueil' dans la barre de navigation latérale gauche.",
        styles['GuideBody']
    ))

    # Section 3
    story.append(Paragraph("3. Recherche & Exploration du Catalogue", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "L'onglet <b>Catalogue</b> regroupe toutes les formations officiellement publiées et approuvées par le département RH.",
        styles['GuideBody']
    ))
    
    story.append(Paragraph("Interactions disponibles :", styles['GuideSubSectionTitle']))
    catalog_interactions = [
        "<b>Recherche Textuelle :</b> Saisissez un mot-clé (ex: 'Python', 'React') dans la barre de recherche en haut. "
        "La liste se filtre instantanément sans rechargement de page.",
        
        "<b>Filtres par Catégorie :</b> Cochez les domaines souhaités (Technique, Management, Soft Skills, Langues) "
        "dans le panneau latéral droit pour affiner les résultats.",
        
        "<b>Consultation des Détails :</b> Cliquez sur une fiche de formation pour ouvrir un panneau latéral (Panel) affichant "
        "la description, le formateur, la durée en heures, les prérequis et le coût en Dinars Tunisiens (DT).",
        
        "<b>Bouton 'Demander l'inscription' :</b> Si la formation vous intéresse, cliquez sur ce bouton bleu pour ouvrir "
        "le formulaire de demande d'approbation."
    ]
    for interact in catalog_interactions:
        story.append(Paragraph(f"• {interact}", styles['BulletItem']))
        
    story.append(PageBreak())

    # Section 4
    story.append(Paragraph("4. Processus de Demande de Formation", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Si une formation du catalogue vous intéresse, ou si vous souhaitez demander une formation externe non listée via le bouton "
        "<b>'Proposer une nouvelle formation'</b>, vous déclenchez le workflow de validation.",
        styles['GuideBody']
    ))
    
    story.append(Paragraph("Étapes détaillées pour soumettre une demande :", styles['GuideSubSectionTitle']))
    steps = [
        "<b>Étape 1 :</b> Cliquez sur 'Demander' dans la fiche de la formation.",
        "<b>Étape 2 :</b> Remplissez le champ obligatoire <i>Justification Métier</i>. Soyez précis sur la manière dont cette "
        "formation va impacter vos objectifs annuels.",
        "<b>Étape 3 :</b> Si vous demandez une formation externe, saisissez le <i>Coût estimé (DT)</i>, la <i>Durée</i> et l'<i>Organisme</i>.",
        "<b>Étape 4 :</b> Cliquez sur 'Soumettre'. Le statut passe à <b>'En attente Manager' (N1)</b>.",
    ]
    for step in steps:
        story.append(Paragraph(step, styles['GuideBodyBold']))

    story.append(Paragraph(
        "<b>Circuit de validation interne :</b> Une fois soumise, votre manager reçoit un email de notification pour valider la demande (N1). "
        "S'il approuve, la demande passe au service RH (N2) pour contrôle budgétaire. Si le budget est disponible, la demande est "
        "définitivement acceptée et vous recevez un email de confirmation.",
        styles['GuideBody']
    ))

    # Section 5
    story.append(Paragraph("5. Inscription & Gestion des Sessions", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Une fois votre demande approuvée, vous ne pouvez pas directement suivre le cours : vous devez vous inscrire à une "
        "<b>session physique ou virtuelle</b> programmée par le formateur.",
        styles['GuideBody']
    ))
    
    story.append(Paragraph("Comment procéder :", styles['GuideSubSectionTitle']))
    session_steps = [
        "<b>Accéder à l'onglet 'Sessions' :</b> Cet écran liste toutes les dates programmées pour les formations validées.",
        "<b>Vérifier les places :</b> Chaque session possède une jauge (ex: 8 places restantes sur 15). Si la session est complète, le bouton d'inscription se désactive automatiquement.",
        "<b>S'inscrire :</b> Cliquez sur le bouton vert 'S'inscrire'. Le système enregistre instantanément votre participation et met à jour les listes SharePoint.",
        "<b>Télécharger les ressources :</b> Pendant ou après la session, retournez sur la session pour télécharger les supports de cours (PDF, PPTX) fournis par le formateur."
    ]
    for step in session_steps:
        story.append(Paragraph(f"• {step}", styles['BulletItem']))

    # Section 6
    story.append(Paragraph("6. SkillBot : Votre Assistant IA Hybride", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "SkillBot est l'assistant virtuel disponible 24/7 en bas à droite de toutes les pages de votre portail.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Fonctionnement Hybride unique :</b><br/>"
        "• <b>Mode Direct (<100ms) :</b> Si vous posez des questions de type 'Montre mes demandes' ou 'Quelles sont les formations Python ?', "
        "le chatbot interroge directement SharePoint sans appeler l'IA pour une rapidité absolue.<br/>"
        "• <b>Mode LLM (~3s) :</b> Si vous demandez des conseils ou des explications complexes (ex: 'Conseille-moi un plan de développement "
        "pour devenir expert React'), l'IA locale (TinyLlama-1.1B) prend le relais pour générer une réponse sur mesure.",
        styles['GuideBody']
    ))
    
    # Section 7
    story.append(Paragraph("7. Portfolio de Compétences & OCR de Certificats", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "L'onglet <b>Mon Profil / Portfolio</b> est votre espace de valorisation des compétences.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Module OCR intelligent :</b> Vous avez obtenu un certificat externe (ex: Coursera, Udemy) ? Ne le saisissez pas à la main ! "
        "Cliquez sur <i>'Importer un certificat'</i>, glissez-déposez le fichier (PDF ou Image) et laissez l'OCR analyser le document. "
        "Le système extrait automatiquement : le nom de la formation, l'organisme émetteur, la date d'obtention, et les compétences clés. "
        "Vous n'avez plus qu'à vérifier et enregistrer pour mettre à jour votre profil.",
        styles['GuideBody']
    ))
    
    # Section 8
    story.append(Paragraph("8. FAQ & Résolution de Problèmes", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "<b>Q : Pourquoi le bouton 'S'inscrire' est-il grisé sur une session ?</b><br/>"
        "R : Soit la session a atteint sa capacité maximale de participants, soit la date de la session est déjà passée, "
        "soit votre demande de formation associée n'a pas encore été approuvée par les RH.<br/>"
        "<b>Q : L'OCR a fait une erreur de lecture sur mon certificat, que faire ?</b><br/>"
        "R : L'OCR offre un taux de réussite de ~90%. Si une date ou un nom est mal lu, vous pouvez directement éditer les champs "
        "dans le formulaire de validation avant de cliquer sur 'Confirmer l'enregistrement'.",
        styles['CalloutBox']
    ))


# =========================================================================
# 2. PORTAIL ADMINISTRATEUR
# =========================================================================
def generate_admin_content(story, styles):
    story.append(Paragraph("Table des Matières", styles['CoverSubtitle']))
    toc = [
        "1. Rôle et Responsabilités Administratives",
        "2. Tableau de Bord d'Audit, Sécurité et Live Sync",
        "3. Gestion Globale des Utilisateurs",
        "4. Attribution des Rôles RBAC",
        "5. Gestion du Vivier de Formateurs",
        "6. Supervision & Planification de Sessions",
        "7. Paramètres de Configuration Globaux & Toggles",
        "8. Dépannage Technique & Logs",
    ]
    for item in toc:
        story.append(Paragraph(f"• {item}", styles['GuideBodyBold']))
    story.append(PageBreak())

    # Section 1
    story.append(Paragraph("1. Rôle et Responsabilités Administratives", styles['CoverSubtitle']))
    story.append(Paragraph(
        "L'administrateur système a la charge complète de l'intégrité, de la sécurité et de la configuration "
        "de la plateforme SkillFlow AI. Ce rôle possède des accès totaux en lecture/écriture sur l'intégralité des modules "
        "et listes de données SharePoint.",
        styles['GuideBody']
    ))

    # Section 2
    story.append(Paragraph("2. Tableau de Bord d'Audit, Sécurité & Live Sync", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "L'onglet <b>Dashboard</b> de l'administrateur regroupe des informations critiques sur la santé du système.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Indicateurs de Performance (KPIs) :</b><br/>"
        "• <b>Total Transactions :</b> Nombre total d'interactions enregistrées dans la table d'audit.<br/>"
        "• <b>Transactions Réussies / Échecs :</b> Taux de succès des appels API.<br/>"
        "• <b>Bloquées par Sentinel IA :</b> Nombre d'actions suspectes ou hors-règles bloquées automatiquement par notre module de sécurité.<br/>"
        "• <b>Latence Moyenne :</b> Vitesse de traitement des requêtes SharePoint.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Live Sync Badge :</b> En haut à droite, un indicateur vert clignotant confirme la synchronisation en temps réel avec "
        "les listes SharePoint Online. Si la connexion est rompue, le badge passe au rouge.",
        styles['GuideBody']
    ))

    # Section 3
    story.append(Paragraph("3. Gestion Globale des Utilisateurs", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Accédez à l'onglet <b>Utilisateurs</b> pour administrer l'annuaire SkillFlow.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Ajouter un utilisateur :</b> Cliquez sur le bouton bleu 'Ajouter un utilisateur'. Remplissez le nom complet, "
        "l'adresse email professionnelle, le département (ex: RH, IT, Ventes) et affectez-lui un rôle initial. "
        "Le système crée automatiquement l'enregistrement dans la liste SharePoint principale.<br/>"
        "<b>Recherche et Filtres :</b> Utilisez le champ de recherche pour filtrer instantanément par nom ou par département.",
        styles['GuideBody']
    ))

    # Section 4
    story.append(Paragraph("4. Attribution des Rôles RBAC", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "SkillFlow utilise un système de contrôle d'accès basé sur les rôles (RBAC - Role-Based Access Control) strict.",
        styles['GuideBody']
    ))
    
    # Tableau des rôles
    role_data = [
        ["Rôle", "Description", "Accès Principal"],
        ["Employé", "Apprenant standard", "Catalogue, Demandes, Profil, Chatbot"],
        ["Manager", "Responsable d'équipe", "Approbations N1, Budget équipe, Talent Matrix"],
        ["Responsable RH", "Gestionnaire L&D", "Approbations N2, Budgets globaux, Catalogue"],
        ["Formateur", "Animateur de cours", "Gestion sessions, Présences, Générateur PPTX"],
        ["Administrateur", "Super-utilisateur", "Configuration système, Audit logs, RBAC"]
    ]
    role_table = Table(role_data, colWidths=[100, 180, 200])
    role_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(role_table)
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "Pour modifier le rôle d'un collaborateur, cliquez sur la ligne de l'utilisateur, sélectionnez 'Modifier le rôle' "
        "et choisissez la nouvelle valeur. La modification s'applique immédiatement lors de la prochaine action de l'utilisateur.",
        styles['GuideBody']
    ))

    # Section 5
    story.append(Paragraph("5. Gestion du Vivier de Formateurs", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Les formateurs doivent être référencés dans le <b>vivier (pool) de formateurs</b> avant de pouvoir être assignés à des sessions.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "Dans l'onglet <b>Formateurs</b>, vous pouvez ajouter une fiche de formateur en spécifiant ses compétences clés (ex: 'Docker, Kubernetes') "
        "et son type (Interne ou Externe). Cela permet aux RH de trouver le bon profil lors de la planification d'un cours.",
        styles['GuideBody']
    ))

    # Section 6
    story.append(Paragraph("6. Supervision & Planification de Sessions", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Bien que la planification soit principalement une tâche RH, l'administrateur a le pouvoir de surcharger, "
        "modifier ou supprimer des sessions actives en cas d'erreur de planification. "
        "Pour créer une session, sélectionnez la formation, affectez le formateur libre, définissez la date et la limite d'inscriptions.",
        styles['GuideBody']
    ))

    # Section 7
    story.append(Paragraph("7. Paramètres de Configuration Globaux & Toggles", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "L'onglet <b>Configuration</b> est le centre de pilotage fonctionnel de l'application.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Les Toggles d'activation de modules :</b><br/>"
        "• <b>Toggle Chatbot SkillBot :</b> Permet de désactiver globalement le chatbot si le microservice IA est en maintenance.<br/>"
        "• <b>Toggle Générateur PPTX :</b> Active/désactive le moteur de génération de documents PowerPoint pour les formateurs.<br/>"
        "• <b>Toggle OCR Certificats :</b> Active/désactive la reconnaissance automatique de certificats.",
        styles['GuideBody']
    ))

    # Section 8
    story.append(Paragraph("8. Dépannage Technique & Logs", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "En cas d'incident remonté par un utilisateur, l'administrateur doit vérifier la console d'audit "
        "dans l'onglet <b>Dashboard</b> pour identifier le code erreur HTTP ou l'action rejetée par Sentinel IA. "
        "Toutes les modifications de configuration sont datées et traçables.",
        styles['CalloutBox']
    ))


# =========================================================================
# 3. PORTAIL FORMATEUR
# =========================================================================
def generate_trainer_content(story, styles):
    story.append(Paragraph("Table des Matières", styles['CoverSubtitle']))
    toc = [
        "1. Le Rôle de Formateur sur SkillFlow AI",
        "2. Accueil & Réception des Propositions de Sessions",
        "3. Gestion de l'Agenda & Planning Personnel",
        "4. Module d'Émargement Numérique (Présences)",
        "5. Moteur d'IA Générative de Support de Cours PPTX",
        "6. Bibliothèque de Ressources Pédagogiques",
        "7. Statistiques, Satisfaction & Retours d'Expérience",
    ]
    for item in toc:
        story.append(Paragraph(f"• {item}", styles['GuideBodyBold']))
    story.append(PageBreak())

    # Section 1
    story.append(Paragraph("1. Le Rôle de Formateur sur SkillFlow AI", styles['CoverSubtitle']))
    story.append(Paragraph(
        "Le portail Formateur est l'espace de travail dédié aux animateurs de cours (internes ou externes). "
        "Ce portail simplifie la gestion logistique des cours, la prise de présence et la création "
        "de supports pédagogiques.",
        styles['GuideBody']
    ))

    # Section 2
    story.append(Paragraph("2. Accueil & Réception de Propositions", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Lorsqu'un Responsable RH planifie une session et vous assigne, vous recevez une notification dans votre onglet <b>Accueil</b>.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Interactions obligatoires :</b><br/>"
        "• <b>Accepter :</b> Valide votre participation. Le statut de la session passe à <i>PROGRAMMEE</i> et s'ouvre aux inscriptions des collaborateurs.<br/>"
        "• <b>Refuser :</b> Ouvre un formulaire où vous devez obligatoirement saisir le motif de votre indisponibilité. La session est alors annulée côté RH.",
        styles['GuideBody']
    ))

    # Section 3
    story.append(Paragraph("3. Gestion de l'Agenda & Planning Personnel", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "L'onglet <b>Planning</b> affiche un calendrier interactif regroupant vos sessions confirmées. "
        "Cliquez sur n'importe quel événement pour voir la liste des personnes inscrites et les détails de la salle ou le lien Teams.",
        styles['GuideBody']
    ))

    # Section 4
    story.append(Paragraph("4. Module d'Émargement Numérique (Présences)", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Plus besoin de feuilles de présence papier ! SkillFlow intègre un système d'émargement en temps réel.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Étapes le jour J :</b><br/>"
        "1. Ouvrez l'onglet <b>Présences</b> de la session concernée.<br/>"
        "2. Cochez <i>Présent</i> ou <i>Absent</i> pour chaque collaborateur inscrit.<br/>"
        "3. Cliquez sur <i>'Sauvegarder les présences'</i> pour enregistrer les données.<br/>"
        "4. Une fois le cours terminé, cliquez sur <i>'Clôturer la session'</i>. Cela déclenche la génération automatique "
        "des certificats pour les personnes présentes.",
        styles['GuideBody']
    ))

    # Section 5
    story.append(Paragraph("5. Moteur d'IA Générative de Support de Cours PPTX", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "SkillFlow propose un outil révolutionnaire d'aide à la conception de cours basé sur l'intelligence artificielle.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Comment générer votre support :</b><br/>"
        "1. Rendez-vous sur l'onglet <b>Générateur IA</b>.<br/>"
        "2. Saisissez le titre de votre thème (ex: 'Introduction aux conteneurs Docker').<br/>"
        "3. Sélectionnez le profil de cible (<b>Expert</b> pour un contenu technique poussé ou <b>Tuteur</b> pour un contenu vulgarisé et progressif).<br/>"
        "4. Cliquez sur 'Générer'. L'IA compile un fichier PPTX structuré contenant : le plan, le développement des slides et un QCM de fin de cours. "
        "Téléchargez-le en un clic pour y apporter vos ajustements.",
        styles['GuideBody']
    ))

    # Section 6
    story.append(Paragraph("6. Bibliothèque de Ressources Pédagogiques", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Dans l'onglet <b>Ressources</b>, vous pouvez téléverser des documents d'accompagnement (ex: PDFs, codes sources) "
        "ou insérer des liens utiles (vidéos, articles de blog). Ces fichiers deviennent instantanément visibles pour les apprenants inscrits à votre session.",
        styles['GuideBody']
    ))

    # Section 7
    story.append(Paragraph("7. Statistiques & Satisfaction", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Consultez l'onglet <b>Analytiques</b> pour observer votre taux d'assiduité moyen et les notes de satisfaction anonymes "
        "laissées par les participants à la fin de vos formations.",
        styles['CalloutBox']
    ))


# =========================================================================
# 4. PORTAIL RESPONSABLE RH
# =========================================================================
def generate_hr_content(story, styles):
    story.append(Paragraph("Table des Matières", styles['CoverSubtitle']))
    toc = [
        "1. Rôle Stratégique du Responsable RH",
        "2. Tableau de Bord Budgétaire & Power BI",
        "3. Processus d'Approbation N2 (Finances)",
        "4. Gestion du Catalogue Officiel de Formation",
        "5. Planification Globale des Sessions & Affectation",
        "6. Rapports de Synthèse IA Automatiques (n8n)",
    ]
    for item in toc:
        story.append(Paragraph(f"• {item}", styles['GuideBodyBold']))
    story.append(PageBreak())

    # Section 1
    story.append(Paragraph("1. Rôle Stratégique du Responsable RH", styles['CoverSubtitle']))
    story.append(Paragraph(
        "En tant que Responsable RH / L&D, vous êtes le garant financier et pédagogique de la formation chez Alight MEA. "
        "Votre portail vous permet d'allouer les budgets, de valider définitivement les demandes et de mesurer le ROI des apprentissages.",
        styles['GuideBody']
    ))

    # Section 2
    story.append(Paragraph("2. Tableau de Bord Budgétaire & Power BI", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "L'onglet <b>Budget</b> présente une jauge de consommation de l'enveloppe globale de formation de l'entreprise.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "Vous y trouverez également le lien vers le <b>Rapport Power BI Service</b> contenant des visualisations "
        "interactives avancées : répartition des dépenses par département, coût moyen par heure de formation et projection de dépenses de fin d'année.",
        styles['GuideBody']
    ))

    # Section 3
    story.append(Paragraph("3. Processus d'Approbation N2 (Finances)", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Lorsqu'une demande de formation est approuvée par un manager (N1), elle arrive dans votre file d'attente <b>Approbations</b>.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Logique de validation N2 :</b><br/>"
        "• Lorsque vous cliquez sur 'Valider', le système (BudgetService) effectue une soustraction dynamique sur l'enveloppe budgétaire "
        "du département de l'employé. Si le solde est suffisant, le statut passe à <i>'Validé'</i> et le budget est réservé. "
        "Si le solde est insuffisant, l'opération est refusée avec une alerte rouge.<br/>"
        "• En cas de rejet, un motif textuel explicatif est requis pour notifier le collaborateur.",
        styles['GuideBody']
    ))

    # Section 4
    story.append(Paragraph("4. Gestion du Catalogue Officiel de Formation", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "L'onglet <b>Gestion Catalogue</b> vous permet de créer de nouvelles fiches de formation (Titre, formateur par défaut, coût standard, domaine). "
        "Vous y gérez également les propositions soumises par les Managers (en statut <i>'En collecte'</i>). "
        "Approuvez-les pour les publier dans le catalogue général des employés.",
        styles['GuideBody']
    ))

    # Section 5
    story.append(Paragraph("5. Planification Globale de Sessions", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Pour lancer une session : cliquez sur 'Créer une session' dans l'onglet <b>Sessions</b>. Choisissez le cours validé, "
        "le formateur disponible dans le vivier, la date et la capacité. Une fois créée, le formateur reçoit une alerte "
        "pour accepter la session sur son planning.",
        styles['GuideBody']
    ))

    # Section 6
    story.append(Paragraph("6. Rapports de Synthèse IA Automatiques (n8n)", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Chaque semaine, un workflow automatisé n8n récupère les indicateurs clés et utilise l'IA (TinyLlama) "
        "pour rédiger un résumé analytique des formations suivies et de l'état du budget. "
        "Ce rapport vous est directement envoyé sur votre messagerie.",
        styles['CalloutBox']
    ))


# =========================================================================
# 5. PORTAIL MANAGER
# =========================================================================
def generate_manager_content(story, styles):
    story.append(Paragraph("Table des Matières", styles['CoverSubtitle']))
    toc = [
        "1. Rôle du Manager dans SkillFlow AI",
        "2. Approbations N1 des Demandes de l'Équipe",
        "3. Suivi Budgétaire du Département & Alertes",
        "4. Proposer des Formations au Catalogue",
        "5. Matrice des Talents 9-Box & Compétences",
    ]
    for item in toc:
        story.append(Paragraph(f"• {item}", styles['GuideBodyBold']))
    story.append(PageBreak())

    # Section 1
    story.append(Paragraph("1. Rôle du Manager dans SkillFlow AI", styles['CoverSubtitle']))
    story.append(Paragraph(
        "En tant que manager d'équipe, votre rôle est d'orienter vos collaborateurs vers les bonnes formations tout en "
        "contrôlant les dépenses. Votre portail regroupe vos outils de validation locale et de suivi de compétences.",
        styles['GuideBody']
    ))

    # Section 2
    story.append(Paragraph("2. Approbations N1 des Demandes", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Lorsqu'un membre de votre équipe soumet une demande, elle apparaît dans l'onglet <b>Approbations</b>.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Instructions de validation :</b><br/>"
        "• Examinez la justification métier saisie par le collaborateur.<br/>"
        "• <b>Approuver :</b> Envoie la demande aux RH pour validation budgétaire (N2).<br/>"
        "• <b>Rejeter :</b> Annule la demande. Vous devez obligatoirement saisir le motif du refus (ex: 'Priorité projets actuelle').",
        styles['GuideBody']
    ))

    # Section 3
    story.append(Paragraph("3. Suivi Budgétaire du Département & Alertes", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "L'onglet <b>Budget</b> affiche une jauge dynamique représentant le budget alloué par les RH à votre équipe pour l'année.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "<b>Seuils d'alertes automatiques (Power Automate) :</b><br/>"
        "• <b>Seuil 80% (Alerte Orange) :</b> Un email vous est envoyé pour vous inviter à prioriser les demandes.<br/>"
        "• <b>Seuil 100% (Alerte Rouge) :</b> Bloque toute nouvelle approbation de demande de formation pour votre équipe.",
        styles['GuideBody']
    ))

    # Section 4
    story.append(Paragraph("4. Proposer des Formations au Catalogue", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "Si vous identifiez un besoin récurrent non couvert par le catalogue actuel, utilisez l'onglet <b>Proposer une formation</b>. "
        "Remplissez les informations et soumettez-la. Le statut passe à <i>'En collecte'</i> en attente de publication par les RH.",
        styles['GuideBody']
    ))

    # Section 5
    story.append(Paragraph("5. Matrice des Talents 9-Box & Compétences", styles['GuideSectionTitle']))
    story.append(Paragraph(
        "L'onglet <b>Talents</b> présente la <b>Matrice 9-Box</b> de votre équipe.",
        styles['GuideBody']
    ))
    story.append(Paragraph(
        "Ce graphique interactif croise le Potentiel (axe X) et la Performance (axe Y) de vos collaborateurs. "
        "Il vous aide à cibler les besoins en formation : un haut potentiel ayant une performance moyenne sera "
        "orienté vers des formations d'accélération de compétences, tandis qu'un profil sous-performant recevra des actions correctives.",
        styles['CalloutBox']
    ))


def generate_all_guides():
    print("Generation des guides PDF enrichis pour SkillFlow...")
    
    # 1. Guide Employe
    build_pdf_document(
        "c:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\04_SPFx\\guides_pdf\\Guide_SkillFlow_Employee_Enhanced.pdf",
        "Guide de l'Apprenant",
        "Portail Employe - Base de Connaissances Utilisateur",
        generate_employee_content
    )
    print("[OK] Guide Employe genere.")

    # 2. Guide Administrateur
    build_pdf_document(
        "c:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\04_SPFx\\guides_pdf\\Guide_SkillFlow_Administrator_Enhanced.pdf",
        "Guide d'Administration Systeme",
        "Portail Administrateur - RBAC, Securite Sentinel & Live Sync",
        generate_admin_content
    )
    print("[OK] Guide Administrateur genere.")

    # 3. Guide Formateur
    build_pdf_document(
        "c:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\04_SPFx\\guides_pdf\\Guide_SkillFlow_Trainer_Enhanced.pdf",
        "Guide du Formateur & Animateur",
        "Portail Formateur - Emargement Numerique & Generateur de Slides IA",
        generate_trainer_content
    )
    print("[OK] Guide Formateur genere.")

    # 4. Guide RH
    build_pdf_document(
        "c:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\04_SPFx\\guides_pdf\\Guide_SkillFlow_HR_Enhanced.pdf",
        "Guide du Responsable RH / L&D",
        "Portail RH - Gestion Pedagogique & Controle Budgetaire N2",
        generate_hr_content
    )
    print("[OK] Guide RH genere.")

    # 5. Guide Manager
    build_pdf_document(
        "c:\\Users\\ASUS1\\Desktop\\PFE\\SKILLFLOW_IA_2026\\04_SPFx\\guides_pdf\\Guide_SkillFlow_Manager_Enhanced.pdf",
        "Guide du Manager d'Equipe",
        "Portail Manager - Approbations N1, Suivi de Performance & Matrice 9-Box",
        generate_manager_content
    )
    print("[OK] Guide Manager genere.")
    
    print("\n[OK] Tous les guides ont ete generes avec succes dans le dossier 'guides_pdf'.")


if __name__ == "__main__":
    generate_all_guides()
