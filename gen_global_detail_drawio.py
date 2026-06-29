import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"
file_path = os.path.join(base_dir, "SkillFlow_Architecture_Globale_Detaillee.drawio")

modules = [
    ("Gestion de Formation", ["Consulter catalogue", "Rechercher formation", "Sélectionner session", "Envoyer demande", "Consulter statut", "Lancer formation", "Historique et dev.", "Profil de compétences"], ["Employé"]),
    ("Gestion Equipes et Talents", ["Visualiser équipe (9-Box)", "Proposer formation", "Valider demandes", "Montée en compétences"], ["Manager"]),
    ("Gestion de Session", ["Planifier session", "Assigner Formateur", "Gérer présences", "Clôturer session", "Évaluations"], ["Formateur", "RH"]),
    ("Gestion du Budget", ["Allouer budget", "Suivre consommation API", "Alertes surcoût", "Financement externe"], ["RH"]),
    ("Gestion AI + BI", ["Configurer moteur AI", "Dashboard BI", "Rapports ROI", "Plans carrières prédictifs"], ["Admin", "RH"]),
    ("Gestion Utilisateurs", ["Gérer comptes", "Assigner permissions", "Profils départements"], ["Admin"])
]

xml = """<mxfile host="app.diagrams.net" agent="SkillFlow AI" version="21.1.2">
  <diagram id="detailed_uc" name="Global Detaille">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="2000" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
"""

# Calculer la hauteur totale nécessaire pour le Swimlane
total_h = sum(max(1, len(subs)) * 70 for _, subs, _ in modules) + 150

xml += f"""
        <mxCell id="sys" value="Système SkillFlow IA (Modèle Global Détaillé avec Inclusions)" style="swimlane;whiteSpace=wrap;html=1;fillColor=#f5f5f5;fontColor=#333333;strokeColor=#666666;startSize=40;fontSize=16;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="250" y="40" width="850" height="{total_h}" as="geometry" />
        </mxCell>
"""

y_cursor = 80
mod_idx = 0

# Position dynamique des acteurs en fonction de la hauteur totale
actors_dict = {
    "Employé": {"x": 100, "y": 150},
    "Manager": {"x": 100, "y": 450},
    "Formateur": {"x": 100, "y": 750},
    "RH": {"x": 1180, "y": 600},
    "Admin": {"x": 1180, "y": 900}
}

for act_name, data in actors_dict.items():
    act_id = f"act_{act_name}"
    xml += f"""
        <mxCell id="{act_id}" value="{act_name}" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;" parent="1" vertex="1">
          <mxGeometry x="{data['x']}" y="{data['y']}" width="50" height="100" as="geometry" />
        </mxCell>
"""

for mod_name, subs, linked_actors in modules:
    mod_uc_id = f"mod_{mod_idx}"
    block_h = len(subs) * 70
    center_y = y_cursor + (block_h / 2) - 35
    
    # Ajout du Cas d'utilisation Global
    xml += f"""
        <mxCell id="{mod_uc_id}" value="{mod_name}" style="ellipse;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;fontStyle=1" parent="sys" vertex="1">
          <mxGeometry x="60" y="{center_y - 40}" width="200" height="70" as="geometry" />
        </mxCell>
"""

    # Lier les acteurs au Cas d'utilisation Global
    for act_name in linked_actors:
        act_id = f"act_{act_name}"
        xml += f"""
        <mxCell id="rel_{act_name}_{mod_idx}" style="edgeStyle=none;html=1;endArrow=none;endFill=0;strokeWidth=2;" parent="1" source="{act_id}" target="{mod_uc_id}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""

    # Ajout des sous-cas d'utilisation et de la relation <<include>>
    sub_y = y_cursor
    for sub_idx, sub_name in enumerate(subs):
        sub_id = f"sub_{mod_idx}_{sub_idx}"
        xml += f"""
        <mxCell id="{sub_id}" value="{sub_name}" style="ellipse;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;" parent="sys" vertex="1">
          <mxGeometry x="450" y="{sub_y - 40}" width="220" height="50" as="geometry" />
        </mxCell>
        <mxCell id="edge_{mod_idx}_{sub_idx}" value="" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=block;endFill=0;endSize=14;strokeColor=#000000;strokeWidth=1.5;rounded=0;" parent="sys" source="{sub_id}" target="{mod_uc_id}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
        sub_y += 70
        
    y_cursor += block_h + 40
    mod_idx += 1

xml += """
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""

with open(file_path, "w", encoding="utf-8") as f:
    f.write(xml)

print(f"Generated {file_path}")
