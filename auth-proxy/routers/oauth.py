from fastapi import APIRouter, HTTPException
from models import OAuthStartRequest, OAuthCallbackResponse
import secrets

router = APIRouter()


@router.post("/start")
async def start_oauth(request: OAuthStartRequest):
    """
    Initiates OAuth flow for an eBay account.
    Returns authorization URL and state parameter.
    """
    # Generate state for CSRF protection
    state = secrets.token_urlsafe(32)
    
    # TODO: Store state temporarily for validation in callback
    # TODO: Build eBay authorization URL with scopes
    
    return {
        "authorization_url": "https://auth.sandbox.ebay.com/oauth2/authorize",
        "state": state,
        "message": "OAuth flow initiated - redirect user to authorization_url"
    }


@router.get("/callback")
async def oauth_callback(code: str, state: str):
    """
    Handles eBay OAuth callback.
    Exchanges authorization code for tokens.
    """
    # TODO: Validate state parameter
    # TODO: Exchange code for access and refresh tokens
    # TODO: Store tokens securely
    
    return OAuthCallbackResponse(
        success=True,
        account_id="placeholder-account-id",
        message="OAuth callback received - token exchange pending implementation"
    )
