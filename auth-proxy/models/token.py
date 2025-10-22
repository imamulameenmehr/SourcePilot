from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class TokenData(BaseModel):
    account_id: str
    account_name: str
    refresh_token: str
    access_token: Optional[str] = None
    expires_at: datetime
    scopes: List[str]
    created_at: datetime = datetime.utcnow()


class OAuthStartRequest(BaseModel):
    account_name: str
    scopes: List[str] = [
        "https://api.ebay.com/oauth/api_scope",
        "https://api.ebay.com/oauth/api_scope/sell.inventory",
        "https://api.ebay.com/oauth/api_scope/sell.fulfillment",
        "https://api.ebay.com/oauth/api_scope/sell.marketing",
    ]


class OAuthCallbackResponse(BaseModel):
    success: bool
    account_id: str
    message: str = ""


class TokenRefreshRequest(BaseModel):
    account_id: str


class TokenRefreshResponse(BaseModel):
    access_token: str
    expires_in: int
