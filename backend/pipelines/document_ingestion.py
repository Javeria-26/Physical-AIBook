import asyncio
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
from dataclasses import dataclass

from utils.document_processor import DocumentProcessor
from services.rag_service import RAGService
from models.rag_models import Document
from services.database_service import DatabaseService, get_db

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class IngestionConfig:
    """Configuration for document ingestion."""
    chunk_size: int = 1000
    overlap: int = 100
    max_documents: Optional[int] = None
    update_existing: bool = True
    batch_size: int = 10

class DocumentIngestionPipeline:
    def __init__(self, config: IngestionConfig = None):
        self.config = config or IngestionConfig()
        self.rag_service = RAGService()

    async def ingest_from_directory(self, directory_path: str, file_extensions: List[str] = None) -> Dict[str, Any]:
        """
        Ingest documents from a directory.

        Args:
            directory_path: Path to the directory containing documents
            file_extensions: List of file extensions to process (e.g., ['.md', '.txt', '.pdf'])

        Returns:
            Dictionary with ingestion results
        """
        if file_extensions is None:
            file_extensions = ['.md', '.txt', '.html', '.htm']

        directory = Path(directory_path)
        if not directory.exists():
            raise FileNotFoundError(f"Directory does not exist: {directory_path}")

        # Find all files with specified extensions
        files = []
        for ext in file_extensions:
            files.extend(directory.rglob(f"*{ext}"))

        logger.info(f"Found {len(files)} files to process")

        # Process documents
        all_doc_chunks = []
        for file_path in files:
            try:
                logger.info(f"Processing file: {file_path}")
                doc_chunks = await DocumentProcessor.process_document_file(str(file_path))
                all_doc_chunks.extend(doc_chunks)

                # Apply max_documents limit
                if self.config.max_documents and len(all_doc_chunks) >= self.config.max_documents:
                    logger.info(f"Reached max documents limit of {self.config.max_documents}")
                    break
            except Exception as e:
                logger.error(f"Error processing file {file_path}: {str(e)}")
                continue

        logger.info(f"Processed {len(all_doc_chunks)} document chunks from {len(files)} files")

        # Convert to Document models
        documents = self._convert_to_documents(all_doc_chunks)

        # Ingest into RAG system
        result = await self.rag_service.ingest_documents(documents)

        return {
            "status": "completed",
            "files_processed": len(files),
            "document_chunks": len(documents),
            "ingestion_result": result
        }

    async def ingest_from_single_document(self, title: str, content: str, source: str = "manual") -> Dict[str, Any]:
        """Ingest a single document directly."""
        try:
            # Chunk the content
            chunks = DocumentProcessor.chunk_text(
                content,
                chunk_size=self.config.chunk_size,
                overlap=self.config.overlap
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
                        "created_at": datetime.utcnow().isoformat()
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

    async def ingest_from_text_list(self, texts: List[str], source: str = "text_list") -> Dict[str, Any]:
        """Ingest a list of text strings."""
        try:
            documents = []
            for i, text in enumerate(texts):
                doc = Document(
                    title=f"Document {i+1}",
                    content=text,
                    source=source,
                    metadata={
                        "index": i,
                        "source_type": "text_list",
                        "created_at": datetime.utcnow().isoformat()
                    }
                )
                documents.append(doc)

            # Ingest into RAG system
            result = await self.rag_service.ingest_documents(documents)

            return {
                "status": "completed",
                "documents": len(documents),
                "ingestion_result": result
            }
        except Exception as e:
            logger.error(f"Error ingesting text list: {str(e)}")
            raise

    def _convert_to_documents(self, doc_chunks: List[Dict[str, Any]]) -> List[Document]:
        """Convert processed document chunks to Document models."""
        documents = []
        for chunk_data in doc_chunks:
            doc = Document(
                title=chunk_data["title"],
                content=chunk_data["content"],
                source=chunk_data["source"],
                metadata=chunk_data["metadata"]
            )
            documents.append(doc)
        return documents

    async def update_document(self, doc_id: str, new_content: str, title: str = None) -> Dict[str, Any]:
        """Update an existing document."""
        # For now, this is a simplified implementation
        # In a full implementation, you would need to handle vector updates
        logger.info(f"Updating document {doc_id}")

        # Delete the old document (simplified approach - in practice you might want to update vectors)
        # Then add the new one

        # For now, just create a new document with the same ID
        doc = Document(
            id=doc_id,
            title=title or f"Updated Document {doc_id}",
            content=new_content,
            source="updated",
            metadata={
                "updated_at": datetime.utcnow().isoformat()
            }
        )

        result = await self.rag_service.ingest_documents([doc])
        return result

    async def delete_document(self, doc_id: str) -> bool:
        """Delete a document (placeholder - actual implementation would require Qdrant support)."""
        logger.warning("Document deletion not fully implemented in this version")
        # Actual implementation would require deleting from Qdrant collection
        return True

# Convenience function to create and run the pipeline
async def run_ingestion_pipeline(
    source: str,
    source_type: str = "directory",  # "directory", "single", "text_list"
    file_extensions: List[str] = None,
    config: IngestionConfig = None
) -> Dict[str, Any]:
    """
    Run the document ingestion pipeline with specified parameters.

    Args:
        source: Path or content to ingest
        source_type: Type of source ("directory", "single", "text_list")
        file_extensions: File extensions to process (for directory type)
        config: Ingestion configuration

    Returns:
        Dictionary with ingestion results
    """
    pipeline = DocumentIngestionPipeline(config)

    if source_type == "directory":
        return await pipeline.ingest_from_directory(source, file_extensions)
    elif source_type == "single":
        # For single source, we expect a dict with title and content
        import json
        source_data = json.loads(source)  # In practice, you'd have the actual data
        return await pipeline.ingest_from_single_document(
            source_data["title"],
            source_data["content"],
            source_data.get("source", "manual")
        )
    elif source_type == "text_list":
        # In practice, source would be a list of texts
        return await pipeline.ingest_from_text_list([source])
    else:
        raise ValueError(f"Unknown source_type: {source_type}")

# Example usage
async def main():
    # Example 1: Ingest from a directory
    config = IngestionConfig(chunk_size=800, overlap=50, max_documents=50)
    pipeline = DocumentIngestionPipeline(config)

    # Ingest the book documents
    result = await pipeline.ingest_from_directory(
        "../website/docs",
        file_extensions=[".md"]
    )

    print("Ingestion completed!")
    print(f"Files processed: {result['files_processed']}")
    print(f"Document chunks: {result['document_chunks']}")
    print(f"Details: {result['ingestion_result']}")

if __name__ == "__main__":
    asyncio.run(main())