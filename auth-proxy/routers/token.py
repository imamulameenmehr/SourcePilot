from fastapi import APIRouter, HTTPException
from models import TokenRefreshRequest, TokenRefreshResponse

router = APIRouter()


@router.post("/refresh")
async def refresh_token(request: TokenRefreshRequest):
    """
    Refreshes an expired access token using the stored refresh token.
    """
    # TODO: Retrieve refresh token from secrets manager
    # TODO: Call eBay token refresh endpoint
    # TODO: Update stored access token
    
    return TokenRefreshResponse(
        access_token="placeholder-access-token",
        expires_in=7200
    )
