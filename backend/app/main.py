from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import engine, Base
from app.api.v1 import auth, documents, query, apikeys, usage, billing
from app.core.qdrant import init_qdrant


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Create database tables
    Base.metadata.create_all(bind=engine)
    
    # Initialize Qdrant collections
    await init_qdrant()
    
    yield
    
    # Cleanup on shutdown
    pass


app = FastAPI(
    title="RAG-as-a-Service API",
    description="Production-ready RAG API with document processing and querying",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["Documents"])
app.include_router(query.router, prefix="/api/v1", tags=["Query"])
app.include_router(apikeys.router, prefix="/api/v1/apikeys", tags=["API Keys"])
app.include_router(usage.router, prefix="/api/v1/usage", tags=["Usage"])
app.include_router(billing.router, prefix="/api/v1/billing", tags=["Billing"])


@app.get("/")
async def root():
    return {
        "message": "RAG-as-a-Service API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
