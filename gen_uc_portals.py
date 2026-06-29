import os

base_dir = r"c:\Users\ASUS1\Desktop\PFE\SKILLFLOW_IA_2026"
file_path = os.path.join(base_dir, "SkillFlow_UC_Par_Portail.drawio")

xml = """<mxfile host="app.diagrams.net" agent="SkillFlow AI" version="21.1.2">
  <diagram id="diag_portals" name="Architecture Orientée Portails">
    <mxGraphModel dx="1600" dy="1200" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600" pageHeight="2000" background="#ffffff" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="sys" value="Système global SkillFlow IA (Vue par Portails et Workflows isolés)" style="swimlane;whiteSpace=wrap;html=1;fillColor=#f5f5f5;fontColor=#333333;strokeColor=#666666;startSize=40;fontSize=18;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="250" y="40" width="900" height="1350" as="geometry" />
        </mxCell>
"""

portale_config = [
    {
        "id": "p_emp", "label": "Portail Employé",
        "x": 30, "y": 60, "w": 400, "h": 380,
        "fill": "#dae8fc", "stroke": "#6c8ebf",
        "actor": "Employe", "actor_x": 80, "actor_y": 180,
        "nodes": [
            ("uc_e_cat", "Consulter le catalogue\nde formations", 100, 60),
            ("uc_e_dem", "Demander une inscription\nen formation", 100, 150),
            ("uc_e_suiv", "Suivre ses parcours\nd'apprentissage", 100, 240),
            ("uc_e_cert", "Gérer son portefeuille\nde certificats", 100, 320)
        ],
        "edges": [
            ("extend", "uc_e_dem", "uc_e_cat")  # Demande extend Catalogue
        ]
    },
    {
        "id": "p_man", "label": "Portail Manager",
        "x": 30, "y": 480, "w": 400, "h": 380,
        "fill": "#ffe6cc", "stroke": "#d79b00",
        "actor": "Manager", "actor_x": 80, "actor_y": 600,
        "nodes": [
            ("uc_m_prop", "Proposer de nouvelles\nformations", 100, 60),
            ("uc_m_app", "Approuver les requêtes\ndes collaborateurs", 100, 150),
            ("uc_m_bud", "Contrôler le budget\nd'équipe", 100, 240),
            ("uc_m_tal", "Visualiser les talents\n(Matrice 9-Box)", 100, 320)
        ],
        "edges": [
            ("include", "uc_m_app", "uc_m_bud") # Approbation inclut controle budg
        ]
    },
    {
        "id": "p_form", "label": "Portail Formateur",
        "x": 30, "y": 900, "w": 400, "h": 320,
        "fill": "#d5e8d4", "stroke": "#82b366",
        "actor": "Formateur", "actor_x": 80, "actor_y": 1000,
        "nodes": [
            ("uc_f_sess", "Consulter ses sessions\nplanifiées", 100, 60),
            ("uc_f_pres", "Valider les présences\ndes apprenants", 100, 150),
            ("uc_f_clot", "Clôturer et certifier\nune session", 100, 240)
        ],
        "edges": [
            ("include", "uc_f_clot", "uc_f_pres") # Cloturer inclut valider presences
        ]
    },
    {
        "id": "p_rh", "label": "Portail RH",
        "x": 470, "y": 60, "w": 400, "h": 380,
        "fill": "#e1d5e7", "stroke": "#9673a6",
        "actor": "Responsable_RH", "actor_x": 1250, "actor_y": 180,
        "nodes": [
            ("uc_r_cat", "Administrer le catalogue\nglobal", 100, 60),
            ("uc_r_org", "Organiser la logistique\ndes sessions", 100, 150),
            ("uc_r_work", "Valider les flux\nd'approbations", 100, 240),
            ("uc_r_kpi", "Superviser les métriques\net KPIs", 100, 320)
        ],
        "edges": [
            ("include", "uc_r_org", "uc_r_cat") # Organiser logistique depend du catalogue
        ]
    },
    {
        "id": "p_adm", "label": "Portail Administrateur",
        "x": 470, "y": 480, "w": 400, "h": 350,
        "fill": "#f8cecc", "stroke": "#b85450",
        "actor": "Administrateur", "actor_x": 1250, "actor_y": 600,
        "nodes": [
            ("uc_a_usr", "Gérer les utilisateurs\net la base SharePoint", 100, 60),
            ("uc_a_perm", "Assigner les rôles et\npermissions", 100, 150),
            ("uc_a_param", "Configurer les processus\nautomatisés", 100, 240)
        ],
        "edges": [
            ("extend", "uc_a_perm", "uc_a_usr") # Assigner roles s'etend sur la gestion usr
        ]
    }
]

idx = 0
for portal in portale_config:
    # Render Actor
    actor_label = portal['actor'].replace("_", "\n")
    xml += f"""
        <mxCell id="act_{portal['actor']}" value="{actor_label}" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fontStyle=1" parent="1" vertex="1">
          <mxGeometry x="{portal['actor_x']}" y="{portal['actor_y']}" width="50" height="100" as="geometry" />
        </mxCell>
"""
    
    # Render Portal Box Sub-System
    xml += f"""
        <mxCell id="{portal['id']}" value="{portal['label']}" style="swimlane;whiteSpace=wrap;html=1;fillColor={portal['fill']};strokeColor={portal['stroke']};startSize=30;fontSize=14;fontStyle=1" parent="sys" vertex="1">
          <mxGeometry x="{portal['x']}" y="{portal['y']}" width="{portal['w']}" height="{portal['h']}" as="geometry" />
        </mxCell>
"""

    # Render Nodes
    for n_id, n_lbl, n_x, n_y in portal['nodes']:
        xml += f"""
        <mxCell id="{n_id}" value="{n_lbl}" style="ellipse;whiteSpace=wrap;html=1;fillColor=#ffffcc;strokeColor=#d6b656;fontStyle=1;" parent="{portal['id']}" vertex="1">
          <mxGeometry x="{n_x}" y="{n_y}" width="220" height="60" as="geometry" />
        </mxCell>
"""
        # Render Link from Actor to Node
        uid = f"edge_{idx}"
        idx += 1
        xml += f"""
        <mxCell id="{uid}" style="edgeStyle=none;html=1;endArrow=none;endFill=0;strokeWidth=1.5;strokeColor=#333333;" parent="1" source="act_{portal['actor']}" target="{n_id}" edge="1">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
"""

    # Render Internal Edges
    for rel_type, source, target in portal['edges']:
        uid = f"edge_{idx}"
        idx += 1
        xml += f"""
        <mxCell id="{uid}" value="&amp;lt;&amp;lt; {rel_type} &amp;gt;&amp;gt;" style="edgeStyle=orthogonalEdgeStyle;html=1;endArrow=open;endFill=0;dashed=1;fontColor=#111111;strokeColor=#111111;strokeWidth=1.5;rounded=1;" parent="{portal['id']}" source="{source}" target="{target}" edge="1">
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
