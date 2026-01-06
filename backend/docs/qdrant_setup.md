# Qdrant Cloud Setup Guide

This guide explains how to set up Qdrant Cloud for the Physical AI & Humanoid Robotics RAG system.

## Prerequisites

1. Sign up for a Qdrant Cloud account at [https://cloud.qdrant.io/](https://cloud.qdrant.io/)
2. Create a new cluster in your preferred region
3. Note down your cluster URL and API key

## Configuration

1. Create a collection for your documents:
   - Collection name: `physical_ai_book`
   - Vector size: 1536 (for OpenAI text-embedding-ada-002)
   - Distance function: Cosine

2. Update your `.env` file with your Qdrant credentials:
   ```bash
   QDRANT_URL=your_cluster_url
   QDRANT_API_KEY=your_api_key
   ```

## Collection Schema

The collection will store documents with the following payload structure:

```json
{
  "content": "Document content here...",
  "title": "Document title",
  "source": "Source identifier",
  "metadata": {
    "file_name": "original_file.md",
    "chunk_index": 0,
    "total_chunks": 5
  },
  "created_at": "2023-12-07T10:00:00Z",
  "updated_at": "2023-12-07T10:00:00Z"
}
```

## Testing Connection

To test your Qdrant connection, run:

```bash
curl -X GET "${QDRANT_URL}/collections" \
  -H "api-key: ${QDRANT_API_KEY}"
```

## Scaling Considerations

- For production, consider using Qdrant's managed clusters
- Monitor your vector storage usage
- Plan for backup and recovery procedures