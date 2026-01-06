from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
import asyncio
import logging

from models.rag_models import QueryRequest, QueryResponse, Document, DocumentIngestionRequest, DocumentIngestionResponse
from services.rag_service import RAGService

router = APIRouter()
rag_service = RAGService()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatMessage(BaseModel):
    role: str = Field(..., description="Role of the message sender (user or assistant)")
    content: str = Field(..., description="Content of the message")

class ChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(..., description="List of chat messages")
    context_text: Optional[str] = Field(None, description="Additional context text from user selection")
    max_tokens: Optional[int] = Field(500, description="Maximum number of tokens in response")
    temperature: Optional[float] = Field(0.7, description="Temperature for response generation")

class ChatResponse(BaseModel):
    response: str = Field(..., description="The generated response")
    sources: List[Dict[str, Any]] = Field(..., description="List of sources used in the response")
    context_used: str = Field(..., description="Context that was used to generate the response")

@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query the RAG system with a question and get a response based on the book content.
    """
    try:
        logger.info(f"Processing query: {request.query}")
        response = await rag_service.query(request.query, request.top_k)
        return response
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@router.post("/chat", response_model=ChatResponse)
async def chat_with_rag(request: ChatRequest):
    """
    Chat with the RAG system, maintaining conversation context.
    """
    try:
        logger.info(f"Processing chat request with {len(request.messages)} messages")

        # Extract the latest user message
        user_message = request.messages[-1].content

        # Get relevant context from the book
        query_response = await rag_service.query(user_message, top_k=3)

        # If user provided additional context, combine it with retrieved context
        combined_context = query_response.context
        if request.context_text:
            combined_context = f"{combined_context}\n\nAdditional context provided by user:\n{request.context_text}"

        # Generate response using the context
        response = await rag_service.generate_response(
            user_message,
            combined_context,
            max_tokens=request.max_tokens,
            temperature=request.temperature
        )

        return ChatResponse(
            response=response,
            sources=query_response.sources,
            context_used=combined_context
        )
    except Exception as e:
        logger.error(f"Error processing chat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")

@router.post("/ingest", response_model=DocumentIngestionResponse)
async def ingest_documents(request: DocumentIngestionRequest, background_tasks: BackgroundTasks):
    """
    Ingest documents into the RAG system for future querying.
    """
    try:
        logger.info(f"Ingesting {len(request.documents)} documents")

        # Process documents in the background to avoid long request times
        background_tasks.add_task(rag_service.ingest_documents, request.documents)

        return DocumentIngestionResponse(
            message=f"Started ingestion of {len(request.documents)} documents",
            document_count=len(request.documents),
            status="processing"
        )
    except Exception as e:
        logger.error(f"Error ingesting documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error ingesting documents: {str(e)}")

@router.get("/health")
async def health_check():
    """
    Health check endpoint to verify the RAG service is running.
    """
    try:
        status = await rag_service.health_check()
        return {"status": "healthy", "details": status}
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")