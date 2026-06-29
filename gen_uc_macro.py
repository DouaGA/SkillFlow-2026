import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"
file_path = os.path.join(base_dir, "SkillFlow_UC_Macro_Modules.drawio")

boundary_h = 1300

actors = {
    "Employe": {"x": 100, "y": 250},
    "Manager": {"x": 100, "y": 550},
    "Formateur": {"x": 100, "y": 800},
    "Responsable_RH": {"x": 1150, "y": 400},
    "Admin": {"x": 1150, "y": 1050}
}

# (id, label, x, y, width, height)
# Vertical Stack inside the Boundary (Boundary X=250, Width=800)
modules = [
    ("m_cat", "Gestion du Catalogue de Formations", 300, 150, 260, 80),
    ("m_dem", "Gestion des Demandes de Formation", 100, 350, 260, 80),
    ("m_sess", "Gestion des Sessions", 500, 350, 260, 80),
    ("m_budg", "Gestion du Budget", 100, 550, 260, 80),
    ("m_eqp", "Gestion des Equipes et Talents", 500, 550, 260, 80),
    ("m_prof", "Gestion des Profils Employes", 300, 750, 260, 80),
    ("m_adm", "Administration\n(Parametres, Users, Roles, Logs)", 300, 1050, 260, 80)
]

edges = [
    # Acteurs <-> Modules (selon les directives de l'utilisateur)
    ("actor", "Employe", "m_cat"),
    ("actor", "Employe", "m_dem"),
    ("actor", "Employe", "m_prof"),
    
    ("actor", "Manager", "m_cat"),
    ("actor", "Manager", "m_dem"),
    ("actor", "Manager", "m_budg"),
    ("actor", "Manager", "m_eqp"),
    ("actor", "Manager", "m_sess"),
    
    ("actor", "Formateur", "m_sess"),
    ("actor", "Formateur", "m_eqp"),
    
    ("actor", "Responsable_RH", "m_cat"),
    ("actor", "Responsable_RH", "m_dem"),
    ("actor", "Responsable_RH", "m_budg"),
    ("actor", "Responsable_RH", "m_sess"),
    
    ("actor", "Admin", "m_adm"),

    # Liaisons "Includes" (Flèche du module Parent vers le module Requis)
    # L'utilisateur : "entre gestion session faut qu avant ca avoir une formation donc la gestion de formation c est includes"
    ("include", "m_sess", "m_cat"), 
    ("include", "m_dem", "m_cat"),   # Toute demande implique de piocher dans le catalogue
    ("include", "m_dem", "m_budg"),  # Gerer les demandes de formation inclut une dimension budgetaire
    
    # Liaisons "Extends" (Flèche du module Optionnel vers le module de Base)
    ("extend", "m_eqp", "m_dem"),    # La gestion des talents peut occasionner/etendre vers des demandes de formation
    ("extend", "m_sess", "m_prof")   # La cloture d'une session etend le profil de l'employe (Certificats/Skills)
]

xml = """<mxfile host="app.diagrams.net" agent="SkillFlow AI" version="21.1.2">
  <diagram id="macro_modules" name="Architecture Macro Modules">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="2000" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="sys" value="Systeme Global SkillFlow IA (Macro Modules)" style="swimlane;whiteSpace=wrap;html=1;fillColor=#f5f5f5;fontColor=#333333;strokeColor=#666666;startSize=40;fontSize=18;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="250" y="40" width="800" height="1200" as="geometry" />
        </mxCell>
"""

# Render Actors
for actor_name, coords in actors.items():
    actor_id = f"act_{actor_name}"
    label_name = actor_name.replace("_", " ") 
    xml += f"""
        <mxCell id="{actor_id}" value="{label_name}" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;" parent="1" vertex="1">
          <mxGeometry x="{coords['x']}" y="{coords['y']}" width="50" height="100" as="geometry" />
        </mxCell>
"""

# Render Macro Modules
for uid, label, x, y, w, h in modules:
    # Use distinct bold design for these giant modules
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
        <mxCell id="{uid}" style="edgeStyle=none;html=1;endArrow=none;endFill=0;strokeWidth=2;strokeColor=#333333;" parent="1" source="act_{source}" target="{target}" edge="1">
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
