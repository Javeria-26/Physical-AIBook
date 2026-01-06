import asyncio
import openai
from typing import List, Dict, Any, Optional
import os
from dotenv import load_dotenv
import logging
import numpy as np

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class OpenAIClient:
    def __init__(self):
        # Set OpenAI API key
        openai.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        self.embedding_model = os.getenv("EMBEDDING_MODEL", "text-embedding-ada-002")

    async def health_check(self) -> Dict[str, Any]:
        """Check the health of the OpenAI connection."""
        try:
            # Make a simple request to check if the API is accessible
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[{"role": "user", "content": "health check"}],
                max_tokens=5,
                temperature=0
            )
            return {
                "status": "healthy",
                "model": self.model
            }
        except Exception as e:
            logger.error(f"OpenAI health check failed: {str(e)}")
            raise

    async def generate_text(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7) -> str:
        """Generate text using OpenAI's API."""
        try:
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant for the Physical AI & Humanoid Robotics book. Answer based only on the provided context."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=1,
                frequency_penalty=0,
                presence_penalty=0
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error generating text: {str(e)}")
            raise

    async def create_embedding(self, text: str) -> List[float]:
        """Create an embedding for the given text."""
        try:
            # Truncate text if it's too long (OpenAI has token limits)
            max_length = 8191  # Maximum for text-embedding-ada-002
            if len(text) > max_length:
                text = text[:max_length]
                logger.warning(f"Text truncated to {max_length} characters for embedding")

            response = await openai.Embedding.acreate(
                input=text,
                model=self.embedding_model
            )
            embedding = response.data[0].embedding
            return embedding
        except Exception as e:
            logger.error(f"Error creating embedding: {str(e)}")
            raise

    async def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a batch of texts."""
        try:
            # Split texts into batches to respect API limits
            batch_size = 20  # OpenAI recommends batches of 20 or fewer
            all_embeddings = []

            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]

                # Truncate texts if they're too long
                truncated_batch = []
                for text in batch:
                    if len(text) > 8191:
                        text = text[:8191]
                        logger.warning(f"Text truncated to 8191 characters for embedding")
                    truncated_batch.append(text)

                response = await openai.Embedding.acreate(
                    input=truncated_batch,
                    model=self.embedding_model
                )

                batch_embeddings = [item.embedding for item in response.data]
                all_embeddings.extend(batch_embeddings)

            return all_embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings batch: {str(e)}")
            raise