import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"

def create_drawio(filename, tab_name, actor, module_name, global_uc, sub_ucs, actors=None):
    if actors is None:
        actors = [actor]
        
    xml = f"""<mxfile host="app.diagrams.net" modified="2024-04-18T00:00:00.000Z" agent="SkillFlow AI" version="21.1.2" type="device">
  <diagram id="sprint_diag" name="{tab_name}">
    <mxGraphModel dx="1422" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1169" pageHeight="827" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
"""
    
    # Boundary
    h = 100 + len(sub_ucs) * 70
    xml += f"""
        <mxCell id="sys" value="{module_name}" style="swimlane;whiteSpace=wrap;html=1;fillColor=#f5f5f5;fontColor=#333333;strokeColor=#666666;startSize=30;" parent="1" vertex="1">
          <mxGeometry x="300" y="40" width="400" height="{h + 50}" as="geometry" />
        </mxCell>
        
        <mxCell id="uc_global" value="{global_uc}" style="ellipse;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;" parent="sys" vertex="1">
          <mxGeometry x="100" y="60" width="200" height="60" as="geometry" />
        </mxCell>
"""
    # Sub UCs
    y_pos = 140
    for i, suc in enumerate(sub_ucs):
        xml += f"""
        <mxCell id="suc{i}" value="{suc}" style="ellipse;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;" parent="sys" vertex="1">
          <mxGeometry x="100" y="{y_pos}" width="200" height="50" as="geometry" />
        </mxCell>
        <mxCell id="edge{i}" value="&lt;i&gt;&amp;lt;&amp;lt; inclut &amp;gt;&amp;gt;&lt;/i&gt;" style="edgeStyle=none;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#000000;" parent="sys" source="uc_global" target="suc{i}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""
        y_pos += 70

    # Actors
    act_y = 60 + h//3
    for j, a in enumerate(actors):
        act_x = 100 if j % 2 == 0 else 750
        xml += f"""
        <mxCell id="act{j}" value="{a}" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;" parent="1" vertex="1">
          <mxGeometry x="{act_x}" y="{act_y + (j*100) - 50}" width="50" height="100" as="geometry" />
        </mxCell>
        <mxCell id="rel{j}" style="edgeStyle=none;html=1;endArrow=none;endFill=0;strokeWidth=2;" parent="1" source="act{j}" target="uc_global" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""

    xml += """
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""
    with open(os.path.join(base_dir, filename), "w", encoding="utf-8") as f:
        f.write(xml)

# Sprint 1
create_drawio("Sprint1_Gestion_Formation.drawio", "Sprint 1", "Employé", "Gestion Formation", "Gestion de Formation Globale", [
    "Consulter le catalogue", "Rechercher une formation", "Sélectionner une session", 
    "Envoyer une demande", "Statut / Recevoir acceptation", "Lancer la formation", 
    "Suivre historique et dev.", "Gérer profil de compétences"
])

# Sprint 2
create_drawio("Sprint2_Equipes_Talents.drawio", "Sprint 2", "Manager", "Gestion Equipes et Talents", "Gestion Globale Equipes", [
    "Visualiser l'équipe / Matrice 9-Box", "Proposer une formation à un employé", 
    "Valider les demandes d'équipe", "Suivre la montée en compétences"
])

# Sprint 3
create_drawio("Sprint3_Gestion_Session.drawio", "Sprint 3", "Formateur", "Gestion de Session", "Supervision de Session", [
    "Planifier / Modifier la session", "Assigner Formateur et Salle", 
    "Faire l'appel / Présences", "Clôturer la session", "Soumettre des évaluations"
], ["Formateur", "RH"])

# Sprint 4
create_drawio("Sprint4_Gestion_Budget.drawio", "Sprint 4", "RH", "Gestion Budget", "Surveillance Financière", [
    "Allouer budget par département", "Suivre la consommation API", 
    "Générer des alertes de surcoût", "Valider le financement externe"
])

# Sprint 5
create_drawio("Sprint5_Gestion_AIBI.drawio", "Sprint 5", "Admin", "Gestion AI et BI", "Analyse et Intelligence", [
    "Configurer le moteur AI - Skills", "Afficher Dashboard Global BI", 
    "Générer rapports ROI formation", "Générer plans de carrières prédictifs"
], ["Admin", "RH"])

# Sprint 6
create_drawio("Sprint6_Gestion_Utilisateurs.drawio", "Sprint 6", "Admin", "Gestion Utilisateurs", "Annuaire et Rôles", [
    "Créer / Désactiver compte Utilisateur", "Assigner Droits d'accès et Permissions", 
    "Paramétrer profils de départements"
])

print("Tous les fichiers Draw.io des modules ont ete generes avec succes.")
