"""MongoDB service for database operations"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING
import logging
from typing import Optional, List, Dict, Any
from bson import ObjectId

from ..config import settings

logger = logging.getLogger(__name__)

# Global MongoDB client and database - CORRECTION DES TYPES
client: Optional[AsyncIOMotorClient] = None
db: Optional[AsyncIOMotorDatabase] = None

async def init_mongodb():
    """Initialize MongoDB connection"""
    global client, db
    try:
        # CORRECTION: AsyncIOMotorClient au lieu de AsyncClient
        client = AsyncIOMotorClient(settings.mongodb_url)
        db = client[settings.mongodb_database]
        
        # Test connection
        await client.admin.command("ping")
        logger.info(f"Connected to MongoDB: {settings.mongodb_database}")
        
        # Create indexes
        await create_indexes()
        return True
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise


async def close_mongodb():
    """Close MongoDB connection"""
    global client
    if client:
        client.close()
        logger.info("MongoDB connection closed")


async def create_indexes():
    """Create necessary indexes"""
    try:
        # Employees collection
        await db.employes.create_index([("email", ASCENDING)], unique=True)
        await db.employes.create_index([("department", ASCENDING)])
        
        # Demandes collection
        await db.demandes.create_index([("employee_id", ASCENDING)])
        await db.demandes.create_index([("status", ASCENDING)])
        await db.demandes.create_index([("created_at", DESCENDING)])
        
        # Approvals collection
        await db.approvals.create_index([("demande_id", ASCENDING)])
        await db.approvals.create_index([("approver_id", ASCENDING)])
        
        logger.info("Indexes created successfully")
    except Exception as e:
        logger.error(f"Error creating indexes: {e}")


async def get_db() -> AsyncIOMotorDatabase:
    """Get database instance"""
    return db


# === EMPLOYES COLLECTION ===

async def create_employe(employe_data: Dict[str, Any]) -> str:
    """Create a new employee"""
    try:
        result = await db.employes.insert_one(employe_data)
        return str(result.inserted_id)
    except Exception as e:
        logger.error(f"Error creating employe: {e}")
        raise


async def get_employe(employe_id: str) -> Optional[Dict]:
    """Get employee by ID"""
    try:
        employe = await db.employes.find_one({"_id": ObjectId(employe_id)})
        if employe:
            employe["_id"] = str(employe["_id"])
        return employe
    except Exception as e:
        logger.error(f"Error getting employe: {e}")
        return None


async def get_employe_by_email(email: str) -> Optional[Dict]:
    """Get employee by email"""
    try:
        employe = await db.employes.find_one({"email": email})
        if employe:
            employe["_id"] = str(employe["_id"])
        return employe
    except Exception as e:
        logger.error(f"Error getting employe by email: {e}")
        return None


async def update_employe(employe_id: str, update_data: Dict[str, Any]) -> bool:
    """Update employee"""
    try:
        result = await db.employes.update_one(
            {"_id": ObjectId(employe_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0
    except Exception as e:
        logger.error(f"Error updating employe: {e}")
        raise


async def list_employes(skip: int = 0, limit: int = 10) -> List[Dict]:
    """List all employees with pagination"""
    try:
        cursor = db.employes.find().skip(skip).limit(limit)
        employes = await cursor.to_list(length=limit)
        # Convertir ObjectId en string
        for e in employes:
            e["_id"] = str(e["_id"])
        return employes
    except Exception as e:
        logger.error(f"Error listing employes: {e}")
        return []


# === DEMANDES COLLECTION ===

# === DEMANDES COLLECTION ===

async def create_demande(demande_data: Dict[str, Any]) -> str:
    """Create a new training request"""
    try:
        result = await db.demandes.insert_one(demande_data)
        return str(result.inserted_id)
    except Exception as e:
        logger.error(f"Error creating demande: {e}")
        raise


async def get_demande(demande_id: str) -> Optional[Dict]:
    """Get training request by ID"""
    try:
        demande = await db.demandes.find_one({"_id": ObjectId(demande_id)})
        if demande:
            demande["_id"] = str(demande["_id"])
        return demande
    except Exception as e:
        logger.error(f"Error getting demande: {e}")
        return None


async def update_demande(demande_id: str, update_data: Dict[str, Any]) -> bool:
    """Update training request"""
    try:
        result = await db.demandes.update_one(
            {"_id": ObjectId(demande_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0
    except Exception as e:
        logger.error(f"Error updating demande: {e}")
        raise


async def get_demandes_by_employee(employee_id: str) -> List[Dict]:
    """Get all training requests for an employee"""
    try:
        cursor = db.demandes.find({"employee_id": employee_id})
        demandes = await cursor.to_list(length=100)
        for d in demandes:
            d["_id"] = str(d["_id"])
        return demandes
    except Exception as e:
        logger.error(f"Error getting demandes for employee: {e}")
        return []


async def get_demandes_by_status(status: str, skip: int = 0, limit: int = 10) -> List[Dict]:
    """Get training requests by status"""
    try:
        cursor = db.demandes.find({"status": status}).skip(skip).limit(limit)
        demandes = await cursor.to_list(length=limit)
        for d in demandes:
            d["_id"] = str(d["_id"])
        return demandes
    except Exception as e:
        logger.error(f"Error getting demandes by status: {e}")
        return []


# === APPROVALS COLLECTION ===

async def create_approval(approval_data: Dict[str, Any]) -> str:
    """Create a new approval record"""
    try:
        result = await db.approvals.insert_one(approval_data)
        return str(result.inserted_id)
    except Exception as e:
        logger.error(f"Error creating approval: {e}")
        raise


async def get_approvals_for_demande(demande_id: str) -> List[Dict]:
    """Get all approvals for a training request"""
    try:
        cursor = db.approvals.find({"demande_id": demande_id})
        approvals = await cursor.to_list(length=100)
        for a in approvals:
            a["_id"] = str(a["_id"])
        return approvals
    except Exception as e:
        logger.error(f"Error getting approvals: {e}")
        return []


async def get_pending_approvals_for_user(user_id: str) -> List[Dict]:
    """Get pending approvals for a user"""
    try:
        cursor = db.approvals.find({
            "approver_id": user_id,
            "status": "pending"
        })
        approvals = await cursor.to_list(length=100)
        for a in approvals:
            a["_id"] = str(a["_id"])
        return approvals
    except Exception as e:
        logger.error(f"Error getting pending approvals: {e}")
        return []


async def update_approval(approval_id: str, update_data: Dict[str, Any]) -> bool:
    """Update approval record"""
    try:
        result = await db.approvals.update_one(
            {"_id": ObjectId(approval_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0
    except Exception as e:
        logger.error(f"Error updating approval: {e}")
        raise
