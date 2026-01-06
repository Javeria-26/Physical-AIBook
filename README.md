# Physical AI & Humanoid Robotics Book with RAG Chatbot

This repository contains the implementation of an AI-native technical book on Physical AI systems, embodied intelligence, humanoid robotics, and integrated RAG-based learning support. The system combines a Docusaurus-based frontend for the book content with a FastAPI backend for RAG capabilities.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Local Development Setup](#local-development-setup)
- [Deployment](#deployment)
- [Features](#features)
- [API Endpoints](#api-endpoints)
- [Environment Variables](#environment-variables)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

## Overview

The Physical AI & Humanoid Robotics book is an interactive learning platform that combines comprehensive educational content with an AI-powered chatbot. The system uses Retrieval-Augmented Generation (RAG) to provide contextually relevant answers based on the book content.

### Key Components

- **Frontend**: Docusaurus-based documentation site with integrated chatbot
- **Backend**: FastAPI service with Qdrant vector storage and OpenAI integration
- **Database**: PostgreSQL for metadata and conversation history
- **AI Integration**: OpenAI for embeddings and text generation

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   External      │
│   (Docusaurus)  │◄──►│   (FastAPI)     │◄──►│   Services      │
│                 │    │                 │    │                 │
│  - Book Content │    │  - RAG Service  │    │  - OpenAI       │
│  - Chatbot UI   │    │  - Qdrant       │    │  - Qdrant       │
│  - Documentation│    │  - PostgreSQL   │    │  - PostgreSQL   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Prerequisites

- Node.js (v18 or higher)
- Python (v3.9 or higher)
- Docker (for containerized deployment)
- OpenAI API key
- Qdrant vector database (cloud or self-hosted)
- PostgreSQL database (cloud or self-hosted)

## Local Development Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Frontend Setup (Docusaurus)

```bash
# Navigate to the website directory
cd website

# Install dependencies
npm install

# Start the development server
npm start
```

The frontend will be available at `http://localhost:3000`.

### 3. Backend Setup (FastAPI)

```bash
# Navigate to the backend directory
cd backend

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables (see Environment Variables section)
cp .env.example .env
# Edit .env with your API keys and configuration

# Start the backend server
uvicorn main:app --reload
```

The backend will be available at `http://localhost:8000`.

### 4. Initialize Database and Ingest Documents

```bash
# In the backend directory
cd backend

# Initialize the database
python scripts/init_db.py

# Ingest book documents into the vector database
python scripts/ingest_documents.py
```

## Deployment

### Frontend Deployment (GitHub Pages)

1. Build the site:
   ```bash
   cd website
   npm run build
   ```

2. The build output will be in `website/build/` which can be deployed to GitHub Pages or any static hosting service.

3. GitHub Actions workflow is configured in `.github/workflows/deploy.yml` for automatic deployment.

### Backend Deployment

The backend can be deployed using Docker or directly to cloud platforms:

#### Docker Deployment

```bash
# Build and run with Docker Compose
cd backend
docker-compose up -d
```

#### Cloud Deployment

See the detailed deployment guide in `backend/docs/deployment-guide.md` for instructions on deploying to various cloud platforms (Render, Heroku, AWS, etc.).

## Features

### Book Content
- Comprehensive modules on Physical AI, ROS 2, Digital Twins, NVIDIA Isaac, and Vision-Language-Action systems
- Interactive documentation with code examples
- Capstone project on autonomous humanoid robots

### RAG Chatbot
- Natural language queries about book content
- Context-aware responses based on vector search
- Source attribution for generated answers
- Text selection integration for contextual queries

### Document Processing
- Automated ingestion of Docusaurus markdown files
- Smart chunking algorithms for optimal retrieval
- Vector storage in Qdrant for semantic search

## API Endpoints

### Backend API (default: http://localhost:8000)

- `GET /api/v1/health` - Health check
- `POST /api/v1/rag/chat` - Chat with RAG system
- `POST /api/v1/rag/query` - Query documents
- `POST /api/v1/ingestion/ingest` - Ingest documents
- `POST /api/v1/ingestion/upload-and-ingest` - Upload and ingest files

### Frontend Integration

The chatbot component is integrated into the Docusaurus site and communicates with the backend API.

## Environment Variables

Create a `.env` file in the `backend/` directory based on `.env.example`:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Qdrant Configuration
QDRANT_URL=your_qdrant_cluster_url_here
QDRANT_API_KEY=your_qdrant_api_key_here

# Database Configuration
NEON_DATABASE_URL=postgresql://username:password@ep-xxx.us-east-1.aws.neon.tech/dbname

# Application Configuration
PORT=8000
```

## Project Structure

```
.
├── backend/                 # FastAPI backend
│   ├── api/                 # API routes
│   ├── models/              # Data models
│   ├── services/            # Business logic
│   ├── utils/               # Utility functions
│   ├── pipelines/           # Processing pipelines
│   ├── scripts/             # Deployment scripts
│   ├── docs/                # Documentation
│   ├── main.py              # Application entry point
│   ├── requirements.txt     # Python dependencies
│   └── .env.example        # Environment variables template
├── website/                 # Docusaurus frontend
│   ├── docs/                # Book content
│   ├── src/                 # Source code
│   │   └── components/      # React components (chatbot)
│   ├── static/              # Static assets
│   ├── package.json         # Node.js dependencies
│   └── docusaurus.config.ts # Docusaurus configuration
├── specs/                   # Specification documents
├── .github/                 # GitHub configuration
│   └── workflows/           # CI/CD workflows
└── README.md               # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Commit your changes (`git commit -m 'Add some amazing feature'`)
5. Push to the branch (`git push origin feature/amazing-feature`)
6. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.