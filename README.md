# RAG-as-a-Service Platform

A production-ready RAG (Retrieval-Augmented Generation) platform with a modern frontend and robust API.

## Project Structure

```
rag-saas-complete/
├── backend/          # FastAPI backend
├── frontend/         # Next.js frontend
├── docker-compose.yml
└── README.md
```

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+ (for local frontend dev)
- Python 3.11+ (for local backend dev)

### 1. Setup Environment Variables

**Backend** (`backend/.env`):
```env
DATABASE_URL=postgresql://postgres:postgres@db:5432/ragdb
REDIS_URL=redis://redis:6379
QDRANT_URL=http://qdrant:6333
OPENAI_API_KEY=your_openai_key
JWT_SECRET=your_secret_key_min_32_chars
STRIPE_SECRET_KEY=your_stripe_key
STRIPE_WEBHOOK_SECRET=your_webhook_secret
```

**Frontend** (`frontend/.env.local`):
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXTAUTH_SECRET=your_nextauth_secret
NEXTAUTH_URL=http://localhost:3000
```

### 2. Run with Docker

```bash
docker-compose up -d
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 3. Local Development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Features

### Backend API
- ✅ Document upload & processing
- ✅ RAG query endpoint
- ✅ User authentication (JWT)
- ✅ API key management
- ✅ Usage tracking & rate limiting
- ✅ Stripe billing integration
- ✅ Multi-tenant isolation

### Frontend
- ✅ Modern landing page
- ✅ User authentication
- ✅ Document management dashboard
- ✅ API key generation
- ✅ Usage metrics & charts
- ✅ Billing management
- ✅ Responsive design

## API Endpoints

### Public API
- `POST /api/v1/query` - RAG query
- `POST /api/v1/documents` - Upload document
- `GET /api/v1/documents` - List documents
- `DELETE /api/v1/documents/{id}` - Delete document

### Auth
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`

### Dashboard
- `GET /api/v1/usage` - Usage statistics
- `POST /api/v1/apikeys` - Generate API key
- `GET /api/v1/billing/current` - Current plan

## Tech Stack

**Backend:**
- FastAPI
- PostgreSQL
- Redis
- Qdrant (Vector DB)
- OpenAI API
- Stripe

**Frontend:**
- Next.js 14
- TypeScript
- Tailwind CSS
- shadcn/ui
- React Query
- Recharts

## Deployment

### Backend (Railway/Render)
1. Connect GitHub repo
2. Set environment variables
3. Deploy from main branch

### Frontend (Vercel)
1. Import GitHub repo
2. Set environment variables
3. Deploy

## License

MIT
