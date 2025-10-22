from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # eBay API Configuration
    EBAY_APP_ID: str
    EBAY_CERT_ID: str
    EBAY_DEV_ID: str
    EBAY_REDIRECT_URI: str
    EBAY_ENVIRONMENT: str = "sandbox"
    
    # Secrets Management
    SECRETS_MANAGER_TYPE: str = "gcp"
    GCP_PROJECT_ID: str = ""
    AWS_REGION: str = "us-east-1"
    
    # Encryption
    ENCRYPTION_KEY: str
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    class Config:
        env_file = ".env"
        
    @property
    def ebay_oauth_url(self) -> str:
        if self.EBAY_ENVIRONMENT == "production":
            return "https://auth.ebay.com/oauth2/authorize"
        return "https://auth.sandbox.ebay.com/oauth2/authorize"
    
    @property
    def ebay_token_url(self) -> str:
        if self.EBAY_ENVIRONMENT == "production":
            return "https://api.ebay.com/identity/v1/oauth2/token"
        return "https://api.sandbox.ebay.com/identity/v1/oauth2/token"


settings = Settings()
