# RAG-as-a-Service - Complete Setup Guide

## 🚀 Quick Start (5 minutes)

### Prerequisites
- Docker & Docker Compose installed
- OpenAI API Key
- Terminal/Command Line

### Step 1: Clone or Extract Project
```bash
# If you have the archive
tar -xzf rag-saas-complete.tar.gz
cd rag-saas-complete
```

### Step 2: Configure Backend
```bash
cd backend
cp .env.example .env
# Edit .env and add your OpenAI API key
nano .env  # or use any text editor
```

Required .env variables:
```
OPENAI_API_KEY=sk-your-actual-key-here
JWT_SECRET=any-random-string-at-least-32-characters-long
```

### Step 3: Configure Frontend
```bash
cd ../frontend
cp .env.example .env.local
# Default settings work for local development
```

### Step 4: Start Services
```bash
cd ..
docker-compose up -d
```

This will start:
- PostgreSQL (database)
- Redis (cache/queue)
- Qdrant (vector database)
- Backend API (port 8000)
- Frontend (port 3000)
- Celery worker (background tasks)

### Step 5: Access Application
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health

## 📱 Using the Application

### 1. Register an Account
Visit http://localhost:3000 and click "Get Started"

### 2. Upload Documents
- Go to Dashboard → Documents
- Click "Upload Document"
- Supported: PDF, DOCX, TXT, MD
- Max size: 10MB (configurable)

### 3. Query Your Documents
Use the Dashboard or API directly:

```bash
# Get access token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "your@email.com", "password": "yourpassword"}'

# Query documents
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"query": "What are the key points?", "top_k": 5}'
```

## 🛠 Development Setup

### Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development
```bash
cd frontend
npm install
npm run dev
```

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get tokens
- `POST /api/v1/auth/refresh` - Refresh access token

### Document Endpoints
- `POST /api/v1/documents` - Upload document
- `GET /api/v1/documents` - List documents
- `GET /api/v1/documents/{id}` - Get document details
- `DELETE /api/v1/documents/{id}` - Delete document

### Query Endpoint (Core Product)
- `POST /api/v1/query` - Query documents with RAG

### Usage & Billing
- `GET /api/v1/usage` - Get usage statistics
- `GET /api/v1/usage/timeline` - Get usage timeline
- `GET /api/v1/billing/current` - Get current plan

### API Keys
- `POST /api/v1/apikeys` - Generate API key
- `GET /api/v1/apikeys` - List API keys
- `DELETE /api/v1/apikeys/{id}` - Revoke API key

## 🏗 Architecture Overview

```
Frontend (Next.js)
    ↓
API Gateway (FastAPI)
    ↓
┌───────────┬───────────┬──────────┐
│   Auth    │    RAG    │  Billing │
└───────────┴───────────┴──────────┘
    ↓           ↓            ↓
PostgreSQL   Qdrant      Stripe
            OpenAI
```

## 🔧 Configuration

### Backend Environment Variables
```env
# Database
DATABASE_URL=postgresql://user:pass@host:5432/db

# Vector Database
QDRANT_URL=http://localhost:6333

# AI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

# Security
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256

# Limits
FREE_QUERIES_PER_MONTH=1000
FREE_STORAGE_MB=10
MAX_FILE_SIZE=10485760  # 10MB in bytes

# Chunking
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

### Frontend Environment Variables
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📊 Monitoring

### Check Service Status
```bash
docker-compose ps
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f worker
```

### Access Databases
```bash
# PostgreSQL
docker-compose exec db psql -U postgres -d ragdb

# Redis
docker-compose exec redis redis-cli

# Qdrant UI
Open http://localhost:6333/dashboard
```

## 🚢 Production Deployment

### Backend (Railway/Render)
1. Push code to GitHub
2. Connect repository to Railway/Render
3. Set environment variables
4. Deploy

### Frontend (Vercel)
1. Push code to GitHub
2. Import repository in Vercel
3. Set `NEXT_PUBLIC_API_URL` to your backend URL
4. Deploy

### Database Services
- PostgreSQL: Use managed service (Railway, Supabase, etc.)
- Redis: Use managed service (Railway, Upstash, etc.)
- Qdrant: Use Qdrant Cloud or self-host

## 🐛 Troubleshooting

### Backend won't start
- Check if OpenAI API key is set correctly
- Verify PostgreSQL is running: `docker-compose ps db`
- Check logs: `docker-compose logs backend`

### Document processing fails
- Check worker logs: `docker-compose logs worker`
- Verify Qdrant is running: `curl http://localhost:6333/health`
- Check file format is supported

### Frontend can't connect to backend
- Verify backend is running: `curl http://localhost:8000/health`
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Check CORS settings in backend `config.py`

### Out of queries/storage
- Check usage in Dashboard → Billing
- Limits are per month and reset automatically
- Upgrade plan or adjust limits in `config.py`

## 📖 Additional Resources

- API Documentation: http://localhost:8000/docs
- OpenAPI Spec: http://localhost:8000/openapi.json
- Qdrant Docs: https://qdrant.tech/documentation/
- FastAPI Docs: https://fastapi.tiangolo.com/
- Next.js Docs: https://nextjs.org/docs

## 💡 Tips

1. **Development**: Use `docker-compose up` (without -d) to see real-time logs
2. **Testing**: Use the Swagger UI at `/docs` to test API endpoints
3. **Performance**: Adjust `CHUNK_SIZE` and `CHUNK_OVERLAP` for your use case
4. **Scaling**: Use `docker-compose up --scale worker=3` to add more workers
5. **Security**: Always use HTTPS in production and rotate JWT secrets

## 🤝 Support

For issues, questions, or contributions:
- Check logs first: `docker-compose logs`
- Review API docs: `/docs` endpoint
- Check configuration files

