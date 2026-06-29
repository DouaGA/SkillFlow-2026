"""Main FastAPI application"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from .config import settings
from .routers import formations, demandes, chatbot, auth

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    # Startup
    logger.info("Starting SkillFlow Sentinel API...")
    logger.info("✅ Sentinel security layer active (Rate Limiting + Audit Trail)")
    
    yield
    
    # Shutdown
    logger.info("Shutting down SkillFlow Sentinel API...")


# Create FastAPI app
app = FastAPI(
    title="SkillFlow API",
    description="Backend API for SkillFlow - Formation Management System",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# ── SkillGuard Sentinel: Middleware de Sécurité ──────────────────────────────
from fastapi import Request
from .services.audit_service import log_action
import time
from collections import defaultdict

# Simple In-Memory Rate Limiting (Sentinel Level 1)
rate_limit_store = defaultdict(list)

@app.middleware("http")
async def sentinel_security_layer(request: Request, call_next):
    client_ip = request.client.host
    current_time = time.time()
    
    # 1. Rate Limiting (5 requêtes / 10 secondes)
    rate_limit_store[client_ip] = [t for t in rate_limit_store[client_ip] if current_time - t < 10]
    if len(rate_limit_store[client_ip]) > 5:
        await log_action("system", "rate_limit_exceeded", request.url.path, "blocked", {"ip": client_ip})
        return JSONResponse(status_code=429, content={"detail": "Sentinel: Too many requests. Please wait."})
    
    rate_limit_store[client_ip].append(current_time)
    
    # 2. Audit Trail (Sentinel Level 2)
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    if "/api/v1/" in request.url.path:
        await log_action(
            user_id="anonymous", # Sera remplacé par l'ID réel via auth
            action=request.method,
            resource=request.url.path,
            status=str(response.status_code),
            details={"duration": round(duration, 3)}
        )
        
    return response



@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to SkillFlow API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "environment": settings.environment
    }


# Include routers
app.include_router(
    auth.router,
    prefix=f"{settings.api_prefix}/auth",
    tags=["Authentication"]
)

app.include_router(
    formations.router,
    prefix=f"{settings.api_prefix}/formations",
    tags=["Formations"]
)

app.include_router(
    demandes.router,
    prefix=f"{settings.api_prefix}/demandes",
    tags=["Demandes"]
)

app.include_router(
    chatbot.router,
    prefix=f"{settings.api_prefix}/chatbot",
    tags=["Chatbot"]
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
