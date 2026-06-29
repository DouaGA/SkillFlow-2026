from pydantic_settings import BaseSettings
from typing import Optional, List

class Settings(BaseSettings):
    # FastAPI Configuration
    environment: str = "development"
    debug: bool = True
    api_prefix: str = "/api/v1"
    allowed_hosts: List[str] = ["localhost", "127.0.0.1"]
    
    # Azure AD Configuration (optionnel)
    azure_tenant_id: Optional[str] = None
    azure_client_id: Optional[str] = None
    azure_client_secret: Optional[str] = None
    azure_redirect_uri: Optional[str] = "http://localhost:8000/auth/callback"
    
    # SharePoint Configuration
    sharepoint_site_url: str = "https://your-tenant.sharepoint.com/sites/skillflow"
    sharepoint_list_formations: str = "Formations"
    sharepoint_list_demandes: str = "Demandes"
    sharepoint_list_sessions: str = "Sessions"
    
    # AI Models Configuration (optionnel)
    models_path: Optional[str] = "../02_MODELES/skillflow_formation_ia/models"
    phi3_model_path: Optional[str] = "../02_MODELES/skillflow_formation_ia/models/checkpoint-5"
    skillflow_model_path: Optional[str] = "../02_MODELES/skillflow_formation_ia/models/checkpoint-5"
    
    # Security
    secret_key: str = "sk-skillflow-sentinel-2026-prod"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # CORS Configuration
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8080"]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["*"]
    cors_allow_headers: List[str] = ["*"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # ← Ignore les champs supplémentaires

settings = Settings()