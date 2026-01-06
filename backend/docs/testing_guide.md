# Testing Guide for Physical AI & Humanoid Robotics RAG System

This guide provides comprehensive instructions for testing the RAG system.

## Testing Overview

The system includes multiple components that need to be tested:

1. **Backend API**: FastAPI endpoints
2. **Database Integration**: Neon Postgres operations
3. **Vector Storage**: Qdrant operations
4. **AI Integration**: OpenAI embeddings and generation
5. **Frontend Component**: Docusaurus chatbot
6. **End-to-End**: Complete user workflows

## Backend Testing

### Unit Tests

Create a test directory and basic unit tests:

```bash
# Create test directory
mkdir -p backend/tests
```

**Test Structure:**
```
backend/
├── tests/
│   ├── __init__.py
│   ├── test_rag_service.py
│   ├── test_database_service.py
│   ├── test_openai_client.py
│   ├── test_qdrant_client.py
│   └── conftest.py
```

### Running Tests

```bash
cd backend
pip install pytest pytest-asyncio
pytest tests/ -v
```

### API Testing

Test the main endpoints:

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Chat endpoint
curl -X POST http://localhost:8000/api/v1/rag/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "What is ROS 2?"}],
    "max_tokens": 200
  }'

# Query endpoint
curl -X POST http://localhost:8000/api/v1/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Explain ROS 2 architecture",
    "top_k": 3
  }'
```

## Frontend Testing

### Component Testing

The chatbot component can be tested using:

1. **Manual Testing**: Interact with the component in the browser
2. **Browser Automation**: Using tools like Selenium or Playwright

### Integration Testing

Test the full integration between frontend and backend:

1. Start both servers
2. Verify the chatbot can communicate with the backend
3. Test with various inputs and contexts
4. Verify error handling

## End-to-End Testing

### Document Ingestion Test

1. Start the backend
2. Run the document ingestion script:
   ```bash
   python scripts/ingest_documents.py
   ```
3. Verify documents are properly stored in Qdrant
4. Check database entries are created

### Chat Functionality Test

1. Start both frontend and backend
2. Use the chatbot to ask questions about the book content
3. Verify responses are contextually relevant
4. Test with selected text as additional context
5. Verify sources are properly displayed

### Performance Testing

1. Test response times for various query types
2. Verify the system handles concurrent users
3. Test with large documents and complex queries

## Testing Scenarios

### Happy Path Scenarios

1. **Basic Query**: User asks a simple question about the book
2. **Contextual Query**: User selects text and asks a related question
3. **Multi-turn Conversation**: User has a conversation with the bot
4. **Document Ingestion**: New documents are properly added to the system

### Error Handling Scenarios

1. **API Unavailable**: Backend is down, proper error messages shown
2. **Invalid Input**: Malformed requests are handled gracefully
3. **Rate Limiting**: API rate limits are respected
4. **Database Errors**: Database issues are handled properly

### Edge Cases

1. **Very Long Queries**: Handle lengthy user inputs
2. **No Results**: Handle queries with no relevant results
3. **Large Context**: Handle large amounts of contextual text
4. **Special Characters**: Handle special characters and formatting

## Automated Testing Setup

Create a basic test configuration:

```python
# backend/tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def sample_document():
    return {
        "title": "Test Document",
        "content": "This is a test document for the Physical AI book.",
        "source": "test_source"
    }
```

## Load Testing

For production deployments, consider load testing:

```bash
# Install load testing tool
pip install locust

# Create load test script
# backend/tests/load_test.py
from locust import HttpUser, task, between

class RAGUser(HttpUser):
    wait_time = between(1, 5)

    @task
    def chat_request(self):
        self.client.post("/api/v1/rag/chat", json={
            "messages": [{"role": "user", "content": "What is ROS 2?"}],
            "max_tokens": 100
        })
```

## Monitoring and Logging

The system includes comprehensive logging:

1. **API Logs**: All API requests and responses
2. **Error Logs**: Detailed error information
3. **Performance Metrics**: Response times and resource usage
4. **Usage Analytics**: How users interact with the system

## Deployment Testing

Before production deployment:

1. Test in a staging environment
2. Verify all environment variables are set correctly
3. Test with production-scale data
4. Verify security configurations
5. Test backup and recovery procedures