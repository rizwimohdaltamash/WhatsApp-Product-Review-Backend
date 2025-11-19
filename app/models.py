"""SQLAlchemy ORM models for database tables."""

from sqlalchemy import Column, Integer, String, Text, DateTime, func
from app.database import Base


class Review(Base):
    """Stores product reviews submitted by users via WhatsApp."""
    
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    contact_number = Column(String(50), nullable=False, index=True)  # WhatsApp number
    user_name = Column(String(200))
    product_name = Column(String(200))
    product_review = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Session(Base):
    """Tracks conversation state for each WhatsApp user."""
    
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    contact_number = Column(String(50), unique=True, nullable=False)  # WhatsApp number
    state = Column(String(50), default="ASK_PRODUCT")  # Current conversation state
    temp_product = Column(String(200))  # Temporarily stores product name
    temp_name = Column(String(200))  # Temporarily stores user name
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
