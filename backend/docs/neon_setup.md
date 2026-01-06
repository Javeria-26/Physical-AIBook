# Neon Serverless Postgres Setup Guide

This guide explains how to set up Neon Serverless Postgres for the Physical AI & Humanoid Robotics RAG system.

## Prerequisites

1. Sign up for a Neon account at [https://neon.tech/](https://neon.tech/)
2. Create a new project in your Neon dashboard
3. Note down your connection string

## Database Schema

The system uses the following tables:

### document_metadata
Stores metadata about ingested documents:
- `id`: Primary key
- `doc_id`: Unique document identifier
- `title`: Document title
- `source`: Document source
- `content_hash`: Hash for change detection
- `metadata`: Additional metadata in JSON format
- `created_at`, `updated_at`: Timestamps

### chat_sessions
Tracks chat sessions:
- `id`: Primary key
- `session_id`: Unique session identifier
- `user_id`: Optional user identifier
- `created_at`, `updated_at`: Timestamps

### chat_messages
Stores chat message history:
- `id`: Primary key
- `session_id`: Reference to chat session
- `role`: Message role (user/assistant)
- `content`: Message content
- `timestamp`: When the message was created
- `token_count`: Optional token count

### ingestion_logs
Tracks document ingestion jobs:
- `id`: Primary key
- `job_id`: Unique job identifier
- `status`: Job status (pending, processing, completed, failed)
- `documents_processed`, `documents_failed`: Counters
- `total_documents`: Total documents in job
- `started_at`, `completed_at`: Job timestamps

## Configuration

1. Get your Neon connection string from the dashboard
2. Update your `.env` file:
   ```bash
   NEON_DATABASE_URL=postgresql://username:password@ep-xxx.us-east-1.aws.neon.tech/dbname?sslmode=require
   ```

## Initializing the Database

Run the initialization script to create tables:

```bash
cd backend
python scripts/init_db.py
```

## Connection Pooling

The application uses SQLAlchemy's connection pooling with:
- `pool_pre_ping`: Verifies connections before use
- `pool_recycle`: Recycles connections every 5 minutes

## Scaling Considerations

- Neon Serverless automatically scales based on usage
- Monitor your compute time and data transfer
- Consider connection limits for high-traffic applications