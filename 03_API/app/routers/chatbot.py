"""Chatbot router - AI-powered question answering about formations"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
import logging

from ..services import ai_service

logger = logging.getLogger(__name__)

router = APIRouter()


# Pydantic models
class QuestionRequest(BaseModel):
    question: str
    context: Optional[str] = None
    user_id: Optional[str] = None


class AnswerResponse(BaseModel):
    question: str
    answer: str
    confidence: float
    error: bool = False
    model_used: str = "skillflow-finetuned"


class FormationAnalysisRequest(BaseModel):
    query: str


class FormationAnalysisResponse(BaseModel):
    query: str
    analysis: str
    confidence: float
    model_used: str


class LearningPathRequest(BaseModel):
    employee_id: str
    current_skills: List[str]
    target_skills: List[str]
    current_level: str = "intermediate"


class LearningPathResponse(BaseModel):
    employee_id: str
    target_skills: List[str]
    recommended_path: str
    estimated_duration: str


# === CHATBOT ENDPOINTS ===

@router.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask the AI chatbot a question about formations and training
    """
    try:
        answer = await ai_service.answer_question(
            question=request.question,
            context=request.context
        )
        
        return AnswerResponse(
            question=request.question,
            answer=answer["answer"],
            confidence=answer["confidence"],
            error=answer.get("error", False)
        )
    except Exception as e:
        logger.error(f"Error in chatbot ask: {e}")
        raise HTTPException(status_code=500, detail="Error processing question")


@router.post("/analyze-formation-query")
async def analyze_formation_query(request: FormationAnalysisRequest):
    """
    Analyze a user query to extract skills and training intent
    """
    try:
        analysis = await ai_service.analyze_formation_query(request.query)
        
        return FormationAnalysisResponse(
            query=request.query,
            analysis=analysis["analysis"],
            confidence=analysis["confidence"],
            model_used=analysis.get("model_used", "skillflow-finetuned")
        )
    except Exception as e:
        logger.error(f"Error analyzing query: {e}")
        raise HTTPException(status_code=500, detail="Error analyzing query")


@router.post("/generate-learning-path", response_model=LearningPathResponse)
async def generate_learning_path(request: LearningPathRequest):
    """
    Generate a personalized learning path based on employee profile and target skills
    """
    try:
        employee_profile = {
            "id": request.employee_id,
            "skills": request.current_skills,
            "level": request.current_level
        }
        
        path = await ai_service.generate_learning_path(
            employee_profile=employee_profile,
            target_skills=request.target_skills
        )
        
        if "error" in path:
            raise HTTPException(status_code=500, detail=path["error"])
        
        return LearningPathResponse(
            employee_id=path["employee_id"],
            target_skills=path["target_skills"],
            recommended_path=path["recommended_path"],
            estimated_duration=path["estimated_duration"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating learning path: {e}")
        raise HTTPException(status_code=500, detail="Error generating learning path")


@router.get("/models/status")
async def get_models_status():
    """
    Get status of loaded AI models
    """
    try:
        info = await ai_service.get_model_info()
        return info
    except Exception as e:
        logger.error(f"Error getting model info: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving model status")


@router.post("/chat")
async def chat(
    message: str = Query(...),
    conversation_id: Optional[str] = Query(None),
    user_id: Optional[str] = Query(None)
):
    """
    Chat endpoint for multi-turn conversations
    """
    try:
        # For now, treat each message as a standalone question
        # In production, you'd implement conversation history management
        answer = await ai_service.answer_question(message)
        
        return {
            "conversation_id": conversation_id or "new",
            "user_id": user_id,
            "message": message,
            "response": answer["answer"],
            "confidence": answer["confidence"]
        }
    except Exception as e:
        logger.error(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail="Error processing message")


@router.post("/skill-recommendation")
async def get_skill_recommendations(
    current_role: str = Query(...),
    target_role: Optional[str] = Query(None),
    experience_level: str = Query("intermediate")
):
    """
    Get skill recommendations based on role and experience
    """
    try:
        context = f"""
        Current Role: {current_role}
        Target Role: {target_role or 'Not specified'}
        Experience Level: {experience_level}
        
        What skills should I focus on?
        """
        
        answer = await ai_service.answer_question(context)
        
        return {
            "current_role": current_role,
            "target_role": target_role,
            "experience_level": experience_level,
            "recommendations": answer["answer"],
            "confidence": answer["confidence"]
        }
    except Exception as e:
        logger.error(f"Error getting skill recommendations: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error generating skill recommendations"
        )


@router.get("/formation-suggestion")
async def get_formation_suggestions(
    skill: str = Query(...),
    level: Optional[str] = Query("intermediate"),
    max_results: int = Query(5)
):
    """
    Get formation suggestions for a specific skill
    """
    try:
        context = f"""
        Skill: {skill}
        Current Level: {level}
        Suggest top {max_results} online formations or courses for learning {skill}
        """
        
        answer = await ai_service.answer_question(context)
        
        return {
            "skill": skill,
            "level": level,
            "suggestions": answer["answer"],
            "confidence": answer["confidence"],
            "max_results": max_results
        }
    except Exception as e:
        logger.error(f"Error getting formation suggestions: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error generating formation suggestions"
        )
