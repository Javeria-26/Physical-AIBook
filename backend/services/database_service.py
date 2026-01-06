from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime
from uuid import uuid4

from models.database import DocumentMetadata, ChatSession, ChatMessage, IngestionLog, get_db
from models.rag_models import Document

logger = logging.getLogger(__name__)

class DatabaseService:
    def __init__(self, db: Session):
        self.db = db

    def save_document_metadata(self, document: Document) -> DocumentMetadata:
        """Save document metadata to the database."""
        try:
            # Calculate content hash for change detection
            import hashlib
            content_hash = hashlib.md5(document.content.encode()).hexdigest()

            # Check if document already exists
            existing_doc = self.db.query(DocumentMetadata).filter(
                DocumentMetadata.doc_id == document.id
            ).first()

            if existing_doc:
                # Update existing document
                existing_doc.title = document.title
                existing_doc.source = document.source
                existing_doc.content_hash = content_hash
                existing_doc.metadata = document.metadata
                existing_doc.updated_at = datetime.utcnow()
                self.db.commit()
                self.db.refresh(existing_doc)
                return existing_doc
            else:
                # Create new document record
                db_document = DocumentMetadata(
                    doc_id=document.id,
                    title=document.title,
                    source=document.source,
                    content_hash=content_hash,
                    metadata=document.metadata
                )
                self.db.add(db_document)
                self.db.commit()
                self.db.refresh(db_document)
                return db_document
        except SQLAlchemyError as e:
            logger.error(f"Database error saving document metadata: {str(e)}")
            self.db.rollback()
            raise
        except Exception as e:
            logger.error(f"Error saving document metadata: {str(e)}")
            raise

    def get_document_by_id(self, doc_id: str) -> Optional[DocumentMetadata]:
        """Get document metadata by ID."""
        try:
            return self.db.query(DocumentMetadata).filter(
                DocumentMetadata.doc_id == doc_id
            ).first()
        except SQLAlchemyError as e:
            logger.error(f"Database error getting document: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error getting document: {str(e)}")
            raise

    def create_chat_session(self, user_id: Optional[str] = None) -> ChatSession:
        """Create a new chat session."""
        try:
            session = ChatSession(
                session_id=str(uuid4()),
                user_id=user_id
            )
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)
            return session
        except SQLAlchemyError as e:
            logger.error(f"Database error creating chat session: {str(e)}")
            self.db.rollback()
            raise
        except Exception as e:
            logger.error(f"Error creating chat session: {str(e)}")
            raise

    def save_chat_message(self, session_id: str, role: str, content: str, token_count: Optional[int] = None) -> ChatMessage:
        """Save a chat message to the database."""
        try:
            message = ChatMessage(
                session_id=session_id,
                role=role,
                content=content,
                token_count=token_count
            )
            self.db.add(message)
            self.db.commit()
            self.db.refresh(message)
            return message
        except SQLAlchemyError as e:
            logger.error(f"Database error saving chat message: {str(e)}")
            self.db.rollback()
            raise
        except Exception as e:
            logger.error(f"Error saving chat message: {str(e)}")
            raise

    def get_chat_history(self, session_id: str, limit: int = 50) -> List[ChatMessage]:
        """Get chat history for a session."""
        try:
            return self.db.query(ChatMessage).filter(
                ChatMessage.session_id == session_id
            ).order_by(ChatMessage.timestamp.desc()).limit(limit).all()
        except SQLAlchemyError as e:
            logger.error(f"Database error getting chat history: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error getting chat history: {str(e)}")
            raise

    def create_ingestion_log(self, total_documents: int) -> IngestionLog:
        """Create an ingestion log entry."""
        try:
            log = IngestionLog(
                job_id=str(uuid4()),
                total_documents=total_documents,
                status="pending"
            )
            self.db.add(log)
            self.db.commit()
            self.db.refresh(log)
            return log
        except SQLAlchemyError as e:
            logger.error(f"Database error creating ingestion log: {str(e)}")
            self.db.rollback()
            raise
        except Exception as e:
            logger.error(f"Error creating ingestion log: {str(e)}")
            raise

    def update_ingestion_log(self, job_id: str, status: str, processed: int = None, failed: int = None, error: str = None) -> IngestionLog:
        """Update an ingestion log entry."""
        try:
            log = self.db.query(IngestionLog).filter(IngestionLog.job_id == job_id).first()
            if log:
                log.status = status
                if processed is not None:
                    log.documents_processed = processed
                if failed is not None:
                    log.documents_failed = failed
                if error:
                    log.error_message = error
                if status in ["completed", "failed"]:
                    log.completed_at = datetime.utcnow()

                self.db.commit()
                self.db.refresh(log)
                return log
            else:
                raise ValueError(f"Ingestion log with job_id {job_id} not found")
        except SQLAlchemyError as e:
            logger.error(f"Database error updating ingestion log: {str(e)}")
            self.db.rollback()
            raise
        except Exception as e:
            logger.error(f"Error updating ingestion log: {str(e)}")
            raise

    def get_ingestion_logs(self, limit: int = 100) -> List[IngestionLog]:
        """Get recent ingestion logs."""
        try:
            return self.db.query(IngestionLog).order_by(
                IngestionLog.started_at.desc()
            ).limit(limit).all()
        except SQLAlchemyError as e:
            logger.error(f"Database error getting ingestion logs: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error getting ingestion logs: {str(e)}")
            raise