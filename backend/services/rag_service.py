import asyncio
from typing import List, Dict, Any, Optional
from uuid import UUID
import logging
from datetime import datetime

from models.rag_models import Document, QueryRequest, QueryResponse
from utils.qdrant_client import QdrantClient
from utils.openai_client import OpenAIClient
from services.database_service import DatabaseService
from models.database import get_db

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self):
        self.qdrant_client = QdrantClient()
        self.openai_client = OpenAIClient()
        self.collection_name = "physical_ai_book"

    async def health_check(self) -> Dict[str, Any]:
        """Check the health of the RAG service and its dependencies."""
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

    async def query(self, query: str, top_k: int = 5) -> QueryResponse:
        """Query the RAG system with a question and return a response."""
        try:
            logger.info(f"Querying with: {query[:50]}...")

            # Search for relevant documents in Qdrant
            search_results = await self.qdrant_client.search(
                collection_name=self.collection_name,
                query_text=query,
                top_k=top_k
            )

            # Extract content from search results
            sources = []
            context_parts = []

            for result in search_results:
                sources.append({
                    "id": result["id"],
                    "title": result["metadata"].get("title", ""),
                    "source": result["metadata"].get("source", ""),
                    "score": result["score"]
                })
                context_parts.append(result["content"])

            # Combine context
            context = "\n\n".join(context_parts)

            # Create QueryResponse
            response = QueryResponse(
                query=query,
                results=search_results,
                sources=sources,
                context=context,
                retrieved_count=len(search_results)
            )

            return response
        except Exception as e:
            logger.error(f"Error in query: {str(e)}")
            raise

    async def generate_response(self, query: str, context: str, max_tokens: int = 500, temperature: float = 0.7) -> str:
        """Generate a response using OpenAI based on the provided context."""
        try:
            # Create a prompt that emphasizes using only the provided context
            prompt = f"""
            You are an AI assistant for the Physical AI & Humanoid Robotics book.
            Answer the user's question based ONLY on the provided context.
            Do not use any external knowledge or make up information.

            Context:
            {context}

            Question: {query}

            Answer:
            """

            response = await self.openai_client.generate_text(
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature
            )

            return response
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise

    async def ingest_documents(self, documents: List[Document]) -> Dict[str, Any]:
        """Ingest documents into the vector store."""
        try:
            logger.info(f"Ingesting {len(documents)} documents")

            # Create ingestion log
            from models.database import get_db
            from services.database_service import DatabaseService

            db_gen = get_db()
            db = next(db_gen)
            db_service = DatabaseService(db)

            try:
                log = db_service.create_ingestion_log(len(documents))

                # Prepare documents for Qdrant
                points = []
                processed_count = 0
                failed_count = 0

                for doc in documents:
                    try:
                        # Create embedding for the document content
                        embedding = await self.openai_client.create_embedding(doc.content)

                        point = {
                            "id": doc.id,
                            "vector": embedding,
                            "payload": {
                                "content": doc.content,
                                "title": doc.title,
                                "source": doc.source,
                                "metadata": doc.metadata,
                                "created_at": doc.created_at.isoformat(),
                                "updated_at": doc.updated_at.isoformat()
                            }
                        }
                        points.append(point)

                        # Save document metadata to database
                        db_service.save_document_metadata(doc)

                        processed_count += 1

                        # Update log periodically
                        if processed_count % 10 == 0:  # Update every 10 documents
                            db_service.update_ingestion_log(
                                log.job_id,
                                "processing",
                                processed=processed_count,
                                failed=failed_count
                            )
                    except Exception as doc_error:
                        logger.error(f"Error processing document {doc.id}: {str(doc_error)}")
                        failed_count += 1
                        continue

                # Upload to Qdrant
                await self.qdrant_client.upload_points(
                    collection_name=self.collection_name,
                    points=points
                )

                # Update final log status
                db_service.update_ingestion_log(
                    log.job_id,
                    "completed",
                    processed=processed_count,
                    failed=failed_count
                )

                return {
                    "status": "success",
                    "documents_processed": processed_count,
                    "documents_failed": failed_count,
                    "message": f"Successfully ingested {processed_count} out of {len(documents)} documents"
                }
            finally:
                db.close()
        except Exception as e:
            logger.error(f"Error ingesting documents: {str(e)}")
            raise

    async def create_collection(self):
        """Create the collection in Qdrant if it doesn't exist."""
        try:
            await self.qdrant_client.create_collection(
                collection_name=self.collection_name
            )
        except Exception as e:
            logger.error(f"Error creating collection: {str(e)}")
            raise