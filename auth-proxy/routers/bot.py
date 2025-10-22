from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class BotRunRequest(BaseModel):
    platform: Optional[str] = None  # 'samsclub', 'amazon', or None for all


@router.post("/run")
async def trigger_bot_run(request: BotRunRequest):
    """
    Manually triggers a sourcing bot run.
    """
    # TODO: Trigger bot execution
    # TODO: Return job ID for status tracking
    
    return {
        "job_id": "placeholder-job-id",
        "status": "started",
        "platform": request.platform or "all"
    }


@router.get("/status/{job_id}")
async def get_bot_status(job_id: str):
    """
    Gets the status of a sourcing bot job.
    """
    # TODO: Retrieve job status from bot service
    
    return {
        "job_id": job_id,
        "status": "running",
        "progress": 50,
        "alerts": []
    }
