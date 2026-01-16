from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_active_user, get_password_hash
from app.models.user import User
from app.models.apikey import APIKey

router = APIRouter()


class APIKeyCreate(BaseModel):
    name: str = None


class APIKeyResponse(BaseModel):
    id: int
    key: str
    name: str = None
    is_active: bool
    last_used_at: datetime = None
    usage_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/", response_model=APIKeyResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    key_data: APIKeyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Generate a new API key"""
    # Generate key
    key = APIKey.generate_key()
    hashed_key = get_password_hash(key)
    
    # Create database record
    api_key = APIKey(
        key=key[:10] + "..." + key[-4:],  # Store masked version
        hashed_key=hashed_key,
        name=key_data.name,
        user_id=current_user.id
    )
    
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    
    # Return full key only once
    api_key.key = key
    return api_key


@router.get("/", response_model=List[APIKeyResponse])
async def list_api_keys(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all API keys for current user"""
    keys = db.query(APIKey).filter(APIKey.user_id == current_user.id).all()
    return keys


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Revoke an API key"""
    api_key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == current_user.id
    ).first()
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    db.delete(api_key)
    db.commit()
    return None
