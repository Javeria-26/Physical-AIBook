from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime

class Document(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique document ID")
    title: str = Field(..., description="Title of the document")
    content: str = Field(..., description="Content of the document")
    source: str = Field(..., description="Source of the document (e.g., file path, URL)")
    metadata: Dict[str, Any] = Field(default={}, description="Additional metadata")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Update timestamp")

class QueryRequest(BaseModel):
    query: str = Field(..., description="The query to search for")
    top_k: Optional[int] = Field(5, description="Number of top results to return")
    filters: Optional[Dict[str, Any]] = Field(None, description="Optional filters for the search")

class QueryResponse(BaseModel):
    query: str = Field(..., description="The original query")
    results: List[Dict[str, Any]] = Field(..., description="List of search results")
    sources: List[Dict[str, Any]] = Field(..., description="Sources used in the response")
    context: str = Field(..., description="Context used to generate the response")
    retrieved_count: int = Field(..., description="Number of documents retrieved")

class DocumentIngestionRequest(BaseModel):
    documents: List[Document] = Field(..., description="List of documents to ingest")
    overwrite: bool = Field(False, description="Whether to overwrite existing documents")

class DocumentIngestionResponse(BaseModel):
    message: str = Field(..., description="Status message")
    document_count: int = Field(..., description="Number of documents processed")
    status: str = Field(..., description="Processing status")