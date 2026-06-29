"""
SharePoint Synchronization Module using Microsoft Graph API
Gère la synchronisation bidirectionnelle: MongoDB ↔ SharePoint
"""

import os
import json
import requests
from typing import Dict, List, Optional
from msal import PublicClientApplication
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class SharePointSync:
    """Gestionnaire de synchronisation SharePoint via Microsoft Graph"""
    
    def __init__(self):
        """Initialiser avec les credentials Azure"""
        self.tenant_id = os.getenv("AZURE_TENANT_ID", "yml6b.onmicrosoft.com")
        self.client_id = os.getenv("AZURE_CLIENT_ID", "")
        self.client_secret = os.getenv("AZURE_CLIENT_SECRET", "")
        self.sharepoint_site = "yml6b.sharepoint.com"
        self.site_id = os.getenv("SHAREPOINT_SITE_ID", "")
        
        self.graph_api = "https://graph.microsoft.com/v1.0"
        self.access_token = None
        
    def authenticate_app(self) -> bool:
        """
        Authentifier l'application via Client Credentials Flow
        Requ auth_ire Azure App Registration
        """
        if not self.client_id or not self.client_secret:
            logger.warning("Azure credentials not configured - using demo mode")
            return False
            
        try:
            url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
            
            data = {
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "scope": "https://graph.microsoft.com/.default"
            }
            
            response = requests.post(url, data=data, timeout=10)
            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data.get("access_token")
                logger.info("✓ Microsoft Graph authentication successful")
                return True
            else:
                logger.error(f"Auth failed: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
    
    def get_headers(self) -> Dict:
        """Retourner les headers pour les requêtes Graph API"""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    def get_site_id(self) -> Optional[str]:
        """
        Récupérer le site ID de SharePoint
        Format: hostname,site-id,web-id
        """
        if self.site_id:
            return self.site_id
            
        try:
            url = f"{self.graph_api}/sites/{self.sharepoint_site}:/sites/SkillFlow"
            response = requests.get(url, headers=self.get_headers(), timeout=10)
            
            if response.status_code == 200:
                self.site_id = response.json()["id"]
                logger.info(f"✓ Site ID récupéré: {self.site_id}")
                return self.site_id
            else:
                logger.error(f"Failed to get site ID: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting site ID: {e}")
            return None
    
    def get_list_id(self, list_name: str) -> Optional[str]:
        """Récupérer l'ID d'une liste SharePoint par nom"""
        try:
            site_id = self.get_site_id()
            if not site_id:
                return None
                
            url = f"{self.graph_api}/sites/{site_id}/lists?$filter=displayName eq '{list_name}'"
            response = requests.get(url, headers=self.get_headers(), timeout=10)
            
            if response.status_code == 200:
                items = response.json().get("value", [])
                if items:
                    list_id = items[0]["id"]
                    logger.info(f"✓ List ID pour '{list_name}': {list_id}")
                    return list_id
                else:
                    logger.warning(f"Liste '{list_name}' pas trouvée")
                    return None
            else:
                logger.error(f"Error getting list ID: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error in get_list_id: {e}")
            return None
    
    def sync_demande_to_sharepoint(self, demande: Dict) -> bool:
        """
        Synchroniser une demande MongoDB vers SharePoint
        """
        if not self.access_token:
            logger.warning("Not authenticated - skipping SharePoint sync")
            return False
            
        try:
            list_id = self.get_list_id("DemandesFormation")
            if not list_id:
                return False
            
            site_id = self.get_site_id()
            url = f"{self.graph_api}/sites/{site_id}/lists/{list_id}/items"
            
            # Mapper les champs MongoDB → SharePoint
            payload = {
                "fields": {
                    "Title": demande.get("title", ""),
                    "Formation": demande.get("formation", ""),
                    "DateSouhaitee": demande.get("date_souhaitee", ""),
                    "Justification": demande.get("justification", ""),
                    "Statut": demande.get("status", "Soumise"),
                    "ManagerEmail": demande.get("manager_email", ""),
                    "ManagerNom": demande.get("manager_nom", ""),
                    "Departement": demande.get("departement", "")
                }
            }
            
            response = requests.post(url, json=payload, headers=self.get_headers(), timeout=10)
            
            if response.status_code in [200, 201]:
                logger.info(f"✓ Demande synchronisée vers SharePoint: {demande['_id']}")
                return True
            else:
                logger.error(f"SharePoint sync failed: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error syncing demande: {e}")
            return False
    
    def sync_formation_to_sharepoint(self, formation: Dict) -> bool:
        """
        Synchroniser une formation MongoDB vers SharePoint
        """
        if not self.access_token:
            logger.warning("Not authenticated - skipping SharePoint sync")
            return False
            
        try:
            list_id = self.get_list_id("CatalogueFormations")
            if not list_id:
                return False
            
            site_id = self.get_site_id()
            url = f"{self.graph_api}/sites/{site_id}/lists/{list_id}/items"
            
            payload = {
                "fields": {
                    "Title": formation.get("title", ""),
                    "Domaine": formation.get("domain", ""),
                    "Nivel": formation.get("level", ""),
                    "Duree": formation.get("duration", 0),
                    "Prix": formation.get("price", 0),
                    "Description": formation.get("description", "")
                }
            }
            
            response = requests.post(url, json=payload, headers=self.get_headers(), timeout=10)
            
            if response.status_code in [200, 201]:
                logger.info(f"✓ Formation synchronisée vers SharePoint: {formation['_id']}")
                return True
            else:
                logger.error(f"SharePoint sync failed: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error syncing formation: {e}")
            return False
    
    def get_demandes_from_sharepoint(self) -> List[Dict]:
        """
        Récupérer toutes les demandes depuis SharePoint
        """
        if not self.access_token:
            logger.warning("Not authenticated - skipping SharePoint fetch")
            return []
            
        try:
            list_id = self.get_list_id("DemandesFormation")
            if not list_id:
                return []
            
            site_id = self.get_site_id()
            url = f"{self.graph_api}/sites/{site_id}/lists/{list_id}/items?$expand=fields"
            response = requests.get(url, headers=self.get_headers(), timeout=10)
            
            if response.status_code == 200:
                items = response.json().get("value", [])
                demandes = []
                
                for item in items:
                    fields = item.get("fields", {})
                    demandes.append({
                        "_id": item.get("id"),
                        "title": fields.get("Title", ""),
                        "formation": fields.get("Formation", ""),
                        "date_souhaitee": fields.get("DateSouhaitee", ""),
                        "justification": fields.get("Justification", ""),
                        "status": fields.get("Statut", "Soumise"),
                        "manager_email": fields.get("ManagerEmail", ""),
                        "manager_nom": fields.get("ManagerNom", ""),
                        "departement": fields.get("Departement", ""),
                        "source": "sharepoint"
                    })
                
                logger.info(f"✓ {len(demandes)} demandes récupérées de SharePoint")
                return demandes
            else:
                logger.error(f"Error fetching demandes: {response.text}")
                return []
                
        except Exception as e:
            logger.error(f"Error fetching from SharePoint: {e}")
            return []
    
    def get_formations_from_sharepoint(self) -> List[Dict]:
        """
        Récupérer toutes les formations depuis SharePoint
        """
        if not self.access_token:
            logger.warning("Not authenticated - skipping SharePoint fetch")
            return []
            
        try:
            list_id = self.get_list_id("CatalogueFormations")
            if not list_id:
                return []
            
            site_id = self.get_site_id()
            url = f"{self.graph_api}/sites/{site_id}/lists/{list_id}/items?$expand=fields"
            response = requests.get(url, headers=self.get_headers(), timeout=10)
            
            if response.status_code == 200:
                items = response.json().get("value", [])
                formations = []
                
                for item in items:
                    fields = item.get("fields", {})
                    formations.append({
                        "_id": item.get("id"),
                        "title": fields.get("Title", ""),
                        "domain": fields.get("Domaine", ""),
                        "level": fields.get("Nivel", ""),
                        "duration": int(fields.get("Duree", 0)),
                        "price": float(fields.get("Prix", 0)),
                        "description": fields.get("Description", ""),
                        "source": "sharepoint"
                    })
                
                logger.info(f"✓ {len(formations)} formations récupérées de SharePoint")
                return formations
            else:
                logger.error(f"Error fetching formations: {response.text}")
                return []
                
        except Exception as e:
            logger.error(f"Error fetching from SharePoint: {e}")
            return []


# Instance globale
sharepoint_client = SharePointSync()
