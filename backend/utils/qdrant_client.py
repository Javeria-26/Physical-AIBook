import asyncio
from typing import List, Dict, Any, Optional
from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams
import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class QdrantClient:
    def __init__(self):
        # Initialize Qdrant client
        self.client = AsyncQdrantClient(
            url=os.getenv("QDRANT_URL"),
            api_key=os.getenv("QDRANT_API_KEY"),
            prefer_grpc=True
        )
        self.vector_size = int(os.getenv("VECTOR_SIZE", "1536"))  # Default to OpenAI embedding size

    async def health_check(self) -> Dict[str, Any]:
        """Check the health of the Qdrant connection."""
        try:
            # Get cluster status
            cluster_info = await self.client.get_collections()
            return {
                "status": "healthy",
                "collections": [collection.name for collection in cluster_info.collections]
            }
        except Exception as e:
            logger.error(f"Qdrant health check failed: {str(e)}")
            raise

    async def create_collection(self, collection_name: str):
        """Create a collection in Qdrant if it doesn't exist."""
        try:
            # Check if collection exists
            try:
                await self.client.get_collection(collection_name)
                logger.info(f"Collection {collection_name} already exists")
                return
            except:
                # Collection doesn't exist, create it
                pass

            # Create collection
            await self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE
                )
            )
            logger.info(f"Created collection {collection_name}")
        except Exception as e:
            logger.error(f"Error creating collection: {str(e)}")
            raise

    async def upload_points(self, collection_name: str, points: List[Dict[str, Any]]):
        """Upload points to the specified collection."""
        try:
            # Prepare points in Qdrant format
            qdrant_points = []
            for point in points:
                qdrant_point = models.PointStruct(
                    id=point["id"],
                    vector=point["vector"],
                    payload=point["payload"]
                )
                qdrant_points.append(qdrant_point)

            # Upload points
            await self.client.upsert(
                collection_name=collection_name,
                points=qdrant_points
            )
            logger.info(f"Uploaded {len(points)} points to {collection_name}")
        except Exception as e:
            logger.error(f"Error uploading points: {str(e)}")
            raise

    async def search(self, collection_name: str, query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents in the collection."""
        try:
            # This would require embedding the query text
            # For now, we'll implement a basic search
            # In a real implementation, you'd create an embedding of query_text
            # and use it for semantic search

            # For this example, we'll use a keyword search approach
            # But in reality, you'd create an embedding of the query_text
            # and use the vector search capability

            # This is a placeholder - in a real implementation:
            # 1. Create embedding of query_text using OpenAI or similar
            # 2. Use vector search to find similar documents

            search_results = await self.client.search(
                collection_name=collection_name,
                query_vector=[0.0] * self.vector_size,  # Placeholder - should be actual embedding
                limit=top_k
            )

            # Format results
            results = []
            for hit in search_results:
                results.append({
                    "id": hit.id,
                    "content": hit.payload.get("content", ""),
                    "metadata": hit.payload,
                    "score": hit.score
                })

            return results
        except Exception as e:
            logger.error(f"Error searching: {str(e)}")
            raise

    async def delete_collection(self, collection_name: str):
        """Delete a collection from Qdrant."""
        try:
            await self.client.delete_collection(collection_name)
            logger.info(f"Deleted collection {collection_name}")
        except Exception as e:
            logger.error(f"Error deleting collection: {str(e)}")
            raise