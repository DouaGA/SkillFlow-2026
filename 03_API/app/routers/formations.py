"""Formations router - CRUD operations for formations"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import logging
import uuid

from ..services import mongodb_service

logger = logging.getLogger(__name__)

router = APIRouter()


# Pydantic models
class FormationBase(BaseModel):
    title: str
    description: str
    duration: int  # in hours
    level: str  # beginner, intermediate, advanced
    provider: str
    cost: Optional[float] = None
    skills: List[str] = []


class FormationCreate(FormationBase):
    pass


class Formation(FormationBase):
    id: str
    created_at: datetime
    updated_at: datetime


@router.get("/", response_model=List[Formation])
async def list_formations(skip: int = Query(0), limit: int = Query(10)):
    """
    List all available formations
    """
    try:
        db = await mongodb_service.get_db()
        cursor = db.formations.find().skip(skip).limit(limit)
        formations = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            formations.append(doc)
        return formations
    except Exception as e:
        logger.error(f"Error listing formations: {e}")
        return []


@router.get("/{formation_id}", response_model=Formation)
async def get_formation(formation_id: str):
    """
    Get a specific formation by ID
    """
    try:
        db = await mongodb_service.get_db()
        from bson import ObjectId
        formation = await db.formations.find_one({"_id": formation_id})
        if not formation:
            raise HTTPException(status_code=404, detail="Formation not found")
        formation["id"] = str(formation.pop("_id"))
        return formation
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting formation: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving formation")


@router.post("/", response_model=Formation, status_code=201)
async def create_formation(formation: FormationCreate):
    """
    Create a new formation
    """
    try:
        db = await mongodb_service.get_db()
        
        now = datetime.utcnow()
        formation_id = str(uuid.uuid4())
        
        formation_data = {
            "_id": formation_id,
            **formation.dict(),
            "created_at": now,
            "updated_at": now
        }
        
        await db.formations.insert_one(formation_data)
        
        return {
            "id": formation_id,
            **formation.dict(),
            "created_at": now,
            "updated_at": now
        }
    except Exception as e:
        logger.error(f"Error creating formation: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating formation: {str(e)}")


@router.get("/search/by-skill")
async def search_formations_by_skill(skill: str = Query(...)):
    """
    Search formations by skill
    """
    try:
        db = await mongodb_service.get_db()
        cursor = db.formations.find({"skills": {"$regex": skill, "$options": "i"}})
        formations = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            formations.append(doc)
        return formations
    except Exception as e:
        logger.error(f"Error searching formations: {e}")
        raise HTTPException(status_code=500, detail="Error searching formations")


@router.get("/filter/by-level")
async def filter_formations_by_level(level: str = Query(...)):
    """
    Filter formations by level (beginner, intermediate, advanced)
    """
    try:
        db = await mongodb_service.get_db()
        cursor = db.formations.find({"level": {"$regex": f"^{level}$", "$options": "i"}})
        formations = []
        async for doc in cursor:
            doc["id"] = str(doc.pop("_id"))
            formations.append(doc)
        return formations
    except Exception as e:
        logger.error(f"Error filtering formations: {e}")
        raise HTTPException(status_code=500, detail="Error filtering formations")


@router.get("/stats/summary")
async def get_formations_stats():
    """
    Get statistics about available formations
    """
    try:
        db = await mongodb_service.get_db()
        
        # Count total
        total = await db.formations.count_documents({})
        
        # Aggregate by level
        levels = {}
        level_pipeline = [
            {"$group": {"_id": "$level", "count": {"$sum": 1}}}
        ]
        async for doc in db.formations.aggregate(level_pipeline):
            levels[doc["_id"]] = doc["count"]
        
        # Aggregate skills
        skills = {}
        skill_pipeline = [
            {"$unwind": "$skills"},
            {"$group": {"_id": "$skills", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]
        top_skills = []
        async for doc in db.formations.aggregate(skill_pipeline):
            top_skills.append({"skill": doc["_id"], "count": doc["count"]})
        
        # Sum duration and cost
        total_duration = 0
        total_cost = 0.0
        async for doc in db.formations.find():
            total_duration += doc.get("duration", 0)
            total_cost += doc.get("cost", 0)
        
        return {
            "total_formations": total,
            "total_hours": total_duration,
            "total_cost": total_cost,
            "by_level": levels,
            "skills_count": len(top_skills),
            "top_skills": top_skills
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving statistics")