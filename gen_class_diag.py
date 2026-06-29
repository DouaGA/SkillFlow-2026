import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"
file_path = os.path.join(base_dir, "SkillFlow_Diagramme_Classe_Expert.drawio")

# Configuration des classes avec coordonnées optimisées (Disposition hiérarchique)
nodes = {
    # --- Classe de Base ---
    "Utilisateur": {
        "type": "abstract", "x": 650, "y": 80, "w": 220, "h": 140, "bg": "#e1d5e7",
        "attrs": ["# id_utilisateur: Entier", "# nom_complet: Chaine", "# courriel: Chaine", "# identifiant_azure_ad: Chaine"],
        "methods": ["+ seConnecter(): Booleen"]
    },
    "Notification": {
        "type": "class", "x": 950, "y": 80, "w": 220, "h": 140, "bg": "#fff2cc",
        "attrs": ["+ id_notif: Entier", "+ destinataire_id: Entier", "+ message: Chaine", "+ canal: Chaine", "+ date_envoi: Date"],
        "methods": ["+ envoyer(): Booleen"]
    },

    # --- Rôles & Héritiers ---
    "Administrateur": {
        "type": "class", "x": 50, "y": 280, "w": 200, "h": 140, "bg": "#e1d5e7",
        "attrs": ["+ admin_id: Entier"],
        "methods": ["+ creerUtilisateur(): void", "+ attribuerRole(): void", "+ consulterLogs(): void"]
    },
    "ResponsableRH": {
        "type": "class", "x": 300, "y": 280, "w": 220, "h": 160, "bg": "#e1d5e7",
        "attrs": ["+ rh_id: Entier"],
        "methods": ["+ allouerBudget(): void", "+ approuverDemandeN2(): void", "+ validerBudgetGlobal(): void", "+ publierAuCatalogue(): void"]
    },
    "ResponsableEquipe": {
        "type": "class", "x": 570, "y": 280, "w": 220, "h": 140, "bg": "#e1d5e7",
        "attrs": ["+ budget_equipe_dispo: Reel", "+ code_dept: Chaine"],
        "methods": ["+ validerDemandeN1(): void", "+ proposerFormation(): void"]
    },
    "Employe": {
        "type": "class", "x": 840, "y": 280, "w": 240, "h": 180, "bg": "#e1d5e7",
        "attrs": ["+ matricule_rh: Chaine", "+ poste: Chaine", "+ budget_restant: Reel"],
        "methods": ["+ soumettreDemande(id_formation): void", "+ consulterCatalogue(): Liste"]
    },
    "Formateur": {
        "type": "class", "x": 1130, "y": 280, "w": 240, "h": 140, "bg": "#e1d5e7",
        "attrs": ["+ specialites: Chaine"],
        "methods": ["+ accepterSession(): void", "+ refuserSession(): void", "+ validerPresence(): void"]
    },

    # --- Structures de l'Entreprise & Compétences ---
    "Departement": {
        "type": "class", "x": 200, "y": 520, "w": 200, "h": 100, "bg": "#f8cecc",
        "attrs": ["+ id_dept: Entier", "+ nom: Chaine"], "methods": []
    },
    "Equipe": {
        "type": "class", "x": 450, "y": 520, "w": 200, "h": 100, "bg": "#f8cecc",
        "attrs": ["+ id_equipe: Entier", "+ nom: Chaine"], "methods": []
    },

    "CompetenceEmploye": {
        "type": "class", "x": 1000, "y": 520, "w": 220, "h": 120, "bg": "#ffe6cc",
        "attrs": ["+ id_competence: Entier", "+ libelle: Chaine", "+ categorie_domaine: Chaine", "+ niveau_maitrise: Chaine"], "methods": []
    },

    # --- Budget, Catalogue & Sessions ---
    "BudgetFormation": {
        "type": "class", "x": 200, "y": 740, "w": 240, "h": 140, "bg": "#f8cecc",
        "attrs": ["+ id_budget: Entier", "+ annee: Entier", "+ montant_initial: Reel", "+ solde_restant: Reel"],
        "methods": ["+ verifierDisponibilite(montant): Booleen", "+ mettreAJourSolde(montant): void"]
    },
    "CatalogueFormation": {
        "type": "class", "x": 550, "y": 740, "w": 220, "h": 180, "bg": "#dae8fc",
        "attrs": ["+ id_formation: Entier", "+ titre: Chaine", "+ domaine: Chaine", "+ cout_estime: Reel", "+ statut: StatutFormation"],
        "methods": ["+ calculerROI(): Reel", "+ publier(): void"]
    },
    "Session": {
        "type": "class", "x": 850, "y": 740, "w": 220, "h": 160, "bg": "#d5e8d4",
        "attrs": ["+ id_session: Entier", "+ date_debut: Date", "+ capacite_max: Entier", "+ statut: StatutSession"],
        "methods": ["+ creer(): Booleen", "+ genererSupportsLLM(): void"]
    },
    "SessionParticipant": {
        "type": "class", "x": 1150, "y": 740, "w": 220, "h": 140, "bg": "#d5e8d4",
        "attrs": ["+ id_demande_session: Entier", "+ statut_acceptation: Chaine", "+ date_reponse: Date"],
        "methods": ["+ s_inscrire(): Booleen", "+ confirmerPresence(): void"]
    },

    # --- Workflow Demandes & Enums ---
    "DemandeFormation": {
        "type": "class", "x": 100, "y": 980, "w": 220, "h": 160, "bg": "#dae8fc",
        "attrs": ["+ id_demande: Entier", "+ cout_estime: Reel", "+ justification: Chaine", "+ statut: StatutDemande"],
        "methods": ["+ soumettre(): Booleen", "+ annuler(): void"]
    },
    "Approbation": {
        "type": "class", "x": 400, "y": 980, "w": 240, "h": 160, "bg": "#f8cecc",
        "attrs": ["+ id_approbation: Entier", "+ niveau_validateur: Chaine", "+ decision: Chaine", "+ motif_refus: Chaine", "+ date_decision: Date"],
        "methods": ["+ enregistrerDecision(decision, motif): void"]
    },
    "StatutDemande": {
        "type": "enum", "x": 700, "y": 980, "w": 150, "h": 110, "bg": "#fff2cc",
        "attrs": ["EN_ATTENTE_MANAGER", "EN_ATTENTE_RH", "APPROUVEE", "REJETEE"], "methods": []
    },
    "StatutFormation": {
        "type": "enum", "x": 900, "y": 980, "w": 150, "h": 100, "bg": "#fff2cc",
        "attrs": ["PROPOSEE", "VALIDEE", "REFUSEE"], "methods": []
    },
    "StatutSession": {
        "type": "enum", "x": 1100, "y": 980, "w": 150, "h": 110, "bg": "#fff2cc",
        "attrs": ["PROPOSEE", "PROGRAMMEE", "TERMINEE", "ANNULEE"], "methods": []
    }
}

# (source, target, src_card, tgt_card, relation_type)
edges = [
    # Relations d'Héritage
    ("Administrateur", "Utilisateur", "", "", "inheritance"),
    ("ResponsableRH", "Utilisateur", "", "", "inheritance"),
    ("ResponsableEquipe", "Utilisateur", "", "", "inheritance"),
    ("Employe", "Utilisateur", "", "", "inheritance"),
    ("Formateur", "Utilisateur", "", "", "inheritance"),

    # Notification
    ("Utilisateur", "Notification", "1", "0..*", "association"),

    # Relations d'Entreprise
    ("Employe", "Departement", "0..*", "1", "association"),
    ("Employe", "Equipe", "0..*", "1", "association"),
    ("ResponsableEquipe", "Equipe", "1", "1", "association"),
    ("ResponsableRH", "BudgetFormation", "1", "0..*", "association"),
    
    # Compétences et Certificats
    ("Employe", "CompetenceEmploye", "1", "0..*", "association"),

    
    # Catalogue & Formateur
    ("CatalogueFormation", "CompetenceEmploye", "1", "0..*", "association"),
    ("CatalogueFormation", "Formateur", "0..*", "1", "association"),
    
    # Sessions
    ("CatalogueFormation", "Session", "1", "0..*", "composition"),
    ("Session", "Formateur", "0..*", "1", "association"),
    
    # Inscriptions
    ("SessionParticipant", "Session", "0..*", "1", "association"),
    ("SessionParticipant", "Employe", "0..*", "1", "association"),
    
    # Demandes & Approbations
    ("Employe", "DemandeFormation", "1", "0..*", "association"),
    ("DemandeFormation", "CatalogueFormation", "0..*", "1", "association"),
    ("DemandeFormation", "Approbation", "1", "0..*", "association"),
    
    # Budget
    ("DemandeFormation", "BudgetFormation", "0..*", "1", "association"),
    ("Departement", "BudgetFormation", "1", "0..*", "association"),
    
    # Dépendances aux Énumérations
    ("DemandeFormation", "StatutDemande", "", "", "dependency"),
    ("CatalogueFormation", "StatutFormation", "", "", "dependency"),
    ("Session", "StatutSession", "", "", "dependency")
]

def generate_class_html(name, data):
    html = f"&lt;p style=&quot;margin:4px 0px 4px 0px;text-align:center;&quot;&gt;&lt;b&gt;"
    if data["type"] == "enum":
        html += "&amp;lt;&amp;lt; enumeration &amp;gt;&amp;gt;&lt;br&gt;"
    elif data["type"] == "abstract":
        html += "&amp;lt;&amp;lt; abstract &amp;gt;&amp;gt;&lt;br&gt;"
        
    html += f"{name}&lt;/b&gt;&lt;/p&gt;&lt;hr size=&quot;1&quot;/&gt;"
    
    html += "&lt;p style=&quot;margin:0px;margin-left:4px;&quot;&gt;"
    for attr in data["attrs"]:
        html += f"{attr}&lt;br&gt;"
    html += "&lt;/p&gt;"
    
    if data["type"] != "enum" and len(data["methods"]) > 0:
        html += "&lt;hr size=&quot;1&quot;/&gt;"
        html += "&lt;p style=&quot;margin:0px;margin-left:4px;&quot;&gt;"
        for method in data["methods"]:
            html += f"{method}&lt;br&gt;"
        html += "&lt;/p&gt;"
        
    return html

xml = """<mxfile host="app.diagrams.net" agent="SkillFlow AI" version="21.1.2">
  <diagram id="class_diag" name="Diagramme de Classe Global">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="2000" pageHeight="2000" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
"""

# Render Nodes
for cname, cdata in nodes.items():
    html_content = generate_class_html(cname, cdata)
    xml += f"""
        <mxCell id="{cname}" value="{html_content}" style="shape=rectangle;whiteSpace=wrap;html=1;align=left;verticalAlign=top;fillColor={cdata['bg']};strokeColor=#6c8ebf;spacingLeft=5;spacingRight=5;" parent="1" vertex="1">
          <mxGeometry x="{cdata['x']}" y="{cdata['y']}" width="{cdata['w']}" height="{cdata['h']}" as="geometry" />
        </mxCell>
"""

# Render Edges
idx = 0
for src, tgt, card_src, card_tgt, rel_type in edges:
    uid = f"edge_{idx}"
    idx += 1
    
    style = "html=1;strokeWidth=1.5;strokeColor=#111111;rounded=1;edgeStyle=orthogonalEdgeStyle;jumpStyle=arc;"
    
    if rel_type == "inheritance":
        style += "endArrow=block;endFill=0;endSize=16;"
    elif rel_type == "aggregation":
        style += "endArrow=none;startArrow=diamondThin;startFill=0;startSize=18;"
    elif rel_type == "composition":
        style += "endArrow=none;startArrow=diamondThin;startFill=1;startSize=18;"
    elif rel_type == "association":
        style += "endArrow=none;"
    elif rel_type == "dependency":
        style += "endArrow=open;dashed=1;endSize=8;"
        
    xml += f"""
        <mxCell id="{uid}" style="{style}" parent="1" source="{src}" target="{tgt}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
    
    # Render Cardinalities as edgeLabels if they exist
    if card_src:
        xml += f"""
        <mxCell id="lbl_src_{idx}" value="{card_src}" style="edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];fontSize=12;" parent="{uid}" vertex="1" connectable="0">
          <mxGeometry x="-0.85" y="15" relative="1" as="geometry">
            <mxPoint as="offset" />
          </mxGeometry>
        </mxCell>"""
    if card_tgt:
        xml += f"""
        <mxCell id="lbl_tgt_{idx}" value="{card_tgt}" style="edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];fontSize=12;" parent="{uid}" vertex="1" connectable="0">
          <mxGeometry x="0.85" y="15" relative="1" as="geometry">
            <mxPoint as="offset" />
          </mxGeometry>
        </mxCell>"""

xml += """
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""

with open(file_path, "w", encoding="utf-8") as f:
    f.write(xml)

print(f"Generated {file_path}")
