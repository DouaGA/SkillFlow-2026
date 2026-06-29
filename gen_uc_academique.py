import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"
file_path = os.path.join(base_dir, "SkillFlow_UC_Academique.drawio")

actors = {
    "Employe": {"x": 100, "y": 250},
    "Manager": {"x": 100, "y": 550},
    "Formateur": {"x": 100, "y": 800},
    "Responsable_RH": {"x": 1150, "y": 400},
    "Administrateur": {"x": 1150, "y": 1050}
}

# (id, label, x, y, width, height)
# UML Strict: Verbs at the infinitive
ucs = [
    ("uc_cat", "Gerer le catalogue de formations", 300, 150, 280, 60),
    ("uc_dem", "Gerer les demandes de formation", 100, 350, 280, 60),
    ("uc_sess", "Gerer les sessions de formation", 500, 350, 280, 60),
    ("uc_budg", "Superviser le budget systeme", 100, 550, 280, 60),
    ("uc_eqp", "Gerer les equipes et talents", 500, 550, 280, 60),
    ("uc_prof", "Gerer les profils employes", 300, 750, 280, 60),
    ("uc_adm", "Administrer la plateforme", 300, 1050, 280, 60)
]

edges = [
    # Acteurs
    ("actor", "Employe", "uc_cat"),
    ("actor", "Employe", "uc_dem"),
    ("actor", "Employe", "uc_prof"),
    
    ("actor", "Manager", "uc_cat"),
    ("actor", "Manager", "uc_dem"),
    ("actor", "Manager", "uc_budg"),
    ("actor", "Manager", "uc_eqp"),
    ("actor", "Manager", "uc_sess"),
    
    ("actor", "Formateur", "uc_sess"),
    ("actor", "Formateur", "uc_eqp"),
    
    ("actor", "Responsable_RH", "uc_cat"),
    ("actor", "Responsable_RH", "uc_dem"),
    ("actor", "Responsable_RH", "uc_budg"),
    ("actor", "Responsable_RH", "uc_sess"),
    
    ("actor", "Administrateur", "uc_adm"),

    # <<include>> : the Base case requires the Included case. Arrow from Base to Included.
    ("include", "uc_dem", "uc_cat"),   # Pour gerer une demande, on consulte obligatoirement le catalogue
    ("include", "uc_sess", "uc_cat"),  # Gérer une session s'appuie obligatoirement sur une formation du catalogue
    ("include", "uc_dem", "uc_budg"),  # La validation des demandes inclut obligatoirement un check budgetaire
    
    # <<extend>> : the Extending case occurs optionally during the Base case. Arrow from Extending to Base.
    ("extend", "uc_dem", "uc_eqp"),    # Gerer les demandes vient s'etendre sur la gestion des talents par un Manager (il peut demander s'il veut)
    ("extend", "uc_sess", "uc_prof")   # Participer/Gerer les sessions s'etend sur la mise a jour des profils employes
]

xml = """<mxfile host="app.diagrams.net" agent="SkillFlow AI" version="21.1.2">
  <diagram id="academique" name="UML Strict (Académique)">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="2000" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="sys" value="Systeme SkillFlow IA" style="swimlane;whiteSpace=wrap;html=1;fillColor=#f5f5f5;fontColor=#333333;strokeColor=#666666;startSize=40;fontSize=18;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="250" y="40" width="800" height="1200" as="geometry" />
        </mxCell>
"""

# Render Actors
for actor_name, coords in actors.items():
    actor_id = f"act_{actor_name}"
    label_name = actor_name.replace("_", "\n") 
    xml += f"""
        <mxCell id="{actor_id}" value="{label_name}" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="{coords['x']}" y="{coords['y']}" width="50" height="100" as="geometry" />
        </mxCell>
"""

# Render Macro Modules (Use Cases as Verbs)
for uid, label, x, y, w, h in ucs:
    xml += f"""
        <mxCell id="{uid}" value="{label}" style="ellipse;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontStyle=1;fontSize=14;" parent="sys" vertex="1">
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
        <mxCell id="{uid}" value="&amp;lt;&amp;lt; include &amp;gt;&amp;gt;" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#111111;strokeColor=#111111;strokeWidth=1.5;rounded=1;" parent="sys" source="{source}" target="{target}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
    elif rel_type == "extend":
        xml += f"""
        <mxCell id="{uid}" value="&amp;lt;&amp;lt; extend &amp;gt;&amp;gt;" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#111111;strokeColor=#111111;strokeWidth=1.5;rounded=1;" parent="sys" source="{source}" target="{target}" edge="1">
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
