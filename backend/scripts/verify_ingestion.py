import asyncio
import sys
from pathlib import Path

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent))

from utils.qdrant_client import QdrantClient
from utils.document_processor import DocumentProcessor


async def verify_document_storage():
    """
    Verify documents are properly chunked and stored in Qdrant.
    """
    print("Verifying documents in Qdrant...")

    try:
        # Initialize Qdrant client
        qdrant_client = QdrantClient()
        
        # Check if collection exists
        collection_name = "physical_ai_book"
        collection_exists = await qdrant_client.collection_exists(collection_name)
        
        if not collection_exists:
            print(f"Collection '{collection_name}' does not exist in Qdrant")
            print("Documents may not have been ingested yet")
            return False

        # Get collection info
        collection_info = await qdrant_client.get_collection_info(collection_name)
        print(f"Collection '{collection_name}' exists")
        print(f"Points count: {collection_info.points_count}")
        print(f"Vectors count: {collection_info.vectors_count}")
        
        if collection_info.points_count == 0:
            print("No documents found in the collection")
            return False

        # Get a few sample points to verify content
        sample_points = await qdrant_client.get_points_by_ids(
            collection_name, 
            ids=[0] if collection_info.points_count > 0 else []
        )
        
        if len(sample_points) > 0:
            sample_point = sample_points[0]
            print(f"Sample point ID: {sample_point.id}")
            print(f"Sample point payload keys: {list(sample_point.payload.keys())}")
            
            if "content" in sample_point.payload:
                content_preview = sample_point.payload["content"][:200] + "..." if len(sample_point.payload["content"]) > 200 else sample_point.payload["content"]
                print(f"Content preview: {content_preview}")
        
        # Get all points to verify chunking
        all_points = await qdrant_client.get_all_points(collection_name)
        print(f"Retrieved {len(all_points)} points from Qdrant")
        
        # Analyze chunking patterns
        if len(all_points) > 0:
            # Check if documents are properly chunked
            titles = [point.payload.get("title", "") for point in all_points]
            original_titles = [title for title in titles if "Chunk" not in title or "- Chunk" in title]
            
            print(f"Found {len(original_titles)} potentially original document titles")
            
            # Check for common chunking patterns
            chunked_docs = [title for title in titles if "Chunk" in title]
            print(f"Found {len(chunked_docs)} chunked document pieces")
            
            # Sample a few chunks to verify content quality
            for i, point in enumerate(all_points[:3]):
                content = point.payload.get("content", "")
                print(f"\nSample chunk {i+1}:")
                print(f"  Title: {point.payload.get('title', 'N/A')}")
                print(f"  Content length: {len(content)} characters")
                print(f"  Content preview: {content[:100]}...")

        print("\nDocument storage verification completed successfully!")
        return True

    except Exception as e:
        print(f"Error during document verification: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function to run the document verification script."""
    print("Starting document storage verification...")

    # Run the async verification
    success = asyncio.run(verify_document_storage())

    if success:
        print("\nDocument storage verification completed successfully!")
        return 0
    else:
        print("\nDocument storage verification failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())

