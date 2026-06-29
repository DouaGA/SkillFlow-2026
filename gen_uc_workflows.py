import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"
file_path = os.path.join(base_dir, "SkillFlow_UC_Final_Workflow.drawio")

boundary_h = 1600

actors = {
    "Employe": 200,
    "Manager": 550,
    "Formateur": 850,
    "Responsable_RH": 1150,
    "Admin": 1450
}

# (id, label, x, y, width, height)
# Using `x` for horizontal placement to show chronological workflow or dependency
nodes = [
    # EMPLOYE
    ("uc_cat", "Consulter le Catalogue de Formations", 80, 150, 220, 60),
    ("uc_req_emp", "Soumettre une demande de formation", 400, 150, 240, 60), 
    ("uc_prof", "Gerer son profil de competences", 80, 250, 220, 60),
    ("uc_cert", "Telecharger ses certifications", 400, 250, 240, 60),

    # MANAGER
    ("uc_team", "Suivre l evolution de l equipe", 80, 480, 220, 60),
    ("uc_budg_man", "Superviser le budget aloue", 80, 560, 220, 60),
    ("uc_val_man", "Evaluer les demandes de formation", 400, 560, 240, 60), # Workflow 1
    ("uc_prop_man", "Proposer des ajouts au catalogue", 400, 480, 240, 60), # Workflow 2

    # FORMATEUR
    ("uc_sess_form", "Visualiser son emploi du temps", 80, 800, 220, 60),
    ("uc_pres", "Declarer les presences", 400, 800, 240, 60),
    ("uc_clot", "Cloturer la session", 400, 880, 240, 60),

    # RH
    ("uc_dash", "Superviser le Tableau de bord Analytique", 80, 1080, 220, 60),
    ("uc_val_req_rh", "Approbation RH Finale (Demandes)", 400, 1160, 240, 60), # Workflow 1 End
    ("uc_val_prop_rh", "Validation des propositions catalogue", 400, 1080, 240, 60), # Workflow 2 End
    ("uc_org", "Organiser et planifier les sessions", 80, 1220, 220, 60),
    ("uc_budg_rh", "Gerer le budget entreprise", 400, 1220, 240, 60),

    # ADMIN
    ("uc_usr", "Gerer les utilisateurs", 80, 1400, 220, 60),
    ("uc_roles", "Gerer les roles et acces", 400, 1400, 240, 60),
    ("uc_ai", "Configurer les parametres IA", 400, 1480, 240, 60),
]

edges = [
    # Acteurs
    ("actor", "Employe", "uc_cat"),
    ("actor", "Employe", "uc_req_emp"),
    ("actor", "Employe", "uc_prof"),
    ("actor", "Employe", "uc_cert"),
    
    ("actor", "Manager", "uc_team"),
    ("actor", "Manager", "uc_budg_man"),
    ("actor", "Manager", "uc_val_man"),
    ("actor", "Manager", "uc_prop_man"),

    ("actor", "Formateur", "uc_sess_form"),
    ("actor", "Formateur", "uc_pres"),
    ("actor", "Formateur", "uc_clot"),

    ("actor", "Responsable_RH", "uc_dash"),
    ("actor", "Responsable_RH", "uc_val_req_rh"),
    ("actor", "Responsable_RH", "uc_val_prop_rh"),
    ("actor", "Responsable_RH", "uc_org"),
    ("actor", "Responsable_RH", "uc_budg_rh"),

    ("actor", "Admin", "uc_usr"),
    ("actor", "Admin", "uc_roles"),
    ("actor", "Admin", "uc_ai"),

    # Dependencies / Workflows (Includes / Extends)
    # Extends (Child extends Parent context) -> target points to the base use case it extends
    ("extend", "uc_req_emp", "uc_cat"), # On demande generalement apres avoir consulte

    # Workflow 1 : Demande de formation
    ("include", "uc_val_man", "uc_req_emp"), # Pour evaluer, il faut traiter la demande
    ("include", "uc_val_req_rh", "uc_val_man"), # L'approbation RH depend de l'evaluation manager N1

    # Workflow 2 : Proposition au catalogue
    ("include", "uc_val_prop_rh", "uc_prop_man"), # L'approbation RH catalog depend de la proposition

    # Autres liaisons
    ("extend", "uc_budg_man", "uc_val_man"), # Evaluer demande peut verifier budget
    ("include", "uc_org", "uc_val_req_rh"), # On planifie une session car il y a eu une demande validee
    ("extend", "uc_clot", "uc_sess_form"), # Cloturer est une suite de la session
    ("include", "uc_clot", "uc_pres"), # Cloturer implique que les presences sont faites
    ("extend", "uc_cert", "uc_clot"), # Certificats dispo car session cloturee

    ("include", "uc_dash", "uc_budg_rh"), # Le dashboard inclut les donnees budgetaires
    ("include", "uc_roles", "uc_usr"), # On gere les roles via les utilisateurs
]

xml = """<mxfile host="app.diagrams.net" agent="SkillFlow AI" version="21.1.2">
  <diagram id="valorisant" name="Architecture Orientee Workflows">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="2000" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="sys" value="Systeme SkillFlow IA (Vue Workflows Metier Croises)" style="swimlane;whiteSpace=wrap;html=1;fillColor=#f5f5f5;fontColor=#333333;strokeColor=#666666;startSize=40;fontSize=16;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="250" y="40" width="700" height="1540" as="geometry" />
        </mxCell>
"""

# Render Actors
for actor_name, y_pos in actors.items():
    actor_id = f"act_{actor_name}"
    label_name = actor_name.replace("_", " ") # Pour l'affichage RH propre
    xml += f"""
        <mxCell id="{actor_id}" value="{label_name}" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;" parent="1" vertex="1">
          <mxGeometry x="100" y="{y_pos}" width="50" height="100" as="geometry" />
        </mxCell>
"""

# Render Nodes
for uid, label, x, y, w, h in nodes:
    # Color coding conceptually (Left = Exploratory, Right = Executory/Workflows)
    fill = "#dae8fc" if x < 200 else "#ffe6cc"
    stroke = "#6c8ebf" if x < 200 else "#d79b00"
    xml += f"""
        <mxCell id="{uid}" value="{label}" style="ellipse;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};fontStyle=1" parent="sys" vertex="1">
          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />
        </mxCell>
"""

# Render Edges
idx = 0
for rel_type, source, target in edges:
    uid = f"edge_{idx}"
    idx += 1
    
    if rel_type == "actor":
        xml += f"""
        <mxCell id="{uid}" style="edgeStyle=none;html=1;endArrow=none;endFill=0;strokeWidth=1.5;strokeColor=#333333;" parent="1" source="act_{source}" target="{target}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
    elif rel_type == "include":
        xml += f"""
        <mxCell id="{uid}" value="&amp;lt;&amp;lt; include &amp;gt;&amp;gt;" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#111111;strokeColor=#111111;rounded=1;" parent="sys" source="{source}" target="{target}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
    elif rel_type == "extend":
        xml += f"""
        <mxCell id="{uid}" value="&amp;lt;&amp;lt; extend &amp;gt;&amp;gt;" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#111111;strokeColor=#111111;rounded=1;" parent="sys" source="{source}" target="{target}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""

xml += """
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""

with open(file_path, "w", encoding="utf-8") as f:
    f.write(xml)

print(f"Generated {file_path}")
