import asyncio
from typing import List, Dict, Any
import re
from pathlib import Path
import markdown
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class DocumentProcessor:
    @staticmethod
    def extract_text_from_markdown(content: str) -> str:
        """Extract plain text from markdown content."""
        try:
            # Convert markdown to HTML
            html = markdown.markdown(content)
            # Extract text from HTML
            soup = BeautifulSoup(html, 'html.parser')
            text = soup.get_text()
            # Clean up the text
            text = re.sub(r'\s+', ' ', text).strip()
            return text
        except Exception as e:
            logger.error(f"Error extracting text from markdown: {str(e)}")
            return content  # Return original content if processing fails

    @staticmethod
    def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
        """Split text into overlapping chunks for better context retention."""
        try:
            sentences = re.split(r'(?<=[.!?]) +', text)
            chunks = []
            current_chunk = ""

            for sentence in sentences:
                # If adding the next sentence would exceed the chunk size
                if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
                    chunks.append(current_chunk.strip())
                    # Start a new chunk with some overlap
                    if overlap > 0:
                        # Get the last few sentences from the current chunk
                        overlap_sentences = current_chunk.split('. ')
                        if len(overlap_sentences) > 1:
                            # Use the last 1-2 sentences as overlap
                            overlap_text = '. '.join(overlap_sentences[-2:])
                            current_chunk = overlap_text + " " + sentence
                        else:
                            current_chunk = sentence
                    else:
                        current_chunk = sentence
                else:
                    current_chunk += " " + sentence

            # Add the last chunk if it exists
            if current_chunk.strip():
                chunks.append(current_chunk.strip())

            return chunks
        except Exception as e:
            logger.error(f"Error chunking text: {str(e)}")
            # Fallback: simple chunking
            return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

    @staticmethod
    async def process_document_file(file_path: str) -> List[Dict[str, Any]]:
        """Process a document file and return a list of document chunks."""
        try:
            path = Path(file_path)

            if not path.exists():
                raise FileNotFoundError(f"File does not exist: {file_path}")

            # Read the file content
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Extract text (in case of markdown)
            text = DocumentProcessor.extract_text_from_markdown(content)

            # Chunk the text
            chunks = DocumentProcessor.chunk_text(text)

            # Create document objects for each chunk
            documents = []
            for i, chunk in enumerate(chunks):
                documents.append({
                    "title": f"{path.stem} - Chunk {i+1}",
                    "content": chunk,
                    "source": str(path),
                    "metadata": {
                        "file_name": path.name,
                        "file_path": str(path),
                        "chunk_index": i,
                        "total_chunks": len(chunks)
                    }
                })

            return documents
        except Exception as e:
            logger.error(f"Error processing document file: {str(e)}")
            raise

    @staticmethod
    async def process_docusaurus_docs(docs_dir: str) -> List[Dict[str, Any]]:
        """Process all Docusaurus documentation files."""
        try:
            docs_path = Path(docs_dir)
            all_documents = []

            # Process all markdown files in the docs directory
            for md_file in docs_path.rglob("*.md"):
                try:
                    docs = await DocumentProcessor.process_document_file(str(md_file))
                    all_documents.extend(docs)
                except Exception as e:
                    logger.error(f"Error processing file {md_file}: {str(e)}")
                    continue

            return all_documents
        except Exception as e:
            logger.error(f"Error processing Docusaurus docs: {str(e)}")
            raise