import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"
file_path = os.path.join(base_dir, "SkillFlow_UC_Final_Expert.drawio")

boundary_h = 1350

actors = {
    "Employé": 150,
    "Manager": 420,
    "Formateur": 700,
    "RH": 950,
    "Admin": 1200
}

# (id, label, x, y, width, height)
nodes = [
    # EMPLOYE
    ("uc_cat", "Consulter le Catalogue de Formation", 80, 120, 200, 60),
    ("uc_suiv", "Gérer Profil de Compétences\n(Certifications)", 80, 200, 200, 60),

    # REQUESTS (Employé + Manager)
    ("uc_req", "Gérer les Demandes & Propositions", 80, 350, 200, 60),
    ("uc_req_1", "Soumettre Demande Employé", 450, 260, 200, 50),
    ("uc_req_2", "Proposer Formation au Catalogue", 450, 330, 200, 50),
    ("uc_req_3", "Valider demande d'équipe", 450, 400, 200, 50),

    # EQUIPE (Manager)
    ("uc_eqp", "Gérer son Équipe", 80, 520, 200, 60),
    ("uc_bud_eqp", "Gérer le budget de l'équipe", 450, 480, 200, 50),
    ("uc_mat_eqp", "Analyser Matrice 9-Box", 450, 550, 200, 50),

    # SESSIONS (Formateur)
    ("uc_sess_anim", "Animer les sessions assignées", 80, 700, 200, 60),
    ("uc_appel", "Gérer les présences", 450, 660, 200, 50),
    ("uc_clot", "Clôturer la session", 450, 740, 200, 50),

    # RH
    ("uc_sess_rh", "Organiser les Sessions de Formation", 80, 850, 200, 60),
    ("uc_ass_form", "Planifier & Assigner Formateur", 450, 850, 200, 50),
    
    ("uc_val_rh", "Gérer Approbations RH (Finale)", 80, 930, 200, 60),
    ("uc_val_rh_ext", "Vérifier Budget Global", 450, 930, 200, 50),

    ("uc_dash", "Superviser Analytiques & Budget", 80, 1020, 200, 60),

    # ADMIN
    ("uc_adm", "Administrer Plateforme", 80, 1200, 200, 60),
    ("uc_adm_usr", "Gérer Utilisateurs", 450, 1160, 200, 50),
    ("uc_adm_param", "Gérer Paramètres Généraux", 450, 1240, 200, 50),
]

edges = [
    # Actor Links
    ("actor", "Employé", "uc_cat"),
    ("actor", "Employé", "uc_suiv"),
    ("actor", "Employé", "uc_req"),
    
    ("actor", "Manager", "uc_cat"),
    ("actor", "Manager", "uc_req"),
    ("actor", "Manager", "uc_eqp"),
    
    ("actor", "Formateur", "uc_sess_anim"),
    
    ("actor", "RH", "uc_sess_rh"),
    ("actor", "RH", "uc_val_rh"),
    ("actor", "RH", "uc_dash"),
    
    ("actor", "Admin", "uc_adm"),

    # Generalizations (Solid link, empty block pointing from Child to Parent)
    ("generalization", "uc_req_1", "uc_req"),
    ("generalization", "uc_req_2", "uc_req"),
    ("generalization", "uc_req_3", "uc_req"),
    
    ("generalization", "uc_bud_eqp", "uc_eqp"),
    
    ("generalization", "uc_appel", "uc_sess_anim"),
    ("generalization", "uc_clot", "uc_sess_anim"),
    
    ("generalization", "uc_ass_form", "uc_sess_rh"),
    
    ("generalization", "uc_adm_usr", "uc_adm"),
    ("generalization", "uc_adm_param", "uc_adm"),

    # Includes (Dashed link, open arrow pointing from Parent to Child <<include>>)
    ("include", "uc_eqp", "uc_mat_eqp"),

    # Extends (Dashed link, open arrow pointing from Extending Child to Base Parent <<extend>>)
    ("extend", "uc_req_1", "uc_cat"),      # Demander depuiis le catalogue
    ("extend", "uc_val_rh_ext", "uc_val_rh") # Verification est une extension conditionnelle lors de la validation
]

xml = """<mxfile host="app.diagrams.net" agent="SkillFlow AI" version="21.1.2">
  <diagram id="final_expert" name="Use Case Expert">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="2000" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="sys" value="Système SkillFlow IA (Vue Architecture Globale Avancée)" style="swimlane;whiteSpace=wrap;html=1;fillColor=#f5f5f5;fontColor=#333333;strokeColor=#666666;startSize=40;fontSize=16;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="250" y="40" width="700" height="1300" as="geometry" />
        </mxCell>
"""

# Render Actors
for actor_name, y_pos in actors.items():
    safe_name = actor_name.replace(" ", "_").replace("é", "e").replace("È", "E").replace("'", "")
    actor_id = f"act_{safe_name}"
    xml += f"""
        <mxCell id="{actor_id}" value="{actor_name}" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;" parent="1" vertex="1">
          <mxGeometry x="100" y="{y_pos}" width="50" height="100" as="geometry" />
        </mxCell>
"""

# Render Nodes
for uid, label, x, y, w, h in nodes:
    # Colors logic based on x position
    fill = "#dae8fc" if x < 200 else "#d5e8d4"
    stroke = "#6c8ebf" if x < 200 else "#82b366"
    fontStyle = "fontStyle=1;" if x < 200 else ""
    xml += f"""
        <mxCell id="{uid}" value="{label}" style="ellipse;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};{fontStyle}" parent="sys" vertex="1">
          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />
        </mxCell>
"""

# Render Edges
idx = 0
for rel_type, source, target in edges:
    uid = f"edge_{idx}"
    idx += 1
    
    if rel_type == "actor": # Simple straight line
        xml += f"""
        <mxCell id="{uid}" style="edgeStyle=none;html=1;endArrow=none;endFill=0;strokeWidth=1.5;strokeColor=#333333;" parent="1" source="act_{source}" target="{target}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
    elif rel_type == "generalization":
        xml += f"""
        <mxCell id="{uid}" value="" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=block;endFill=0;endSize=16;strokeColor=#000000;strokeWidth=1.5;rounded=0;" parent="sys" source="{source}" target="{target}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
    elif rel_type == "include":
        xml += f"""
        <mxCell id="{uid}" value="&amp;lt;&amp;lt; include &amp;gt;&amp;gt;" style="edgeStyle=none;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#666666;" parent="sys" source="{source}" target="{target}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
    elif rel_type == "extend":
        xml += f"""
        <mxCell id="{uid}" value="&amp;lt;&amp;lt; extend &amp;gt;&amp;gt;" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#666666;rounded=1;" parent="sys" source="{source}" target="{target}" edge="1">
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
