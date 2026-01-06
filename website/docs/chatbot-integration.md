---
sidebar_position: 8
---

# Chatbot Integration

## Overview

The Physical AI & Humanoid Robotics book includes an integrated RAG (Retrieval-Augmented Generation) chatbot that allows readers to ask questions about the book content and get contextually relevant answers.

## How It Works

The chatbot uses a combination of technologies:

- **FastAPI Backend**: Handles the API requests and orchestration
- **Qdrant Vector Database**: Stores document embeddings for semantic search
- **OpenAI Integration**: Generates natural language responses
- **Neon Postgres**: Stores metadata and conversation history
- **Docusaurus Integration**: Frontend component embedded in the documentation

## Using the Chatbot

### Asking Questions

Simply type your question in the chat input field. The chatbot will search the book content for relevant information and generate a response based on that context.

### Using Selected Text as Context

You can select text from any page in the book and then ask the chatbot a question. The selected text will be provided as additional context to help the chatbot give more specific answers.

## Technical Architecture

### Backend Services

The backend consists of:

- **RAG Service**: Orchestrates document retrieval and response generation
- **Qdrant Client**: Handles vector storage and similarity search
- **OpenAI Client**: Manages embeddings and text generation
- **Database Service**: Manages metadata and conversation history

### Frontend Component

The chatbot is implemented as a Docusaurus React component that:

- Communicates with the backend API
- Manages conversation state
- Displays sources for generated responses
- Integrates with page text selection

## API Endpoints

The backend provides the following endpoints:

- `POST /api/v1/rag/chat` - Main chat endpoint
- `POST /api/v1/rag/query` - Direct query endpoint
- `POST /api/v1/rag/ingest` - Document ingestion endpoint
- `GET /api/v1/health` - Health check endpoint

## Security Considerations

- All API calls are made to your backend service
- No direct access to OpenAI keys from the frontend
- CORS policies should be configured appropriately for production
- Input validation is performed on both frontend and backend

## Customization

You can customize the chatbot by:

- Modifying the React component in `src/components/Chatbot`
- Adjusting the prompt engineering in the backend
- Changing the styling in the CSS module
- Configuring the OpenAI parameters in the backend

## Troubleshooting

### Common Issues

1. **API Connection Errors**: Ensure your backend service is running and accessible
2. **Slow Responses**: Check your OpenAI and Qdrant connection speeds
3. **No Results**: Verify that documents have been properly ingested into the system

### Environment Variables

Make sure these variables are set in your backend:

```bash
OPENAI_API_KEY=your_key_here
QDRANT_URL=your_cluster_url
QDRANT_API_KEY=your_key_here
NEON_DATABASE_URL=your_neon_connection_string
```

## Performance Optimization

The system is designed to be efficient:

- Documents are chunked and embedded for optimal retrieval
- Conversations are maintained client-side to reduce API calls
- Loading states provide feedback during processing
- Error handling ensures graceful degradation

## Privacy and Data Usage

- Conversations are stored in your database for continuity
- Document content is used only for the RAG process
- No personal data is collected without consent
- All data remains under your control