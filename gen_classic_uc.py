import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"
file_path = os.path.join(base_dir, "SkillFlow_UC_Methodologie_Exacte.drawio")

diagram_data = [
    ("Admin", [
        ("Gérer accès et rôles", ["include_auth"]),
        ("Paramétrer le système", ["include_auth"]),
        ("Configurer le Moteur IA", ["include_auth"])
    ]),
    ("Manager", [
        ("Consulter matrice 9-Box", ["include_auth"]),
        ("Proposer une formation", ["include_auth"]),
        ("Valider les demandes", ["include_auth"])
    ]),
    ("Employé", [
        ("Consulter le catalogue", ["include_auth"]),
        ("Rechercher formation", ["extend_to:Consulter le catalogue"]), # extend relation points FROM chercher TO consulter
        ("Envoyer demande d'inscription", ["include_auth"]),
        ("Suivre son parcours de compétences", ["include_auth"])
    ]),
    ("Formateur", [
        ("Faire l'appel (Présences)", ["include_auth"]),
        ("Évaluer les participants", ["include_auth"]),
        ("Clôturer la session", ["include_auth"])
    ]),
    ("Responsable RH", [
        ("Planifier une session", ["include_auth"]),
        ("Assigner formateur et salle", ["include_auth"]),
        ("Gérer budget formations", ["include_auth"]),
        ("Consulter Dashboard BI & AI", ["include_auth"])
    ]),
]

xml = """<mxfile host="app.diagrams.net" agent="SkillFlow AI" version="21.1.2">
  <diagram id="uc_method" name="Use Case Methodo Exacte">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="2000" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
"""

total_ucs = sum(len(ucs) for _, ucs in diagram_data)
boundary_h = total_ucs * 75 + 100
boundary_y = 60

xml += f"""
        <mxCell id="sys" value="Système SkillFlow IA" style="swimlane;whiteSpace=wrap;html=1;fillColor=#f5f5f5;fontColor=#333333;strokeColor=#666666;startSize=40;fontSize=16;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="250" y="{boundary_y}" width="800" height="{boundary_h}" as="geometry" />
        </mxCell>
"""

# S'authentifier
shared_auth_y = (boundary_h / 2) - 40
xml += f"""
        <mxCell id="uc_auth" value="S'authentifier" style="ellipse;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontStyle=1" parent="sys" vertex="1">
          <mxGeometry x="550" y="{shared_auth_y}" width="200" height="80" as="geometry" />
        </mxCell>
"""

y_cursor = 80
uc_id_counter = 0

uc_map = {} # label -> id

# 1st Pass: create nodes
nodes_xml = ""
edges_xml = ""

for actor_name, ucs in diagram_data:
    # Sanitation de l'ID pour XML (pas d'accents ni d'espaces)
    safe_name = actor_name.replace(" ", "_").replace("é", "e").replace("È", "E").replace("'", "")
    actor_id = f"act_{safe_name}"
    
    actor_center_y = boundary_y + y_cursor + ((len(ucs) * 75) / 2) - 50
    
    # ACTOR
    nodes_xml += f"""
        <mxCell id="{actor_id}" value="{actor_name}" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;" parent="1" vertex="1">
          <mxGeometry x="100" y="{actor_center_y}" width="50" height="100" as="geometry" />
        </mxCell>
"""

    for label, rels in ucs:
        uc_id = f"uc_{uc_id_counter}"
        uc_map[label] = uc_id
        
        # UC NODE
        nodes_xml += f"""
        <mxCell id="{uc_id}" value="{label}" style="ellipse;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;" parent="sys" vertex="1">
          <mxGeometry x="80" y="{y_cursor}" width="240" height="50" as="geometry" />
        </mxCell>
"""
        # LINK ACTOR -> UC
        edges_xml += f"""
        <mxCell id="rel_{actor_id}_{uc_id}" style="edgeStyle=none;html=1;endArrow=none;endFill=0;strokeWidth=1.5;strokeColor=#333333;" parent="1" source="{actor_id}" target="{uc_id}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
        for rel in rels:
            if rel == "include_auth":
                edges_xml += f"""
        <mxCell id="inc_{uc_id}" value="&amp;lt;&amp;lt; include &amp;gt;&amp;gt;" style="edgeStyle=none;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#666666;" parent="sys" source="{uc_id}" target="uc_auth" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
        y_cursor += 75
        uc_id_counter += 1

# 2nd Pass: Extends relations
uc_id_counter = 0
for actor_name, ucs in diagram_data:
    for label, rels in ucs:
        uc_id = f"uc_{uc_id_counter}"
        for rel in rels:
            if rel.startswith("extend_to:"):
                target_label = rel.split("extend_to:")[1]
                target_id = uc_map.get(target_label)
                if target_id:
                    edges_xml += f"""
        <mxCell id="ext_{uc_id}_{target_id}" value="&amp;lt;&amp;lt; extend &amp;gt;&amp;gt;" style="edgeStyle=none;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#666666;" parent="sys" source="{uc_id}" target="{target_id}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
        uc_id_counter += 1

xml += nodes_xml + edges_xml

xml += """
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""

with open(file_path, "w", encoding="utf-8") as f:
    f.write(xml)

print(f"Generated {file_path}")
