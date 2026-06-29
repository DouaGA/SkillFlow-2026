"""Authentication router - Azure AD integration with JWT"""

from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from datetime import datetime, timedelta
import jwt
import logging
from typing import Optional

from ..config import settings
from ..services import mongodb_service

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()


# Pydantic models
class TokenRequest(BaseModel):
    code: str  # Authorization code from Azure AD


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int


class UserProfile(BaseModel):
    user_id: str
    email: str
    name: str
    department: Optional[str] = None
    role: Optional[str] = None


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfile


# === TOKEN MANAGEMENT ===

def create_access_token(user_id: str, email: str, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.access_token_expire_minutes
        )
    
    payload = {
        "sub": user_id,
        "email": email,
        "exp": expire,
        "iat": datetime.utcnow()
    }
    
    encoded_jwt = jwt.encode(
        payload,
        settings.secret_key,
        algorithm="HS256"
    )
    
    return encoded_jwt


def create_refresh_token(user_id: str, email: str) -> str:
    """
    Create JWT refresh token
    """
    expire = datetime.utcnow() + timedelta(
        days=settings.refresh_token_expire_days
    )
    
    payload = {
        "sub": user_id,
        "email": email,
        "type": "refresh",
        "exp": expire,
        "iat": datetime.utcnow()
    }
    
    encoded_jwt = jwt.encode(
        payload,
        settings.secret_key,
        algorithm="HS256"
    )
    
    return encoded_jwt


def verify_token(token: str) -> dict:
    """
    Verify JWT token and return payload
    """
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=["HS256"]
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


# === AUTHENTICATION ENDPOINTS ===

@router.post("/login", response_model=LoginResponse)
async def login(request: TokenRequest):
    """
    Login with Azure AD authorization code
    Exchanges code for tokens and creates user session
    """
    try:
        # Temporarily disabled Azure AD authentication for local development
        # TODO: Re-enable when Azure AD is configured
        logger.warning("Azure AD authentication disabled - using mock authentication")
        
        # Mock user data for development
        result = {
            "access_token": "mock_token",
            "email": "user@company.com",
            "name": "Test User"
        }
        
        # Original Azure AD implementation (commented out)
        """
        # Import MSAL for Azure AD
        import msal
        
        app = msal.PublicClientApplication(
            settings.azure_client_id,
            authority=f"https://login.microsoftonline.com/{settings.azure_tenant_id}"
        )
        
        # This is a placeholder - in production, exchange code with Azure AD
        result = {
            "access_token": "mock_token",
            "email": "user@company.com",
            "name": "User Name"
        }
        """
        
        # Get or create user in MongoDB
        user_data = {
            "email": result["email"],
            "name": result["name"],
            "last_login": datetime.utcnow().isoformat(),
            "provider": "azure_ad"
        }
        
        existing_user = await mongodb_service.get_employe_by_email(result["email"])
        
        if existing_user:
            user_id = str(existing_user["_id"])
            await mongodb_service.update_employe(user_id, user_data)
        else:
            user_id = await mongodb_service.create_employe(user_data)
        
        # Create tokens
        access_token = create_access_token(user_id, result["email"])
        
        return LoginResponse(
            access_token=access_token,
            user=UserProfile(
                user_id=user_id,
                email=result["email"],
                name=result["name"]
            )
        )
    except Exception as e:
        logger.error(f"Error in login: {e}")
        raise HTTPException(status_code=500, detail="Authentication failed")


@router.post("/refresh-token")
async def refresh_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Refresh access token using refresh token
    """
    try:
        payload = verify_token(credentials.credentials)
        
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        
        # Create new access token
        new_access_token = create_access_token(
            payload["sub"],
            payload["email"]
        )
        
        return {
            "access_token": new_access_token,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error refreshing token: {e}")
        raise HTTPException(status_code=401, detail="Token refresh failed")


@router.post("/verify")
async def verify_access_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Verify an access token
    """
    try:
        payload = verify_token(credentials.credentials)
        
        return {
            "valid": True,
            "user_id": payload.get("sub"),
            "email": payload.get("email"),
            "exp": payload.get("exp")
        }
    except HTTPException as e:
        return {
            "valid": False,
            "error": e.detail
        }


@router.get("/me", response_model=UserProfile)
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Get current authenticated user profile
    """
    try:
        payload = verify_token(credentials.credentials)
        user_id = payload.get("sub")
        
        user = await mongodb_service.get_employe(user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return UserProfile(
            user_id=user_id,
            email=user.get("email"),
            name=user.get("name"),
            department=user.get("department"),
            role=user.get("role")
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting current user: {e}")
        raise HTTPException(status_code=401, detail="Unauthorized")


@router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Logout the current user
    In practice, you might want to invalidate tokens in a token blacklist
    """
    try:
        payload = verify_token(credentials.credentials)
        user_id = payload.get("sub")
        
        logger.info(f"User {user_id} logged out")
        
        return {
            "message": "Logged out successfully",
            "user_id": user_id
        }
    except Exception as e:
        logger.error(f"Error in logout: {e}")
        raise HTTPException(status_code=400, detail="Logout failed")


@router.post("/register")
async def register_user(
    email: str = Query(...),
    name: str = Query(...),
    department: Optional[str] = Query(None)
):
    """
    Register a new user (usually done via Azure AD, but this is an alternative)
    """
    try:
        # Check if user already exists
        existing = await mongodb_service.get_employe_by_email(email)
        if existing:
            raise HTTPException(status_code=400, detail="User already exists")
        
        # Create new user
        user_data = {
            "email": email,
            "name": name,
            "department": department,
            "created_at": datetime.utcnow().isoformat()
        }
        
        user_id = await mongodb_service.create_employe(user_data)
        
        # Create tokens
        access_token = create_access_token(user_id, email)
        
        return LoginResponse(
            access_token=access_token,
            user=UserProfile(
                user_id=user_id,
                email=email,
                name=name,
                department=department
            )
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in registration: {e}")
        raise HTTPException(status_code=500, detail="Registration failed")


# === DEPENDENCY FOR PROTECTED ROUTES ===

async def get_current_user_from_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """
    Dependency to validate token and get current user
    Use this in other routers to protect endpoints
    
    Example:
        @router.get("/protected")
        async def protected_route(current_user: dict = Depends(get_current_user_from_token)):
            return {"user_id": current_user["sub"]}
    """
    payload = verify_token(credentials.credentials)
    return payload
