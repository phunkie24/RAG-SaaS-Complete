from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User

router = APIRouter()


class CurrentPlan(BaseModel):
    plan: str
    queries_used: int
    queries_limit: int
    storage_used_mb: float
    storage_limit_mb: int


@router.get("/current", response_model=CurrentPlan)
async def get_current_plan(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get current billing plan and usage"""
    from app.core.config import settings
    
    return {
        "plan": current_user.plan.value,
        "queries_used": current_user.queries_this_month,
        "queries_limit": settings.FREE_QUERIES_PER_MONTH,
        "storage_used_mb": round(current_user.storage_used_mb, 2),
        "storage_limit_mb": settings.FREE_STORAGE_MB
    }
