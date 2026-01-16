from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class UsageLog(Base):
    __tablename__ = "usage_logs"

    id = Column(Integer, primary_key=True, index=True)
    
    # User
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Usage type
    action = Column(String, nullable=False)  # "query", "document_upload", etc.
    
    # Details
    tokens_used = Column(Integer, default=0)
    response_time_ms = Column(Float, nullable=True)
    success = Column(Boolean, default=True)
    error_message = Column(String, nullable=True)
    
    # Metadata
    metadata = Column(String, nullable=True)  # JSON string
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="usage_logs")
