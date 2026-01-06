import asyncio
import os
import sys
from pathlib import Path

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent))

from scripts.ingest_documents import ingest_book_documents
from pipelines.document_ingestion import DocumentIngestionPipeline, IngestionConfig


async def test_document_ingestion():
    """
    Test document ingestion with book content from website/docs/
    """
    print("Testing document ingestion with book content...")

    # Get the docs directory - assuming it's relative to the backend directory
    docs_dir = Path(__file__).parent.parent / "website" / "docs"

    if not docs_dir.exists():
        print(f"Error: Docs directory does not exist at {docs_dir}")
        print("Please make sure the website/docs directory exists with book content")
        return False

    print(f"Found docs directory: {docs_dir}")

    # List files in the docs directory
    doc_files = list(docs_dir.glob("*.md"))
    print(f"Found {len(doc_files)} markdown files in docs directory")

    if len(doc_files) == 0:
        print("No markdown files found in docs directory")
        return False

    for doc_file in doc_files[:5]:  # Show first 5 files
        print(f"  - {doc_file.name}")

    if len(doc_files) > 5:
        print(f"  ... and {len(doc_files) - 5} more files")

    try:
        # Test with a small chunk size for testing
        result = await ingest_book_documents(
            str(docs_dir),
            chunk_size=500,  # Smaller chunks for testing
            overlap=50
        )

        print(f"\nIngestion test completed!")
        print(f"Files processed: {result.get('files_processed', 0)}")
        print(f"Document chunks created: {result.get('document_chunks', 0)}")

        ingestion_result = result.get('ingestion_result', {})
        if ingestion_result:
            print(f"Ingestion status: {ingestion_result.get('status', 'unknown')}")
            print(f"Documents processed: {ingestion_result.get('documents_processed', 0)}")
            print(f"Documents failed: {ingestion_result.get('documents_failed', 0)}")

        return True

    except Exception as e:
        print(f"Error during ingestion test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function to run the document ingestion test."""
    print("Starting document ingestion test...")

    # Run the async test
    success = asyncio.run(test_document_ingestion())

    if success:
        print("\nDocument ingestion test completed successfully!")
        return 0
    else:
        print("\nDocument ingestion test failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())

