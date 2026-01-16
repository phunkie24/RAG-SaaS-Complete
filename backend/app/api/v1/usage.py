from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import List
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User
from app.models.usage_log import UsageLog

router = APIRouter()


class UsageStats(BaseModel):
    queries_today: int
    queries_this_month: int
    queries_limit: int
    storage_used_mb: float
    storage_limit_mb: int
    documents_count: int


class DailyUsage(BaseModel):
    date: str
    queries: int


@router.get("/", response_model=UsageStats)
async def get_usage_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get usage statistics for current user"""
    today = datetime.utcnow().date()
    month_start = datetime.utcnow().replace(day=1).date()
    
    # Queries today
    queries_today = db.query(func.count(UsageLog.id)).filter(
        UsageLog.user_id == current_user.id,
        UsageLog.action == "query",
        func.date(UsageLog.created_at) == today
    ).scalar()
    
    # Document count
    from app.models.document import Document
    docs_count = db.query(func.count(Document.id)).filter(
        Document.user_id == current_user.id
    ).scalar()
    
    from app.core.config import settings
    
    return {
        "queries_today": queries_today or 0,
        "queries_this_month": current_user.queries_this_month,
        "queries_limit": settings.FREE_QUERIES_PER_MONTH,
        "storage_used_mb": round(current_user.storage_used_mb, 2),
        "storage_limit_mb": settings.FREE_STORAGE_MB,
        "documents_count": docs_count or 0
    }


@router.get("/timeline", response_model=List[DailyUsage])
async def get_usage_timeline(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get daily usage for the past N days"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Query daily usage
    results = db.query(
        func.date(UsageLog.created_at).label('date'),
        func.count(UsageLog.id).label('queries')
    ).filter(
        UsageLog.user_id == current_user.id,
        UsageLog.action == "query",
        UsageLog.created_at >= start_date
    ).group_by(
        func.date(UsageLog.created_at)
    ).all()
    
    return [
        {"date": str(row.date), "queries": row.queries}
        for row in results
    ]
