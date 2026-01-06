# Deployment Guide for Physical AI & Humanoid Robotics RAG System

This guide provides instructions for deploying the complete system to production.

## Architecture Overview

The system consists of three main components:

1. **Frontend**: Docusaurus-based static site (GitHub Pages)
2. **Backend**: FastAPI application (Cloud provider of choice)
3. **Databases**: Qdrant Cloud and Neon Postgres

## Prerequisites

### External Services
- GitHub account for GitHub Pages
- Cloud provider account (AWS, GCP, Azure, etc.)
- Qdrant Cloud account
- Neon Postgres account
- OpenAI API key

### Domain Configuration
- Domain name for the backend API
- SSL certificate for HTTPS

## Backend Deployment

### Option 1: Docker Deployment

1. **Create Dockerfile:**

```Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

2. **Build and deploy:**
```bash
docker build -t rag-api .
docker run -p 8000:8000 rag-api
```

### Option 2: Cloud Provider Deployment

#### AWS (ECS/Fargate)
1. Push Docker image to ECR
2. Create ECS task definition
3. Deploy to Fargate cluster
4. Set up Application Load Balancer

#### Google Cloud Run
```bash
gcloud run deploy rag-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY=your_key,QDRANT_URL=your_url,...
```

#### Azure Container Instances
```bash
az container create \
  --resource-group myResourceGroup \
  --name rag-api \
  --image your-registry/rag-api \
  --environment-variables OPENAI_API_KEY=your_key...
```

### Environment Variables for Production

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_production_openai_key
OPENAI_MODEL=gpt-4  # Consider using GPT-4 for production
EMBEDDING_MODEL=text-embedding-3-small  # More efficient than ada-002

# Qdrant Configuration
QDRANT_URL=your_production_cluster_url
QDRANT_API_KEY=your_production_api_key
VECTOR_SIZE=1536  # Adjust if using different embedding model

# Neon Postgres Configuration
NEON_DATABASE_URL=your_production_neon_url

# Application Configuration
PORT=8000
DEBUG=false  # Disable debugging in production
LOG_LEVEL=INFO

# Security
ALLOWED_ORIGINS=https://your-frontend-domain.com  # Replace with your domain
```

## Frontend Deployment (GitHub Pages)

### 1. Update Configuration

Update `docusaurus.config.js` with your production URLs:

```javascript
// website/docusaurus.config.js
baseUrl: '/your-repo-name/', // If deploying to a subdirectory
url: 'https://your-username.github.io',
organizationName: 'your-username',
projectName: 'your-repo-name',
```

### 2. Build the Site

```bash
cd website
npm run build
```

### 3. Deploy to GitHub Pages

Option 1: Using GitHub Actions (recommended)

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to GitHub Pages

on:
  push:
    branches: [main]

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
          cache-dependency-path: website/package-lock.json

      - name: Install dependencies
        run: npm ci
        working-directory: website

      - name: Build website
        run: npm run build
        working-directory: website

      - name: Deploy to GitHub Pages
        uses: peaceiris/actions-gh-pages@v3
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./website/build
          # The following lines assign commit authorship to the official
          # GH-Actions bot for deploys to `gh-pages` branch:
          # https://github.com/actions/checkout/issues/13#issuecomment-724415212
          user_name: github-actions[bot]
          user_email: 41898282+github-actions[bot]@users.noreply.github.com
```

Option 2: Manual deployment

```bash
cd website
npm run deploy
```

### 3. Configure GitHub Pages

1. Go to your repository settings
2. Navigate to "Pages" section
3. Select source as "GitHub Actions" or "Deploy from a branch"
4. If using branch, select `gh-pages` branch

## Database Setup

### Qdrant Cloud

1. Log in to Qdrant Cloud Dashboard
2. Create a new cluster in your preferred region
3. Note down the cluster URL and API key
4. Create the collection:
   - Name: `physical_ai_book`
   - Vector size: 1536 (or 512 if using text-embedding-3-small)
   - Distance: Cosine

### Neon Postgres

1. Log in to Neon Console
2. Create a new project
3. Note down the connection string
4. The application will create required tables automatically

## Document Ingestion for Production

After deploying and setting up databases, ingest your documents:

```bash
# SSH into your deployed backend or run locally with production config
cd backend
python scripts/ingest_documents.py
```

## Security Considerations

### API Security
- Use HTTPS for all API calls
- Implement rate limiting
- Validate and sanitize all inputs
- Use environment variables for secrets

### CORS Configuration
Update allowed origins in production:

```python
# In main.py, update CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],  # Replace with your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Authentication (Optional)
Consider adding authentication for sensitive operations:

```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    if credentials.credentials != os.getenv("API_TOKEN"):
        raise HTTPException(status_code=401, detail="Invalid token")
```

## Monitoring and Maintenance

### Logging
- Set up centralized logging (CloudWatch, Google Cloud Logging, etc.)
- Monitor API response times
- Track error rates and patterns

### Backup Strategy
- Regular backups of Neon Postgres
- Consider backing up Qdrant collections
- Document the recovery process

### Performance Monitoring
- Monitor API response times
- Track database performance
- Watch for memory and CPU usage

## Scaling Considerations

### Backend Scaling
- Use load balancer for multiple instances
- Implement connection pooling
- Consider caching for frequently accessed data

### Database Scaling
- Monitor Neon Postgres performance
- Consider read replicas for high-traffic scenarios
- Optimize Qdrant collection settings

## Troubleshooting

### Common Issues
1. **API Connection Errors**: Verify CORS settings and API URL
2. **Slow Responses**: Check OpenAI and Qdrant connection speeds
3. **Database Connection**: Verify connection strings and credentials
4. **SSL Issues**: Ensure HTTPS is properly configured

### Health Checks
Implement comprehensive health checks:

```bash
# Backend health check
curl -X GET https://your-backend-domain.com/api/v1/health

# Frontend check
curl -X GET https://your-frontend-domain.com
```

## Rollback Plan

1. Maintain previous versions of your deployments
2. Document the rollback process
3. Test the rollback procedure in staging
4. Have database migration rollback scripts ready

## Post-Deployment Verification

1. Verify all API endpoints are working
2. Test the chatbot functionality end-to-end
3. Confirm document ingestion works
4. Verify error handling and logging
5. Test with various user inputs
6. Validate security configurations