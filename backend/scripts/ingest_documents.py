#!/usr/bin/env python3
"""
Document ingestion script for the Physical AI & Humanoid Robotics book.

This script ingests Docusaurus markdown files from the website/docs directory
into the RAG system's vector database for querying.
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import List, Dict, Any

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipelines.document_ingestion import DocumentIngestionPipeline, IngestionConfig
from services.rag_service import RAGService
from utils.document_processor import DocumentProcessor


async def ingest_book_documents(docs_directory: str, chunk_size: int = 1000, overlap: int = 100) -> Dict[str, Any]:
    """
    Ingest all book documents from the specified directory.

    Args:
        docs_directory: Path to the Docusaurus docs directory
        chunk_size: Size of text chunks for processing
        overlap: Overlap between chunks

    Returns:
        Dictionary with ingestion results
    """
    print(f"Starting document ingestion from: {docs_directory}")

    # Create ingestion config
    config = IngestionConfig(
        chunk_size=chunk_size,
        overlap=overlap,
        max_documents=None  # Process all documents
    )

    # Create ingestion pipeline
    pipeline = DocumentIngestionPipeline(config)

    # Ingest documents from the directory
    result = await pipeline.ingest_from_directory(
        docs_directory,
        file_extensions=[".md"]  # Only process markdown files
    )

    return result


async def main():
    """Main function to run the document ingestion script."""
    # Get the docs directory - assuming it's relative to the backend directory
    docs_dir = Path(__file__).parent.parent.parent / "website" / "docs"

    if not docs_dir.exists():
        print(f"Error: Docs directory does not exist at {docs_dir}")
        print("Please make sure the website/docs directory exists with book content")
        return 1

    print(f"Found docs directory: {docs_dir}")

    # Get environment variables for configuration
    chunk_size = int(os.getenv("CHUNK_SIZE", "1000"))
    overlap = int(os.getenv("OVERLAP", "100"))

    print(f"Using chunk_size: {chunk_size}, overlap: {overlap}")

    try:
        # Run the ingestion
        result = await ingest_book_documents(
            str(docs_dir),
            chunk_size=chunk_size,
            overlap=overlap
        )

        print("\nIngestion completed successfully!")
        print(f"Files processed: {result.get('files_processed', 0)}")
        print(f"Document chunks created: {result.get('document_chunks', 0)}")

        ingestion_result = result.get('ingestion_result', {})
        if ingestion_result:
            print(f"Ingestion status: {ingestion_result.get('status', 'unknown')}")
            print(f"Documents processed: {ingestion_result.get('documents_processed', 0)}")
            print(f"Documents failed: {ingestion_result.get('documents_failed', 0)}")

        return 0

    except Exception as e:
        print(f"Error during ingestion: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
