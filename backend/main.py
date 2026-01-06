from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from api.rag_api import router as rag_router
from api.health_api import router as health_router
from api.ingestion_api import router as ingestion_router

app = FastAPI(
    title="Physical AI & Humanoid Robotics RAG API",
    description="Retrieval-Augmented Generation API for the Physical AI & Humanoid Robotics book",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(rag_router, prefix="/api/v1/rag", tags=["RAG"])
app.include_router(ingestion_router, prefix="/api/v1/ingestion", tags=["Ingestion"])
app.include_router(health_router, prefix="/api/v1", tags=["Health"])

@app.get("/")
async def root():
    return {"message": "Physical AI & Humanoid Robotics RAG API"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )