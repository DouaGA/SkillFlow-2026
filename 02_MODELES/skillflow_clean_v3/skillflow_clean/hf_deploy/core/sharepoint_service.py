import os
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class SharePointService:
    """
    Service pour archiver les formations générées dans SharePoint.
    Dans cette version v3, nous gérons l'archivage local structuré pour 
    faciliter la synchronisation avec SharePoint Online.
    """
    def __init__(self):
        # Configuration des dossiers
        self.base_dir = Path(__file__).parent.parent
        self.upload_dir = self.base_dir / "data" / "uploads_to_sharepoint"
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Paramètres SharePoint (pour démonstration et future intégration REST)
        self.site_url = "https://yml6b.sharepoint.com/sites/SkillFlow"
        self.list_name = "Ressources"

    def upload_formation(self, file_content, subject: str, format_type: str):
        """
        Enregistre la formation localement et prépare l'archivage automatique
        dans SharePoint via l'intégration postMessage du parent SPFx.
        """
        if not file_content:
            logger.warning(f"[SharePoint] Aucun contenu a uploader pour {subject}")
            return False

        try:
            # 1. Nettoyage du nom de fichier
            safe_subject = subject.lower().replace(" ", "_").replace("/", "_")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = format_type.lower()
            filename = f"{safe_subject}_{timestamp}.{file_extension}"
            
            # 2. Sauvegarde dans le dossier de synchronisation local
            save_path = self.upload_dir / filename
            with open(save_path, "wb") as f:
                f.write(file_content)
            
            logger.info(f"[Local Archive] Fichier sauvegarde : {save_path}")

            # 3. Préparation pour l'archivage via Iframe Bridge postMessage
            try:
                import streamlit as st
                import base64
                if "pending_sharepoint_uploads" not in st.session_state:
                    st.session_state["pending_sharepoint_uploads"] = []
                
                # Encodage en base64 pour transmission via postMessage
                b64_content = base64.b64encode(file_content).decode("utf-8")
                
                st.session_state["pending_sharepoint_uploads"].append({
                    "type": "SKILLFLOW_UPLOAD_RESOURCE",
                    "fileName": filename,
                    "fileContentBase64": b64_content,
                    "category": "PDF" if format_type.upper() == "PDF" else "Archive",
                    "subject": subject,
                    "description": f"Support de formation IA sur '{subject}' ({format_type}). Genere automatiquement par l'IA SkillFlow."
                })
                logger.info(f"[SharePoint Webhook] Ajoute a la file d'attente d'archivage : {filename}")
            except Exception as sex:
                logger.warning(f"[SharePoint] Session State non disponible ou erreur: {sex}")
            
            logger.info(f"[SharePoint] Archivage de '{subject}' ({format_type})...")
            logger.info(f"[Lien Logique] {self.site_url}/Lists/{self.list_name}/DispForm.aspx?ID=...")
            logger.info(f"[Success] Support de cours disponible dans SkillFlow Portal.")
            
            return True

        except Exception as e:
            logger.error(f"[Error] Echec de l'archivage SharePoint : {e}")
            return False

SHAREPOINT = SharePointService()

