from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
import asyncio
import logging
from pathlib import Path
import tempfile

from pipelines.document_ingestion import DocumentIngestionPipeline, IngestionConfig
from models.rag_models import DocumentIngestionRequest, DocumentIngestionResponse

router = APIRouter()
logger = logging.getLogger(__name__)

class IngestionRequest(BaseModel):
    source: str = Field(..., description="Source path or content")
    source_type: str = Field("directory", description="Type of source: directory, single, text_list")
    file_extensions: Optional[List[str]] = Field(None, description="File extensions to process")
    chunk_size: Optional[int] = Field(1000, description="Size of text chunks")
    overlap: Optional[int] = Field(100, description="Overlap between chunks")
    max_documents: Optional[int] = Field(None, description="Maximum number of documents to process")

class IngestionResponse(BaseModel):
    job_id: str = Field(..., description="ID of the ingestion job")
    status: str = Field(..., description="Status of the job")
    message: str = Field(..., description="Status message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional details")

class UploadIngestionResponse(BaseModel):
    status: str = Field(..., description="Status of the upload")
    message: str = Field(..., description="Status message")
    processed_files: int = Field(..., description="Number of files processed")

@router.post("/ingest", response_model=IngestionResponse)
async def start_ingestion(request: IngestionRequest, background_tasks: BackgroundTasks):
    """
    Start a document ingestion job. This endpoint initiates the ingestion process
    and returns immediately with a job ID. The actual ingestion happens in the background.
    """
    try:
        job_id = str(uuid4())
        logger.info(f"Starting ingestion job {job_id} from {request.source}")

        # Create ingestion config
        config = IngestionConfig(
            chunk_size=request.chunk_size,
            overlap=request.overlap,
            max_documents=request.max_documents
        )

        # Create pipeline
        pipeline = DocumentIngestionPipeline(config)

        # Process in background
        if request.source_type == "directory":
            file_extensions = request.file_extensions or [".md", ".txt", ".html", ".htm"]
            background_tasks.add_task(
                _run_directory_ingestion,
                pipeline,
                request.source,
                file_extensions,
                job_id
            )
        else:
            # For other types, you'd need to implement accordingly
            raise HTTPException(status_code=400, detail=f"Source type {request.source_type} not supported yet")

        return IngestionResponse(
            job_id=job_id,
            status="started",
            message=f"Ingestion job {job_id} started for source: {request.source}"
        )
    except Exception as e:
        logger.error(f"Error starting ingestion: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error starting ingestion: {str(e)}")

async def _run_directory_ingestion(pipeline: DocumentIngestionPipeline, source: str, file_extensions: List[str], job_id: str):
    """
    Background task to run directory ingestion.
    """
    try:
        logger.info(f"Running directory ingestion job {job_id} for {source}")
        result = await pipeline.ingest_from_directory(source, file_extensions)
        logger.info(f"Ingestion job {job_id} completed: {result}")
    except Exception as e:
        logger.error(f"Ingestion job {job_id} failed: {str(e)}")

@router.post("/upload-and-ingest", response_model=UploadIngestionResponse)
async def upload_and_ingest(files: List[UploadFile] = File(...)):
    """
    Upload files and ingest them into the RAG system.
    """
    try:
        logger.info(f"Uploading and ingesting {len(files)} files")

        # Create a temporary directory to store uploaded files
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Save uploaded files to temporary directory
            saved_files = []
            for file in files:
                file_path = temp_path / file.filename
                with open(file_path, "wb") as f:
                    content = await file.read()
                    f.write(content)
                saved_files.append(str(file_path))

            # Create pipeline
            pipeline = DocumentIngestionPipeline()

            # Process each file individually
            processed_count = 0
            for file_path in saved_files:
                try:
                    # For each file, we'll process it as a single document
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()

                    # Determine title from filename
                    title = Path(file_path).stem

                    # Process and ingest
                    result = await pipeline.ingest_from_single_document(
                        title=title,
                        content=content,
                        source=f"uploaded_file:{file.filename}"
                    )
                    processed_count += 1
                    logger.info(f"Successfully processed {file.filename}: {result}")
                except Exception as e:
                    logger.error(f"Error processing file {file.filename}: {str(e)}")
                    continue

        return UploadIngestionResponse(
            status="completed",
            message=f"Successfully processed {processed_count} out of {len(files)} files",
            processed_files=processed_count
        )
    except Exception as e:
        logger.error(f"Error in upload and ingestion: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error in upload and ingestion: {str(e)}")

@router.get("/status/{job_id}", response_model=IngestionResponse)
async def get_ingestion_status(job_id: str):
    """
    Get the status of an ingestion job.
    Note: This is a simplified implementation. In a production system,
    you would store job status in a database.
    """
    # In a real implementation, you would check the database for job status
    # For now, we'll just return a placeholder
    return IngestionResponse(
        job_id=job_id,
        status="completed",  # Placeholder
        message=f"Status for job {job_id}",
        details={"estimated_completion": "N/A"}
    )