"""AI Service for loading and using fine-tuned models"""

from typing import Optional, Dict, List, Any

# Global AI models cache (disabled for now)
phi3_model = None
phi3_tokenizer = None
skillflow_model = None
skillflow_tokenizer = None
qa_pipeline = None


async def init_models():
    """Initialize AI models at startup"""
    # Temporarily disabled for local development
    print("⚠️ AI models initialization disabled for local development")
    return


async def close_models():
    """Clean up models"""
    global phi3_model, phi3_tokenizer, skillflow_model, skillflow_tokenizer
    phi3_model = None
    phi3_tokenizer = None
    skillflow_model = None
    skillflow_tokenizer = None
    print("Models cleaned up")


async def answer_question(question: str, context: Optional[str] = None) -> Dict[str, Any]:
    """
    Answer a question using the fine-tuned model
    """
    # Mock response for development
    return {
        "answer": f"Mock AI response to: '{question}'. AI models are disabled for local development.",
        "confidence": 0.8,
        "error": False,
        "model_used": "mock-skillflow"
    }


async def analyze_formation_query(query: str) -> Dict[str, Any]:
    """
    Analyze a query about formations and skills
    """
    # Mock response for development
    return {
        "query": query,
        "analysis": f"Mock analysis of: '{query}'. AI models are disabled for local development.",
        "confidence": 0.7,
        "model_used": "mock-skillflow",
        "entities": ["Python", "Data Science"],
        "skills": ["Programming", "Machine Learning"],
        "intent": "formation_search"
    }


async def generate_learning_path(employee_profile: Dict[str, Any], target_skills: List[str]) -> Dict[str, Any]:
    """
    Generate a personalized learning path based on employee profile and target skills
    """
    # Mock response for development
    return {
        "employee_id": employee_profile.get("id", "unknown"),
        "target_skills": target_skills,
        "recommended_path": f"Mock learning path for skills: {', '.join(target_skills)}. AI models are disabled for local development.",
        "estimated_duration": "3-6 months",
        "model_used": "mock-skillflow",
        "formations": [
            {"title": "Introduction to Python", "duration": 40, "level": "beginner"},
            {"title": "Advanced Python", "duration": 60, "level": "intermediate"}
        ]
    }


async def get_model_info() -> Dict[str, Any]:
    """Get information about loaded models"""
    return {
        "phi3_loaded": False,
        "phi3_path": "disabled",
        "skillflow_loaded": False,
        "skillflow_path": "disabled",
        "cuda_available": False,
        "device": "mock",
        "status": "AI models disabled for local development"
    }
