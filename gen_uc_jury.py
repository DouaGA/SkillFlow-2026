import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"
file_path = os.path.join(base_dir, "SkillFlow_UC_Methode_Jury.drawio")

# Liste des acteurs et leur position Y
actors = {
    "Employe": 150,
    "Manager": 350,
    "Formateur": 550,
    "Responsable_RH": 750,
    "Administrateur": 950
}

# (id, label, y, connected_actors, includes_auth, extra_rels)
# extra_rels = list of (type, target_id) 
# type = "include" or "extend"
actions = [
    ("uc_cat", "Consulter le catalogue\ndes formations", 80, ["Employe"], True, []),
    ("uc_dem", "Soumettre une demande\nde formation", 160, ["Employe"], True, [("extend", "uc_cat")]),
    ("uc_prof", "Gerer son profil\nde competences", 240, ["Employe"], True, []),
    
    ("uc_eqp", "Gerer les equipes\net talents", 320, ["Manager", "Formateur"], True, []),
    ("uc_val1", "Traiter les demandes\nd'equipe (N1)", 400, ["Manager"], True, []),
    ("uc_prop", "Proposer des formations\nau catalogue", 480, ["Manager"], True, []),
    
    ("uc_sess", "Organiser les sessions\nde formation", 560, ["Manager", "Formateur", "Responsable_RH"], True, []),
    ("uc_eval", "Evaluer les apprentissages", 640, ["Formateur"], True, [("extend", "uc_sess")]),
    
    ("uc_val2", "Approuver les requetes\n(N2 RH)", 720, ["Responsable_RH"], True, [("include", "uc_val1")]),
    ("uc_budg", "Superviser le budget\nalloue", 800, ["Manager", "Responsable_RH"], True, []),
    ("uc_dash", "Superviser les tableaux\nde bord", 880, ["Manager", "Responsable_RH"], True, []),
    
    ("uc_usr", "Administrer les comptes\nutilisateurs", 960, ["Administrateur"], True, []),
    ("uc_par", "Configurer les parametres\nsysteme", 1040, ["Administrateur"], True, [])
]

# Coordonnées globales
auth_x = 750
auth_y = 560

boundary_w = 900
boundary_h = 1150

xml = """<mxfile host="app.diagrams.net" agent="SkillFlow AI" version="21.1.2">
  <diagram id="diag_jury" name="UML Jury (Authentification Focus)">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="2000" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="sys" value="Systeme SkillFlow IA" style="swimlane;whiteSpace=wrap;html=1;fillColor=#f5f5f5;fontColor=#333333;strokeColor=#666666;startSize=40;fontSize=18;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="250" y="40" width="{}" height="{}" as="geometry" />
        </mxCell>
        <!-- Noeud Central Auth -->
        <mxCell id="uc_auth" value="S'authentifier" style="ellipse;whiteSpace=wrap;html=1;fillColor=#fff2cc;strokeColor=#d6b656;fontStyle=1;fontSize=16;" parent="sys" vertex="1">
          <mxGeometry x="600" y="520" width="180" height="80" as="geometry" />
        </mxCell>
""".format(boundary_w, boundary_h)

# 1. Render Actors
for actor, y_pos in actors.items():
    label = actor.replace("_", "\n")
    xml += f"""
        <mxCell id="act_{actor}" value="{label}" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="100" y="{y_pos}" width="50" height="100" as="geometry" />
        </mxCell>
"""

# 2. Render Functional Use Cases
for uid, label, uc_y, _, _, _ in actions:
    # All nodes on the left side of the boundary aligned
    xml += f"""
        <mxCell id="{uid}" value="{label}" style="ellipse;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontStyle=1;fontSize=13;" parent="sys" vertex="1">
          <mxGeometry x="100" y="{uc_y}" width="220" height="60" as="geometry" />
        </mxCell>
"""

idx = 0
# 3. Render Edges (Associations to Actors)
for uid, label, uc_y, connected_actors, includes_auth, extra_rels in actions:
    # Actor associations (Straight line)
    for act in connected_actors:
        xml += f"""
        <mxCell id="edge_{idx}" style="edgeStyle=none;html=1;endArrow=none;endFill=0;strokeWidth=1.5;strokeColor=#333333;" parent="1" source="act_{act}" target="{uid}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
        idx += 1
        
    # Include Auth Association
    if includes_auth:
        xml += f"""
        <mxCell id="edge_{idx}" value="&amp;lt;&amp;lt; include &amp;gt;&amp;gt;" style="edgeStyle=none;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#111111;strokeColor=#111111;strokeWidth=1.5;" parent="sys" source="{uid}" target="uc_auth" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
        idx += 1
        
    # Extra Relations
    for rel_type, target_id in extra_rels:
        # Include: Points from Base (source) to Included (target)
        # Extend: Points from Extending (source) to Base (target)
        xml += f"""
        <mxCell id="edge_{idx}" value="&amp;lt;&amp;lt; {rel_type} &amp;gt;&amp;gt;" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#111111;strokeColor=#111111;strokeWidth=1.5;rounded=1;curved=1;" parent="sys" source="{uid}" target="{target_id}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
        idx += 1

xml += """
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""

with open(file_path, "w", encoding="utf-8") as f:
    f.write(xml)

print(f"Generated {file_path}")
