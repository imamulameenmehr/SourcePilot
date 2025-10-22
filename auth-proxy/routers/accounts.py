from fastapi import APIRouter
from typing import List

router = APIRouter()


@router.get("")
async def list_accounts():
    """
    Lists all connected eBay accounts with token health status.
    """
    # TODO: Retrieve all accounts from secrets manager
    # TODO: Check token validity and expiration
    
    return [
        {
            "account_id": "placeholder-id",
            "account_name": "My Store 1",
            "token_valid": True,
            "expires_at": "2025-10-30T12:00:00Z"
        }
    ]
