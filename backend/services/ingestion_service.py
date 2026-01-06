from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import asyncio
from pathlib import Path

from models.rag_models import Document
from models.database import IngestionLog, get_db
from services.database_service import DatabaseService
from services.rag_service import RAGService
from utils.document_processor import DocumentProcessor
from utils.qdrant_client import QdrantClient
from utils.openai_client import OpenAIClient

logger = logging.getLogger(__name__)

class IngestionService:
    def __init__(self):
        self.rag_service = RAGService()
        self.qdrant_client = QdrantClient()
        self.openai_client = OpenAIClient()
        self.collection_name = "physical_ai_book"

    async def health_check(self) -> Dict[str, Any]:
        """Check the health of the ingestion service and its dependencies."""
        try:
            # Check Qdrant connection
            qdrant_health = await self.qdrant_client.health_check()

            # Check OpenAI client
            openai_health = await self.openai_client.health_check()

            return {
                "qdrant": qdrant_health,
                "openai": openai_health,
                "status": "healthy"
            }
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            raise

    async def ingest_documents_from_directory(
        self,
        directory_path: str,
        file_extensions: Optional[List[str]] = None,
        chunk_size: int = 1000,
        overlap: int = 100
    ) -> Dict[str, Any]:
        """Ingest all documents from a directory."""
        if file_extensions is None:
            file_extensions = ['.md', '.txt', '.html', '.htm']

        directory = Path(directory_path)
        if not directory.exists():
            raise FileNotFoundError(f"Directory does not exist: {directory_path}")

        # Find all files with specified extensions
        files = []
        for ext in file_extensions:
            files.extend(directory.rglob(f"*{ext}"))

        logger.info(f"Found {len(files)} files to process in {directory_path}")

        # Process documents
        all_doc_chunks = []
        processed_count = 0
        failed_count = 0

        for file_path in files:
            try:
                logger.info(f"Processing file: {file_path}")
                doc_chunks = await DocumentProcessor.process_document_file(str(file_path))
                all_doc_chunks.extend(doc_chunks)
                processed_count += 1

            except Exception as e:
                logger.error(f"Error processing file {file_path}: {str(e)}")
                failed_count += 1
                continue

        logger.info(f"Processed {len(all_doc_chunks)} document chunks from {len(files)} files")

        # Convert to Document models
        documents = self._convert_to_documents(all_doc_chunks, chunk_size, overlap)

        # Ingest into RAG system
        ingestion_result = await self.rag_service.ingest_documents(documents)

        return {
            "status": "completed",
            "files_processed": processed_count,
            "files_failed": failed_count,
            "document_chunks": len(documents),
            "ingestion_result": ingestion_result
        }

    async def ingest_single_document(
        self,
        title: str,
        content: str,
        source: str = "manual",
        chunk_size: int = 1000,
        overlap: int = 100
    ) -> Dict[str, Any]:
        """Ingest a single document with chunking."""
        try:
            # Chunk the content
            chunks = DocumentProcessor.chunk_text(
                content,
                chunk_size=chunk_size,
                overlap=overlap
            )

            documents = []
            for i, chunk in enumerate(chunks):
                doc = Document(
                    title=f"{title} - Chunk {i+1}",
                    content=chunk,
                    source=source,
                    metadata={
                        "original_title": title,
                        "chunk_index": i,
                        "total_chunks": len(chunks),
                        "source_type": "single_document",
                        "created_at": datetime.utcnow().isoformat(),
                        "chunk_size": chunk_size,
                        "overlap": overlap
                    }
                )
                documents.append(doc)

            # Ingest into RAG system
            result = await self.rag_service.ingest_documents(documents)

            return {
                "status": "completed",
                "document_chunks": len(documents),
                "ingestion_result": result
            }
        except Exception as e:
            logger.error(f"Error ingesting single document: {str(e)}")
            raise

    async def validate_document(self, document: Document) -> Dict[str, Any]:
        """Validate a document before ingestion."""
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": []
        }

        # Check if content is not empty
        if not document.content.strip():
            validation_result["is_valid"] = False
            validation_result["errors"].append("Document content is empty")

        # Check content length
        if len(document.content) > 100000:  # 100KB limit
            validation_result["warnings"].append("Document content is very large (>100KB)")

        # Check title
        if not document.title.strip():
            validation_result["is_valid"] = False
            validation_result["errors"].append("Document title is empty")

        # Check source
        if not document.source.strip():
            validation_result["is_valid"] = False
            validation_result["errors"].append("Document source is empty")

        return validation_result

    async def validate_documents(self, documents: List[Document]) -> Dict[str, Any]:
        """Validate a list of documents before ingestion."""
        results = []
        valid_documents = []
        invalid_documents = []

        for i, doc in enumerate(documents):
            validation = await self.validate_document(doc)
            results.append({
                "index": i,
                "document_id": doc.id,
                "validation": validation
            })

            if validation["is_valid"]:
                valid_documents.append(doc)
            else:
                invalid_documents.append({
                    "document": doc,
                    "errors": validation["errors"]
                })

        return {
            "validation_results": results,
            "valid_documents": len(valid_documents),
            "invalid_documents": len(invalid_documents),
            "all_valid": len(invalid_documents) == 0
        }

    def _convert_to_documents(
        self,
        doc_chunks: List[Dict[str, Any]],
        chunk_size: int = 1000,
        overlap: int = 100
    ) -> List[Document]:
        """Convert processed document chunks to Document models."""
        documents = []
        for chunk_data in doc_chunks:
            doc = Document(
                title=chunk_data["title"],
                content=chunk_data["content"],
                source=chunk_data["source"],
                metadata={
                    **chunk_data["metadata"],
                    "chunk_size": chunk_size,
                    "overlap": overlap
                }
            )
            documents.append(doc)
        return documents

    async def get_ingestion_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get the status of an ingestion job from the database."""
        try:
            db_gen = get_db()
            db = next(db_gen)
            db_service = DatabaseService(db)

            try:
                # Look up the ingestion log
                from sqlalchemy import create_engine
                from sqlalchemy.orm import sessionmaker

                # This would fetch from the database in a real implementation
                # For now, we'll return a placeholder
                return {
                    "job_id": job_id,
                    "status": "completed",  # Placeholder
                    "progress": 100,
                    "total_documents": 0,
                    "processed": 0,
                    "failed": 0
                }
            finally:
                db.close()
        except Exception as e:
            logger.error(f"Error getting ingestion status: {str(e)}")
            raise

    async def retry_failed_ingestion(self, job_id: str) -> Dict[str, Any]:
        """Retry a failed ingestion job."""
        try:
            # Get the failed job details
            status = await self.get_ingestion_status(job_id)

            if not status or status.get("status") != "failed":
                raise ValueError(f"Job {job_id} is not in failed state")

            # Retry logic would go here
            # This is a simplified implementation
            return {
                "job_id": job_id,
                "status": "retry_initiated",
                "message": f"Retrying failed job {job_id}"
            }
        except Exception as e:
            logger.error(f"Error retrying failed ingestion: {str(e)}")
            raise