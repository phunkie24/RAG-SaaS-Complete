from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import time

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.core.config import settings
from app.models.user import User
from app.models.usage_log import UsageLog
from app.services.rag_service import RAGService

router = APIRouter()


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    include_sources: bool = True


class SourceDocument(BaseModel):
    document_id: int
    filename: str
    chunk_text: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    sources: Optional[List[SourceDocument]] = None
    tokens_used: int
    response_time_ms: float


@router.post("/query", response_model=QueryResponse)
async def query_documents(
    request: QueryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Query documents using RAG
    
    This is the core product endpoint - users query their documents
    and get AI-powered answers with sources.
    """
    start_time = time.time()
    
    # Check usage limits
    if current_user.queries_this_month >= settings.FREE_QUERIES_PER_MONTH:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Query limit exceeded. Please upgrade your plan."
        )
    
    try:
        # Initialize RAG service
        rag_service = RAGService(db)
        
        # Perform RAG query
        result = await rag_service.query(
            user_id=current_user.id,
            query=request.query,
            top_k=request.top_k
        )
        
        # Calculate metrics
        response_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Update user usage
        current_user.queries_this_month += 1
        db.commit()
        
        # Log usage
        usage_log = UsageLog(
            user_id=current_user.id,
            action="query",
            tokens_used=result["tokens_used"],
            response_time_ms=response_time,
            success=True
        )
        db.add(usage_log)
        db.commit()
        
        # Format response
        response = {
            "answer": result["answer"],
            "tokens_used": result["tokens_used"],
            "response_time_ms": response_time
        }
        
        if request.include_sources:
            response["sources"] = [
                SourceDocument(
                    document_id=src["document_id"],
                    filename=src["filename"],
                    chunk_text=src["text"],
                    score=src["score"]
                )
                for src in result["sources"]
            ]
        
        return response
        
    except Exception as e:
        # Log failed query
        usage_log = UsageLog(
            user_id=current_user.id,
            action="query",
            success=False,
            error_message=str(e),
            response_time_ms=(time.time() - start_time) * 1000
        )
        db.add(usage_log)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query failed: {str(e)}"
        )
