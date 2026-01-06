from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()

class HealthResponse(BaseModel):
    status: str
    details: Dict[str, Any]

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint to verify the API is running.
    """
    return HealthResponse(
        status="healthy",
        details={
            "api": "Physical AI & Humanoid Robotics RAG API",
            "version": "1.0.0",
            "status": "operational"
        }
    )

@router.get("/ready")
async def readiness_check():
    """
    Readiness check endpoint to verify the API is ready to serve requests.
    """
    return {"status": "ready"}