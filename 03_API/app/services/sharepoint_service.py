"""SharePoint service for REST API operations"""

import httpx
import logging
from typing import Optional, List, Dict, Any
# Temporarily disabled Azure imports for local development
# from azure.identity.aio import ClientSecretCredential

from ..config import settings

logger = logging.getLogger(__name__)

# SharePoint REST API client
sharepoint_client: Optional[httpx.AsyncClient] = None
token_cache: Optional[str] = None


async def get_sharepoint_token() -> str:
    """Get access token for SharePoint"""
    # Temporarily disabled Azure AD authentication for local development
    # TODO: Re-enable when Azure AD is configured
    logger.warning("Azure AD authentication disabled - using mock token")
    return "mock_token_for_development"
    
    # Original Azure AD implementation (commented out)
    """
    try:
        credential = ClientSecretCredential(
            tenant_id=settings.azure_tenant_id,
            client_id=settings.azure_client_id,
            client_secret=settings.azure_client_secret
        )
        
        token = await credential.get_token(
            "https://graph.microsoft.com/.default"
        )
        return token.token
    except Exception as e:
        logger.error(f"Error getting SharePoint token: {e}")
        raise
    """


async def init_sharepoint_client():
    """Initialize SharePoint HTTP client"""
    global sharepoint_client
    try:
        token = await get_sharepoint_token()
        sharepoint_client = httpx.AsyncClient(
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            base_url="https://graph.microsoft.com/v1.0"
        )
        logger.info("SharePoint client initialized")
    except Exception as e:
        logger.error(f"Error initializing SharePoint client: {e}")
        raise


async def close_sharepoint_client():
    """Close SharePoint HTTP client"""
    global sharepoint_client
    if sharepoint_client:
        await sharepoint_client.aclose()
        logger.info("SharePoint client closed")


# === FORMATIONS ===

async def get_formations() -> List[Dict[str, Any]]:
    """Get all formations from SharePoint List"""
    try:
        if not sharepoint_client:
            await init_sharepoint_client()
        
        site_id = await _get_site_id()
        list_id = await _get_list_id(site_id, settings.sharepoint_list_formations)
        
        response = await sharepoint_client.get(
            f"/sites/{site_id}/lists/{list_id}/items?$expand=fields"
        )
        
        if response.status_code == 200:
            data = response.json()
            return [item["fields"] for item in data.get("value", [])]
        else:
            logger.error(f"Error getting formations: {response.text}")
            return []
    except Exception as e:
        logger.error(f"Error getting formations: {e}")
        return []


async def create_formation(formation_data: Dict[str, Any]) -> Optional[str]:
    """Create a new formation in SharePoint"""
    try:
        if not sharepoint_client:
            await init_sharepoint_client()
        
        site_id = await _get_site_id()
        list_id = await _get_list_id(site_id, settings.sharepoint_list_formations)
        
        payload = {
            "fields": formation_data
        }
        
        response = await sharepoint_client.post(
            f"/sites/{site_id}/lists/{list_id}/items",
            json=payload
        )
        
        if response.status_code == 201:
            item_id = response.json()["id"]
            logger.info(f"Formation created: {item_id}")
            return item_id
        else:
            logger.error(f"Error creating formation: {response.text}")
            return None
    except Exception as e:
        logger.error(f"Error creating formation: {e}")
        raise


async def get_formation(formation_id: str) -> Optional[Dict[str, Any]]:
    """Get a specific formation by ID"""
    try:
        if not sharepoint_client:
            await init_sharepoint_client()
        
        site_id = await _get_site_id()
        list_id = await _get_list_id(site_id, settings.sharepoint_list_formations)
        
        response = await sharepoint_client.get(
            f"/sites/{site_id}/lists/{list_id}/items/{formation_id}?$expand=fields"
        )
        
        if response.status_code == 200:
            return response.json()["fields"]
        else:
            logger.error(f"Error getting formation: {response.text}")
            return None
    except Exception as e:
        logger.error(f"Error getting formation: {e}")
        return None


# === DEMANDES ===

async def get_demandes() -> List[Dict[str, Any]]:
    """Get all training requests from SharePoint"""
    try:
        if not sharepoint_client:
            await init_sharepoint_client()
        
        site_id = await _get_site_id()
        list_id = await _get_list_id(site_id, settings.sharepoint_list_demandes)
        
        response = await sharepoint_client.get(
            f"/sites/{site_id}/lists/{list_id}/items?$expand=fields"
        )
        
        if response.status_code == 200:
            data = response.json()
            return [item["fields"] for item in data.get("value", [])]
        else:
            logger.error(f"Error getting demandes: {response.text}")
            return []
    except Exception as e:
        logger.error(f"Error getting demandes: {e}")
        return []


async def create_demande_sharepoint(demande_data: Dict[str, Any]) -> Optional[str]:
    """Create a new training request in SharePoint"""
    try:
        if not sharepoint_client:
            await init_sharepoint_client()
        
        site_id = await _get_site_id()
        list_id = await _get_list_id(site_id, settings.sharepoint_list_demandes)
        
        payload = {
            "fields": demande_data
        }
        
        response = await sharepoint_client.post(
            f"/sites/{site_id}/lists/{list_id}/items",
            json=payload
        )
        
        if response.status_code == 201:
            item_id = response.json()["id"]
            return item_id
        else:
            logger.error(f"Error creating demande: {response.text}")
            return None
    except Exception as e:
        logger.error(f"Error creating demande: {e}")
        raise


# === HELPER FUNCTIONS ===

async def _get_site_id() -> str:
    """Get SharePoint site ID"""
    try:
        # Extract site path from SharePoint URL
        # https://tenant.sharepoint.com/sites/skillflow -> sites/skillflow
        site_path = settings.sharepoint_site_url.split(".sharepoint.com/")[1]
        
        response = await sharepoint_client.get(
            f"/sites/{site_path}?$select=id"
        )
        
        if response.status_code == 200:
            return response.json()["id"]
        else:
            logger.error(f"Error getting site ID: {response.text}")
            raise Exception("Cannot get SharePoint site ID")
    except Exception as e:
        logger.error(f"Error getting site ID: {e}")
        raise


async def _get_list_id(site_id: str, list_name: str) -> str:
    """Get list ID by name"""
    try:
        response = await sharepoint_client.get(
            f"/sites/{site_id}/lists?$filter=displayName eq '{list_name}'"
        )
        
        if response.status_code == 200:
            items = response.json()["value"]
            if items:
                return items[0]["id"]
            else:
                raise Exception(f"List '{list_name}' not found")
        else:
            logger.error(f"Error getting list ID: {response.text}")
            raise Exception(f"Cannot get list ID for {list_name}")
    except Exception as e:
        logger.error(f"Error getting list ID: {e}")
        raise
