from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Google Sheets Configuration
    GOOGLE_SERVICE_ACCOUNT_FILE: str
    GOOGLE_SHEETS_PRODUCTS_ID: str
    GOOGLE_SHEETS_LISTINGS_ID: str
    
    # Email Configuration
    EMAIL_SERVICE: str = "sendgrid"
    SENDGRID_API_KEY: str = ""
    GMAIL_USER: str = ""
    GMAIL_APP_PASSWORD: str = ""
    
    # Alert Configuration
    ALERT_EMAIL_TO: str
    ALERT_EMAIL_FROM: str
    
    # Bot Configuration
    BOT_RUN_INTERVAL_MIN: int = 30
    BOT_RUN_INTERVAL_MAX: int = 59
    BOT_PER_ROW_JITTER_SECONDS: int = 5
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"


settings = Settings()
