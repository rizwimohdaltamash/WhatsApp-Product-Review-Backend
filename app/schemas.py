"""Pydantic schemas for request/response validation."""

from datetime import datetime
from pydantic import BaseModel


class ReviewCreate(BaseModel):
    """Schema for creating a new review."""
    
    contact_number: str
    user_name: str
    product_name: str
    product_review: str


class ReviewOut(BaseModel):
    """Schema for review response."""
    
    id: int
    contact_number: str
    user_name: str
    product_name: str
    product_review: str
    created_at: datetime
    
    class Config:
        from_attributes = True  # Enables ORM mode for SQLAlchemy models
