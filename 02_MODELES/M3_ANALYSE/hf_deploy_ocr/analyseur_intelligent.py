"""
FICHIER: analyseur_intelligent.py
ROLE: Analyseur intelligent qui s'adapte à tous types de documents
AUTEUR: [Votre Nom]
DATE: Février 2026
VERSION: 3.5 (Support complet: CV, Certificats, CIN, Passeports, Attestations)
"""

import os
import re
import pytesseract
import pdf2image
from PIL import Image
from datetime import datetime
from typing import Dict, Any, List, Optional

class AnalyseurIntelligent:
    """
    Analyseur universel qui s'adapte à tous les types de documents :
    - CV / Résumé (analyse complète multi-pages)
    - Certificats de formation (DataCamp, Scrum, etc.)
    - Cartes d'identité (CNI/CIN) avec support arabe
    - Passeports
    - Attestations
    """
    
    def __init__(self):
        print("="*70)
        print("🔄 INITIALISATION DE L'ANALYSEUR INTELLIGENT (v3.5)")
        print("="*70)
        
        # Configuration Tesseract
        if os.name == 'nt':  # Windows
            pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
            # Configuration Poppler (Windows uniquement)
            POPPLER_PATH = r'C:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026\poppler-25.12.0\Library\bin'
            os.environ['PATH'] = POPPLER_PATH + ';' + os.environ.get('PATH', '')
        else:
            # Linux (Docker / Hugging Face)
            # Les binaires sont installés dans le PATH standard via apt-get
            pytesseract.pytesseract.tesseract_cmd = 'tesseract'
        
        # Mots-clés pour détecter le type de document
        self.mots_cles = {
            'certificat': [
                'certificat', 'certificate', 'accomplishment', 'formation', 'training',
                'completed', 'completing', 'awarded', 'scrum', 'datacamp', 'coursera',
                'udemy', 'certification', 'examen', 'exam', 'réussite', 'successfully'
            ],
            'cv': [
                'cv', 'curriculum', 'vitae', 'resume', 'expérience', 'experience',
                'compétences', 'skills', 'formation', 'education', 'diplôme', 'degree',
                'profil', 'profile', 'emploi', 'job', 'travail', 'work', 'stage', 'internship',
                'développeur', 'developer', 'ingénieur', 'engineer', 'projets', 'projects'
            ],
            'cni': [
                # Mots-clés arabes pour CIN tunisienne
                'الاسم', 'المستشار', 'رقم الطلب', 'تاريخ الطلب', 'الموضوع',
                'عدد العطاءات', 'الكمية', 'الوزن', 'الوضع', 'الوقت', 'الجنسية',
                # Mots-clés français
                'carte nationale', 'identity card', 'cni', 'cin', 'identité',
                'identity', 'national ID', 'carte d\'identité', 'nationalité'
            ],
            'passeport': [
                'passeport', 'passport', 'passport number', 'nationalité', 'nationality',
                'date of birth', 'date de naissance', 'lieu de naissance', 'place of birth'
            ],
            'attestation': [
                'attestation', 'certifies', 'attests', 'déclare', 'declares',
                'atteste', 'confirm', 'confirme', 'présence', 'attendance'
            ]
        }
        
        # Organismes connus pour certificats
        self.organismes = [
            "DataCamp", "Scrum", "Microsoft", "Google", "Cisco", "Oracle",
            "IBM", "Amazon", "AWS", "LinkedIn", "Coursera", "Udemy",
            "OpenClassrooms", "Simplon", "AFPA", "CNED", "365 Data Science",
            "CDOSS", "9antra", "Udacity"
        ]
        
        # Compétences techniques pour CV
        self.mots_competences = [
            # Langages
            'Python', 'Java', 'JavaScript', 'TypeScript', 'C', 'C++', 'C#', 'PHP',
            'HTML', 'CSS', 'SQL', 'NoSQL', 'Bash', 'PowerShell',
            
            # Frameworks
            'Django', 'Flask', 'Spring Boot', 'Spring', 'Angular', 'React', 'Vue',
            'Node.js', 'Express', 'Bootstrap', 'Tailwind', 'jQuery',
            
            # Bases de données
            'PostgreSQL', 'MySQL', 'SQLite', 'MongoDB', 'Oracle', 'SQL Server',
            'MariaDB', 'Redis', 'Elasticsearch', 'PostGIS',
            
            # Outils
            'Git', 'GitHub', 'GitLab', 'Docker', 'Kubernetes', 'Jenkins',
            'JIRA', 'Trello', 'n8n', 'WireGuard', 'Postman', 'VS Code',
            
            # Cloud & DevOps
            'AWS', 'Azure', 'Google Cloud', 'GCP', 'Heroku', 'Netlify',
            'CI/CD', 'Pipeline', 'Terraform', 'Ansible',
            
            # Data & IA
            'Machine Learning', 'Deep Learning', 'IA', 'Data Science',
            'Pandas', 'NumPy', 'Matplotlib', 'Scikit-learn', 'TensorFlow',
            'PyTorch', 'Keras', 'NLP', 'Computer Vision', 'LLM', 'RAG',
            
            # Méthodologies
            'Agile', 'Scrum', 'Kanban', 'Waterfall', 'Business Model Canvas',
            'UML', 'Merise', 'Design Pattern', 'TDD', 'BDD',
            
            # Langues
            'Anglais', 'Français', 'Arabe', 'Espagnol', 'Allemand',
            
            # Bureautique
            'Excel', 'Word', 'PowerPoint', 'Outlook', 'Office'
        ]
        
        print("✅ Analyseur intelligent initialisé")
        print("="*70)
    
    # ============================================================
    # FONCTIONS DE BASE
    # ============================================================
    
    def extraire_texte(self, chemin_fichier: str) -> str:
        """Extrait le texte de TOUTES les pages d'un fichier"""
        print(f"\n📄 Analyse du fichier: {os.path.basename(chemin_fichier)}")
        
        try:
            texte_complet = ""
            
            if chemin_fichier.lower().endswith('.pdf'):
                print("   📄 Conversion PDF en images...")
                images = pdf2image.convert_from_path(chemin_fichier, dpi=300)
                print(f"   ✅ {len(images)} page(s) trouvée(s)")
                
                for i, image in enumerate(images):
                    print(f"   📄 Traitement page {i+1}/{len(images)}...")
                    max_size = (2000, 2000)
                    image.thumbnail(max_size, Image.Resampling.LANCZOS)
                    
                    texte_page = pytesseract.image_to_string(
                        image, 
                        lang='fra+eng+ara',
                        config='--psm 6 --oem 3'
                    )
                    
                    texte_complet += f"\n--- PAGE {i+1} ---\n{texte_page}\n"
            else:
                print("   🖼️ Chargement de l'image...")
                image = Image.open(chemin_fichier)
                max_size = (2000, 2000)
                image.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                texte_complet = pytesseract.image_to_string(
                    image, 
                    lang='fra+eng+ara',
                    config='--psm 6 --oem 3'
                )
            
            print(f"   ✅ Texte total extrait: {len(texte_complet)} caractères")
            return texte_complet
            
        except Exception as e:
            print(f"   ❌ Erreur: {str(e)}")
            return ""
    
    def detecter_type_document(self, texte: str) -> str:
        """Détecte le type de document basé sur le contenu"""
        texte_lower = texte.lower()
        
        # Vérifier d'abord si c'est une CIN basée sur les mots-clés arabes
        mots_arabes = ['الاسم', 'المستشار', 'رقم', 'تاريخ', 'الموضوع']
        if any(mot in texte for mot in mots_arabes):
            print(f"\n   ✅ Mots arabes détectés -> Type: CNI")
            return 'cni'
        
        # Sinon, utiliser le système de scores
        scores = {type_doc: 0 for type_doc in self.mots_cles}
        
        for type_doc, mots in self.mots_cles.items():
            for mot in mots:
                if mot in texte_lower:
                    scores[type_doc] += 1
        
        print("\n   📊 Scores de détection:")
        for type_doc, score in scores.items():
            if score > 0:
                print(f"      - {type_doc}: {score}")
        
        type_detecte = max(scores, key=scores.get)
        score_max = scores[type_detecte]
        
        if score_max == 0:
            print("   ❓ Type de document non détecté")
            return "inconnu"
        
        print(f"   ✅ Type détecté: {type_detecte.upper()} (score: {score_max})")
        return type_detecte
    
    # ============================================================
    # ANALYSEUR DE CV
    # ============================================================
    
    def extraire_nom_prenom_cv(self, lignes: List[str]) -> Dict[str, str]:
        """Extraction du nom/prénom depuis un CV"""
        resultat = {'nom': None, 'prenom': None}
        
        if not lignes:
            return resultat
        
        # Chercher dans les 10 premières lignes
        mots_exclus = ['génie', 'logiciel', 'téléphone', 'email', 'adresse', 
                      'linkedin', 'profil', 'compétences', 'expérience', 
                      'formation', 'page', '---', 'cv', 'curriculum']
        
        for i, ligne in enumerate(lignes[:10]):
            ligne = ligne.strip()
            
            # Ignorer les lignes qui contiennent des mots exclus
            if any(mot in ligne.lower() for mot in mots_exclus):
                continue
            
            # Vérifier si ça ressemble à un nom (2-3 mots, pas trop long)
            mots = ligne.split()
            if 2 <= len(mots) <= 3 and len(ligne) < 50 and len(ligne) > 5:
                # Compter les majuscules
                majuscules = sum(1 for c in ligne if c.isalpha() and c.isupper())
                total_lettres = sum(1 for c in ligne if c.isalpha())
                
                if total_lettres > 0 and (majuscules / total_lettres > 0.3 or ligne.isupper()):
                    resultat['prenom'] = mots[0].capitalize()
                    resultat['nom'] = ' '.join(mots[1:]).capitalize()
                    print(f"   ✅ Nom trouvé (ligne {i+1}): {resultat['prenom']} {resultat['nom']}")
                    return resultat
        
        return resultat
    
    def extraire_infos_cv(self, texte: str) -> Dict[str, Any]:
        """Extraction complète pour un CV (avec support multi-pages)"""
        print("\n   📝 Mode: Curriculum Vitae (Analyse complète multi-pages)")
        
        # Découper en lignes
        lignes = [l.strip() for l in texte.split('\n') if l.strip()]
        
        print(f"\n   📋 {len(lignes)} lignes totales extraites")
        
        infos = {
            'type_document': 'cv',
            'nom': None,
            'prenom': None,
            'titre': None,
            'email': None,
            'telephone': None,
            'adresse': None,
            'linkedin': None,
            'profil': None,
            'competences': [],
            'experiences': [],
            'formations': [],
            'projets': [],
            'certifications': [],
            'langues': [],
            'interets': []
        }
        
        # 1. NOM ET PRÉNOM
        nom_info = self.extraire_nom_prenom_cv(lignes)
        infos.update(nom_info)
        
        # 2. TITRE (souvent ligne 1 ou 2)
        if lignes and not infos['titre']:
            for ligne in lignes[:3]:
                if 'Génie' in ligne or 'Logiciel' in ligne or 'Ingénieur' in ligne:
                    infos['titre'] = ligne
                    print(f"   ✅ Titre trouvé: {ligne}")
                    break
        
        # 3. EMAIL
        pattern_email = r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
        match = re.search(pattern_email, texte)
        if match:
            infos['email'] = match.group(1)
            print(f"   ✅ Email: {infos['email']}")
        
        # 4. TÉLÉPHONE
        pattern_tel = r'(\d{8})'
        match = re.search(pattern_tel, texte)
        if match:
            infos['telephone'] = match.group(1)
            print(f"   ✅ Téléphone: {infos['telephone']}")
        
        # 5. ADRESSE
        pattern_adresse = r'Adresse:?\s*([^\n]+)'
        match = re.search(pattern_adresse, texte, re.IGNORECASE)
        if match:
            infos['adresse'] = match.group(1).strip()
            print(f"   ✅ Adresse: {infos['adresse']}")
        
        # 6. LINKEDIN
        pattern_linkedin = r'LinkedIn:?\s*([^\n]+)'
        match = re.search(pattern_linkedin, texte, re.IGNORECASE)
        if match:
            infos['linkedin'] = match.group(1).strip()
            print(f"   ✅ LinkedIn: {infos['linkedin']}")
        
        # 7. PROFIL
        pattern_profil = r'Profil\s*\n(.*?)(?=\n\s*\n|\n[A-Z]|$)'
        match = re.search(pattern_profil, texte, re.IGNORECASE | re.DOTALL)
        if match:
            profil = match.group(1).strip().replace('\n', ' ')
            infos['profil'] = profil[:200] + '...' if len(profil) > 200 else profil
            print(f"   ✅ Profil trouvé")
        
        # 8. COMPÉTENCES
        competences_trouvees = []
        for mot in self.mots_competences:
            if re.search(r'\b' + re.escape(mot) + r'\b', texte, re.IGNORECASE):
                competences_trouvees.append(mot)
        
        infos['competences'] = sorted(list(set(competences_trouvees)))
        if infos['competences']:
            print(f"   ✅ Compétences: {len(infos['competences'])} trouvées")
        
        # 9. EXPÉRIENCES PROFESSIONNELLES
        pattern_exp = r'(Développeuse[^\n]+(?:[^\n]+\n?){0,4})'
        experiences = re.findall(pattern_exp, texte, re.IGNORECASE)
        if experiences:
            infos['experiences'] = [exp.strip() for exp in experiences if exp.strip()]
            print(f"   ✅ Expériences: {len(infos['experiences'])} trouvées")
        
        # 10. FORMATIONS ACADÉMIQUES
        pattern_formation = r'(Septembre \d{4}[^\n]+\n?[^\n]+)'
        formations = re.findall(pattern_formation, texte)
        if formations:
            infos['formations'] = [f.strip() for f in formations if f.strip()]
            print(f"   ✅ Formations: {len(infos['formations'])} trouvées")
        
        # 11. PROJETS
        pattern_projet = r'([A-Z][A-Z_]+ - [^\n]+(?:[^\n]+\n?){0,3})'
        projets = re.findall(pattern_projet, texte)
        if projets:
            # Filtrer pour ne garder que les vrais projets
            vrais_projets = []
            for p in projets:
                if any(key in p for key in ['BALADIA', 'PFA', 'Remarq', 'Projet']):
                    vrais_projets.append(p.strip())
            infos['projets'] = vrais_projets
            if vrais_projets:
                print(f"   ✅ Projets: {len(vrais_projets)} trouvés")
        
        # 12. CERTIFICATIONS (PAGE 2)
        if "--- PAGE 2 ---" in texte:
            page2 = texte.split("--- PAGE 2 ---")[1]
            
            if "Certifications" in page2:
                certif_section = page2.split("Certifications")[1].split("Engagement")[0].split("Langues")[0]
                certifs = re.findall(r'[•\-]\s*([^\n]+(?:DataCamp|365|CDOSS|9antra|Udacity|Coursera|Udemy|Deep Learning|IoT)[^\n]*)', certif_section)
                if certifs:
                    infos['certifications'] = [c.strip() for c in certifs if c.strip()]
                    print(f"   ✅ Certifications trouvées (page 2): {len(infos['certifications'])}")
        
        # 13. LANGUES (PAGE 2)
        if "--- PAGE 2 ---" in texte:
            page2 = texte.split("--- PAGE 2 ---")[1]
            if "Langues" in page2:
                langues_section = page2.split("Langues")[1].split("Centres")[0].split("Engagement")[0]
                langues = re.findall(r'([A-Za-zÀ-ÿ]+):?\s*([A-Za-zÀ-ÿ\s\(\)]+)', langues_section)
                if langues:
                    infos['langues'] = [f"{l[0].capitalize()}: {l[1].strip()}" for l in langues]
                    print(f"   ✅ Langues trouvées: {len(infos['langues'])}")
        
        # 14. CENTRES D'INTÉRÊT (PAGE 2)
        if "--- PAGE 2 ---" in texte:
            page2 = texte.split("--- PAGE 2 ---")[1]
            if "Centres d'Intérêt" in page2:
                interets_section = page2.split("Centres d'Intérêt")[1].split("\n\n")[0]
                infos['interets'] = interets_section.strip().replace('\n', ', ')
                print(f"   ✅ Centres d'intérêt trouvés")
        
        return infos
    
    # ============================================================
    # ANALYSEUR DE CERTIFICATS
    # ============================================================
    
    def extraire_infos_certificat(self, texte: str) -> Dict[str, Any]:
        """Extraction pour un certificat de formation"""
        print("\n   📚 Mode: Certificat de formation")
        
        infos = {
            'type_document': 'certificat',
            'nom': None,
            'prenom': None,
            'formation': None,
            'organisme': None,
            'date_obtention': None,
            'note': None,
            'certificat_id': None,
            'duree': None
        }
        
        # 1. NOM ET PRÉNOM
        patterns_nom = [
            r'AWARDED TO\s*([A-Za-zÀ-ÿ\s]+)',
            r'certify that\s*([A-Za-zÀ-ÿ\s]+)',
            r'This is to certify that\s*([A-Za-zÀ-ÿ\s]+)',
            r'Nom[:\s]*([A-Za-zÀ-ÿ\s]+)',
            r'Prénom[:\s]*([A-Za-zÀ-ÿ\s]+)'
        ]
        
        for pattern in patterns_nom:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                nom_complet = match.group(1).strip()
                parties = nom_complet.split()
                if len(parties) >= 2:
                    infos['prenom'] = parties[0]
                    infos['nom'] = ' '.join(parties[1:])
                else:
                    infos['nom'] = nom_complet
                print(f"   ✅ Nom trouvé: {nom_complet}")
                break
        
        # 2. FORMATION
        patterns_formation = [
            r'COMPLETING\s*([A-Za-zÀ-ÿ\s]+)',
            r'FOR SUCCESSFULLY COMPLETING\s*([A-Za-zÀ-ÿ\s]+)',
            r'certification exam for\s*([A-Za-zÀ-ÿ\s]+)',
            r'Formation[:\s]*([A-Za-zÀ-ÿ\s]+)',
            r'Course[:\s]*([A-Za-zÀ-ÿ\s]+)'
        ]
        
        for pattern in patterns_formation:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                infos['formation'] = match.group(1).strip()
                print(f"   ✅ Formation: {infos['formation']}")
                break
        
        # 3. ORGANISME
        for org in self.organismes:
            if org.lower() in texte.lower():
                infos['organisme'] = org
                print(f"   ✅ Organisme: {org}")
                break
        
        # 4. DATE
        patterns_date = [
            r'Granted Date\s*:?\s*([A-Za-z]+\s+\d{1,2},?\s*\d{4})',
            r'COMPLETED ON\s*:?\s*([A-Za-z]+\s+\d{1,2},?\s*\d{4})',
            r'Date\s*:?\s*(\d{2}[/-]\d{2}[/-]\d{4})',
            r'(\d{2}[/-]\d{2}[/-]\d{4})'
        ]
        
        for pattern in patterns_date:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                infos['date_obtention'] = match.group(1) if match.groups() else match.group(0)
                print(f"   ✅ Date: {infos['date_obtention']}")
                break
        
        # 5. NOTE
        pattern_note = r'(\d{1,3}\s*%)'
        match = re.search(pattern_note, texte)
        if match:
            infos['note'] = match.group(1)
            print(f"   ✅ Note: {infos['note']}")
        
        # 6. ID CERTIFICAT
        pattern_id = r'[#]\s*(\d+)'
        match = re.search(pattern_id, texte)
        if match:
            infos['certificat_id'] = match.group(1)
            print(f"   ✅ ID: {infos['certificat_id']}")
        
        # 7. DURÉE
        pattern_duree = r'(\d+)\s*(HRS?|hours|heures)'
        match = re.search(pattern_duree, texte, re.IGNORECASE)
        if match:
            infos['duree'] = match.group(1) + ' ' + match.group(2)
            print(f"   ✅ Durée: {infos['duree']}")
        
        return infos
    
    # ============================================================
    # ANALYSEUR DE CARTE D'IDENTITÉ (CIN)
    # ============================================================
    
    def extraire_infos_cni(self, texte: str) -> Dict[str, Any]:
        """Extraction pour une carte d'identité (CIN)"""
        print("\n   🆔 Mode: Carte d'identité (Analyse améliorée)")
        
        # Découper en lignes
        lignes = [l.strip() for l in texte.split('\n') if l.strip()]
        
        print("\n   📋 Lignes extraites de la CIN:")
        for i, ligne in enumerate(lignes):
            print(f"      {i+1}: {repr(ligne)}")
        
        infos = {
            'type_document': 'cni',
            'numero_carte': None,
            'informations_complementaires': []
        }
        
        # 1. NUMÉRO DE CARTE (séquence de chiffres)
        pattern_num = r'(\d{8,})'
        match = re.search(pattern_num, texte)
        if match:
            infos['numero_carte'] = match.group(1)
            print(f"   ✅ Numéro carte trouvé: {infos['numero_carte']}")
        
        # 2. EXTRAIRE TOUS LES CHAMPS ARABES
        champs_arabes = [
            'الاسم', 'المستشار', 'رقم الطلب', 'تاريخ الطلب', 'الموضوع',
            'عدد العطاءات', 'الكمية', 'الوزن', 'الوضع', 'الوقت'
        ]
        
        for champ in champs_arabes:
            # Chercher le champ suivi de sa valeur
            pattern = champ + r'\s*:?\s*([^\n]+)'
            match = re.search(pattern, texte)
            if match:
                valeur = match.group(1).strip()
                if valeur:
                    # Traduire le nom du champ pour l'affichage
                    nom_champ = {
                        'الاسم': 'nom',
                        'المستشار': 'conseiller',
                        'رقم الطلب': 'numero_demande',
                        'تاريخ الطلب': 'date_demande',
                        'الموضوع': 'sujet',
                        'عدد العطاءات': 'nb_soumissions',
                        'الكمية': 'quantite',
                        'الوزن': 'poids',
                        'الوضع': 'statut',
                        'الوقت': 'temps'
                    }.get(champ, champ)
                    
                    infos[nom_champ] = valeur
                    print(f"   ✅ Champ arabe trouvé: {champ} -> {valeur}")
        
        # 3. SI RIEN N'A ÉTÉ TROUVÉ, AU MOINS GARDER LE TEXTE BRUT
        if len(infos) <= 2:  # Seulement 'type_document' et peut-être 'numero_carte'
            infos['texte_brut'] = texte[:200] + '...' if len(texte) > 200 else texte
            print(f"   ℹ️ Aucun champ structuré trouvé, texte brut conservé")
        
        return infos
    
    # ============================================================
    # ANALYSEUR DE PASSEPORT
    # ============================================================
    
    def extraire_infos_passeport(self, texte: str) -> Dict[str, Any]:
        """Extraction pour un passeport"""
        print("\n   🛂 Mode: Passeport")
        
        infos = {
            'type_document': 'passeport',
            'nom': None,
            'prenom': None,
            'numero_passeport': None,
            'nationalite': None,
            'date_naissance': None,
            'lieu_naissance': None,
            'date_expiration': None,
            'autorite': None
        }
        
        # 1. NUMÉRO DE PASSEPORT (lettres + chiffres)
        pattern_num = r'([A-Z]{1,2}[0-9]{5,7})'
        match = re.search(pattern_num, texte)
        if match:
            infos['numero_passeport'] = match.group(1)
            print(f"   ✅ Numéro passeport: {infos['numero_passeport']}")
        
        # 2. NOM ET PRÉNOM
        patterns_nom = [
            r'(?:Nom|Surname|Name)[\s:]*([A-Za-zÀ-ÿ\s]+)',
            r'(?:Prénom|Given name)[\s:]*([A-Za-zÀ-ÿ\s]+)'
        ]
        
        for pattern in patterns_nom:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                if not infos['nom']:
                    infos['nom'] = match.group(1).strip()
                    print(f"   ✅ Nom: {infos['nom']}")
                else:
                    infos['prenom'] = match.group(1).strip()
                    print(f"   ✅ Prénom: {infos['prenom']}")
        
        # 3. DATE DE NAISSANCE
        pattern_date = r'(\d{2}[/-]\d{2}[/-]\d{4})'
        match = re.search(pattern_date, texte)
        if match:
            infos['date_naissance'] = match.group(1)
            print(f"   ✅ Date naissance: {infos['date_naissance']}")
        
        # 4. NATIONALITÉ
        pattern_nat = r'(?:Nationalité|Nationality)[\s:]*([A-Za-zÀ-ÿ]+)'
        match = re.search(pattern_nat, texte, re.IGNORECASE)
        if match:
            infos['nationalite'] = match.group(1).strip()
            print(f"   ✅ Nationalité: {infos['nationalite']}")
        
        return infos
    
    # ============================================================
    # ANALYSEUR D'ATTESTATION
    # ============================================================
    
    def extraire_infos_attestation(self, texte: str) -> Dict[str, Any]:
        """Extraction pour une attestation"""
        print("\n   📜 Mode: Attestation")
        
        infos = {
            'type_document': 'attestation',
            'nom': None,
            'prenom': None,
            'type_attestation': None,
            'date': None,
            'signataire': None,
            'organisme': None
        }
        
        # 1. NOM
        patterns_nom = [
            r'(?:Nom|Nom du participant)[\s:]*([A-Za-zÀ-ÿ\s]+)',
            r'(?:Prénom)[\s:]*([A-Za-zÀ-ÿ\s]+)',
            r'atteste que\s*([A-Za-zÀ-ÿ\s]+)'
        ]
        
        for pattern in patterns_nom:
            match = re.search(pattern, texte, re.IGNORECASE)
            if match:
                if not infos['nom']:
                    infos['nom'] = match.group(1).strip()
                else:
                    infos['prenom'] = match.group(1).strip()
        
        if infos['nom'] or infos['prenom']:
            print(f"   ✅ Nom trouvé")
        
        # 2. DATE
        pattern_date = r'(\d{2}[/-]\d{2}[/-]\d{4})'
        match = re.search(pattern_date, texte)
        if match:
            infos['date'] = match.group(1)
            print(f"   ✅ Date: {infos['date']}")
        
        # 3. TYPE D'ATTESTATION
        if 'présence' in texte.lower():
            infos['type_attestation'] = 'Attestation de présence'
        elif 'travail' in texte.lower() or 'emploi' in texte.lower():
            infos['type_attestation'] = 'Attestation de travail'
        elif 'scolarité' in texte.lower() or 'scolaire' in texte.lower():
            infos['type_attestation'] = 'Attestation de scolarité'
        
        if infos['type_attestation']:
            print(f"   ✅ Type: {infos['type_attestation']}")
        
        return infos
    
    # ============================================================
    # FONCTION PRINCIPALE D'ANALYSE
    # ============================================================
    
    def analyser(self, chemin_fichier: str) -> Dict[str, Any]:
        """Analyse complète avec détection automatique"""
        print("\n" + "="*80)
        print(f"🔍 ANALYSE INTELLIGENTE: {os.path.basename(chemin_fichier)}")
        print("="*80)
        
        # 1. Extraire le texte
        texte = self.extraire_texte(chemin_fichier)
        if not texte:
            return {
                'success': False,
                'erreur': "Impossible d'extraire le texte",
                'fichier': os.path.basename(chemin_fichier)
            }
        
        # Afficher un extrait de la page 2 si elle existe
        if "--- PAGE 2 ---" in texte:
            print("\n📄 Extrait de la PAGE 2:")
            page2_start = texte.find("--- PAGE 2 ---") + 14
            page2_end = texte.find("--- PAGE 3 ---") if "--- PAGE 3 ---" in texte else len(texte)
            page2_texte = texte[page2_start:min(page2_start + 500, page2_end)]
            print(page2_texte)
            print("...")
        
        # 2. Détecter le type
        type_doc = self.detecter_type_document(texte)
        
        # 3. Analyser selon le type
        if type_doc == 'cv':
            infos = self.extraire_infos_cv(texte)
        elif type_doc == 'certificat':
            infos = self.extraire_infos_certificat(texte)
        elif type_doc == 'cni':
            infos = self.extraire_infos_cni(texte)
        elif type_doc == 'passeport':
            infos = self.extraire_infos_passeport(texte)
        elif type_doc == 'attestation':
            infos = self.extraire_infos_attestation(texte)
        else:
            infos = {
                'type_document': type_doc,
                'message': 'Type de document non supporté',
                'texte_brut': texte[:500] + '...'
            }
        
        # 4. Calculer la confiance
        champs_trouves = sum(1 for v in infos.values() if v and v != [] and v != {})
        total_champs = len(infos)
        confiance = round(champs_trouves / total_champs, 2) if total_champs > 0 else 0
        
        # 5. Résultat final
        resultat = {
            'success': True,
            'fichier': os.path.basename(chemin_fichier),
            'type_document': type_doc,
            'date_analyse': datetime.now().isoformat(),
            'confiance': confiance,
            'statut': 'automatique' if confiance >= 0.2 else 'a_valider',
            'informations': infos
        }
        
        # 6. Affichage final
        print("\n" + "="*80)
        print("📊 RÉSULTAT DE L'ANALYSE")
        print("="*80)
        print(f"📁 Fichier: {resultat['fichier']}")
        print(f"🏷️ Type: {resultat['type_document']}")
        print(f"📊 Confiance: {resultat['confiance']*100:.0f}%")
        print(f"⚡ Statut: {resultat['statut']}")
        
        print("\n📋 INFORMATIONS EXTRAITES:")
        print("-" * 60)
        
        for champ, valeur in infos.items():
            if champ == 'type_document':
                continue
                
            if valeur:
                if isinstance(valeur, list):
                    if len(valeur) > 0:
                        print(f"\n  ▶️ {champ.upper()} ({len(valeur)}) :")
                        for i, item in enumerate(valeur[:5]):
                            print(f"     {i+1}. {item[:80]}{'...' if len(item) > 80 else ''}")
                        if len(valeur) > 5:
                            print(f"     ... et {len(valeur)-5} autre(s)")
                else:
                    print(f"\n  ▶️ {champ}: {valeur}")
            else:
                if champ not in ['type_document']:
                    print(f"\n  ⚠️ {champ}: Non détecté")
        
        return resultat
    
    def analyser_batch(self, dossier: str):
        """Analyse tous les fichiers d'un dossier"""
        if not os.path.exists(dossier):
            print(f"Dossier non trouvé: {dossier}")
            return
        
        fichiers = [f for f in os.listdir(dossier) 
                   if f.lower().endswith(('.pdf', '.jpg', '.jpeg', '.png'))]
        
        print(f"\n📁 {len(fichiers)} fichier(s) trouvé(s) dans {dossier}")
        
        resultats = []
        for fichier in fichiers:
            chemin = os.path.join(dossier, fichier)
            resultat = self.analyser(chemin)
            resultats.append({
                'fichier': fichier,
                'type': resultat['type_document'],
                'confiance': resultat['confiance']
            })
            print("\n" + "="*80)
        
        # Résumé du batch
        print("\n" + "="*80)
        print("📊 RÉSUMÉ DU BATCH")
        print("="*80)
        for r in resultats:
            print(f"   • {r['fichier']}: {r['type']} (confiance: {r['confiance']*100:.0f}%)")
        
        return resultats


# ============================================================
# TEST RAPIDE
# ============================================================
if __name__ == "__main__":
    import sys
    
    analyseur = AnalyseurIntelligent()
    
    if len(sys.argv) > 1:
        # Analyser le fichier passé en argument
        resultat = analyseur.analyser(sys.argv[1])
        
        # Sauvegarder le résultat en JSON
        try:
            import json
            with open('dernier_analyse.json', 'w', encoding='utf-8') as f:
                # Créer une version JSON-serializable
                resultat_json = {
                    'success': resultat['success'],
                    'fichier': resultat['fichier'],
                    'type_document': resultat['type_document'],
                    'confiance': resultat['confiance'],
                    'statut': resultat['statut'],
                    'informations': {}
                }
                
                # Convertir les valeurs pour JSON
                for k, v in resultat['informations'].items():
                    if isinstance(v, set):
                        resultat_json['informations'][k] = list(v)
                    elif isinstance(v, (str, int, float, bool, type(None))):
                        resultat_json['informations'][k] = v
                    elif isinstance(v, list):
                        resultat_json['informations'][k] = [str(item) for item in v]
                    else:
                        resultat_json['informations'][k] = str(v)
                
                json.dump(resultat_json, f, indent=2, ensure_ascii=False)
            print(f"\n💾 Résultat sauvegardé dans dernier_analyse.json")
        except Exception as e:
            print(f"\n⚠️ Impossible de sauvegarder le JSON: {e}")
            
    else:
        print("\n" + "="*80)
        print("🔍 ANALYSEUR INTELLIGENT - MODE BATCH")
        print("="*80)
        print("\n📋 Utilisation:")
        print("   python analyseur_intelligent.py \"chemin/vers/fichier\"")
        print("\n   Exemples:")
        print("   • python analyseur_intelligent.py \"CV (2).pdf\"")
        print("   • python analyseur_intelligent.py \"certificat.pdf\"")
        print("   • python analyseur_intelligent.py \"CIN.png\"")
        print("   • python analyseur_intelligent.py \"passeport.jpg\"")
        
        # Analyser le dossier de test par défaut
        dossier_test = "certificats_test"
        if os.path.exists(dossier_test):
            analyseur.analyser_batch(dossier_test)
        else:
            print(f"\n❌ Dossier '{dossier_test}' non trouvé")