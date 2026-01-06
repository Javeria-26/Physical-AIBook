# Deployment Guide for Physical AI & Humanoid Robotics Book RAG System

## Overview

This guide provides instructions for deploying the Physical AI & Humanoid Robotics book with its integrated RAG (Retrieval-Augmented Generation) chatbot system. The system consists of two main components:

1. **Frontend**: Docusaurus-based documentation site hosted on GitHub Pages
2. **Backend**: FastAPI-based RAG service that can be deployed to various cloud platforms

## Prerequisites

Before deploying, ensure you have:

- Access to a cloud platform (AWS, GCP, Azure, or Vercel/Render/Heroku)
- Qdrant vector database instance (cloud or self-hosted)
- OpenAI API key
- Neon Postgres database (or other PostgreSQL-compatible database)
- Domain name (optional, for custom URLs)

## Frontend Deployment (GitHub Pages)

### 1. Prepare the Docusaurus Site

First, build the static site:

```bash
cd website
npm run build
```

### 2. Deploy to GitHub Pages

#### Option A: Automated Deployment with GitHub Actions

1. Create a `.github/workflows/deploy.yml` file:

```yaml
name: Deploy to GitHub Pages

on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  deploy:
    name: Deploy to GitHub Pages
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: 18
          cache: npm

      - name: Install dependencies
        run: npm ci
      - name: Build website
        run: npm run build

      - name: Deploy to GitHub Pages
        uses: peaceiris/actions-gh-pages@v3
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./website/build
          publish_branch: gh-pages
```

2. Enable GitHub Pages in your repository settings:
   - Go to Settings > Pages
   - Select "Deploy from a branch"
   - Choose `gh-pages` branch
   - Select `/ (root)` as folder

#### Option B: Manual Deployment

1. Create a `gh-pages` branch:
   ```bash
   git checkout -b gh-pages
   ```

2. Copy the built site to the root of the branch:
   ```bash
   rm -rf *
   cp -r website/build/* .
   git add .
   git commit -m "Deploy website"
   git push origin gh-pages
   ```

## Backend Deployment

### 1. Environment Configuration

Create a `.env.production` file with production values:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_production_openai_key_here

# Qdrant Configuration
QDRANT_URL=https://your-qdrant-cluster-url
QDRANT_API_KEY=your_qdrant_api_key_here

# Database Configuration
NEON_DATABASE_URL=postgresql://username:password@ep-xxx.us-east-1.aws.neon.tech/dbname

# Application Configuration
PORT=8000
LOG_LEVEL=info
MAX_WORKERS=4
```

### 2. Containerized Deployment with Docker

Create a `Dockerfile` in the backend directory:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Create a `docker-compose.yml` for local testing:

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - QDRANT_URL=${QDRANT_URL}
      - QDRANT_API_KEY=${QDRANT_API_KEY}
      - NEON_DATABASE_URL=${NEON_DATABASE_URL}
    restart: unless-stopped
    depends_on:
      - qdrant
      - postgres

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_data:/qdrant/storage
    restart: unless-stopped

  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: rag_db
      POSTGRES_USER: rag_user
      POSTGRES_PASSWORD: secure_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

volumes:
  qdrant_data:
  postgres_data:
```

### 3. Cloud Platform Deployment

#### Option A: Deploy to Render

1. Create a `render.yaml` file:

```yaml
services:
  - type: web
    name: rag-backend
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: OPENAI_API_KEY
        fromSecret: true
      - key: QDRANT_URL
        fromSecret: true
      - key: QDRANT_API_KEY
        fromSecret: true
      - key: NEON_DATABASE_URL
        fromSecret: true
    autoDeploy: false
```

2. Connect your GitHub repository to Render
3. Add your environment variables as secrets in Render dashboard

#### Option B: Deploy to Heroku

1. Create a `Procfile`:

```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

2. Add the following to `requirements.txt`:

```
gunicorn==20.1.0
```

3. Deploy using Heroku CLI:

```bash
heroku create your-app-name
heroku config:set OPENAI_API_KEY=your_key
heroku config:set QDRANT_URL=your_url
heroku config:set QDRANT_API_KEY=your_key
heroku config:set NEON_DATABASE_URL=your_db_url
git push heroku main
```

#### Option C: Deploy to AWS

1. Use AWS Elastic Beanstalk or AWS Fargate with the provided Dockerfile

### 4. Initialize the Database

After deployment, initialize your database:

```bash
# If using the init script
python scripts/init_db.py
```

### 5. Ingest Initial Documents

Run the document ingestion script to populate your vector database:

```bash
python scripts/ingest_documents.py
```

## Configuration for Production

### Frontend Configuration

Update `website/docusaurus.config.ts` for production:

```typescript
export default {
  // ...
  url: 'https://yourdomain.com', // Your website URL
  baseUrl: '/', // Base URL for your project
  trailingSlash: false, // Set to true if you want trailing slashes
  // ...
  themeConfig: {
    // ...
    metadata: [
      {name: 'keywords', content: 'physical ai, robotics, humanoid, book, rag, chatbot'},
    ],
    // ...
  },
};
```

### Backend Configuration

For production, consider these settings:

```typescript
// In your deployment environment
{
  "LOG_LEVEL": "info",
  "MAX_WORKERS": 4,
  "TIMEOUT": 300,
  "KEEP_ALIVE": 120,
  "WORKERS_PER_CORE": 1
}
```

## Security Considerations

1. **API Key Management**: Never commit API keys to version control
2. **CORS Policy**: Configure appropriate CORS settings for production
3. **Rate Limiting**: Implement rate limiting to prevent abuse
4. **SSL/TLS**: Ensure all connections use HTTPS
5. **Environment Variables**: Use platform-specific secret management

## Monitoring and Maintenance

### Health Checks

The backend provides health check endpoints:
- `GET /api/v1/health` - Overall system health
- `GET /api/v1/rag/health` - RAG service health

### Logging

The application logs to stdout in JSON format for easy integration with cloud logging services.

### Backup Strategy

1. Regular database backups (PostgreSQL)
2. Vector database snapshots (Qdrant)
3. Version control for configuration files

## Troubleshooting

### Common Issues

1. **Connection Timeouts**: Check network connectivity to external services
2. **Memory Issues**: Increase instance memory if processing large documents
3. **Rate Limits**: Monitor API usage and adjust accordingly
4. **CORS Errors**: Verify frontend domain is allowed in backend configuration

### Performance Optimization

1. **Caching**: Implement response caching for frequent queries
2. **Indexing**: Ensure proper indexing on database tables
3. **Vector Similarity**: Tune Qdrant search parameters
4. **CDN**: Use CDN for static assets

## Scaling

### Horizontal Scaling

- Use load balancers for multiple backend instances
- Implement database connection pooling
- Use managed database services for automatic scaling

### Vertical Scaling

- Increase instance size for better performance
- Add more memory for larger document processing
- Use faster storage for database and vector store

## Rollback Strategy

1. Maintain previous deployment versions
2. Use blue-green deployment pattern
3. Monitor metrics before and after deployment
4. Have a quick rollback plan ready

## Contact and Support

For deployment issues or questions, please contact your development team or refer to the documentation in the `docs/` directory.