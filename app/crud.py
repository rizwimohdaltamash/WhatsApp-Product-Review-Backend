"""CRUD operations for database models."""

from sqlalchemy.orm import Session
from app import models, schemas


def create_review(db: Session, review: schemas.ReviewCreate) -> models.Review:
    """
    Create a new product review in the database.
    
    Args:
        db: Database session
        review: Review data from request
        
    Returns:
        Created Review object
    """
    db_review = models.Review(
        contact_number=review.contact_number,
        user_name=review.user_name,
        product_name=review.product_name,
        product_review=review.product_review
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review


def get_reviews(db: Session, skip: int = 0, limit: int = 100) -> list[models.Review]:
    """
    Retrieve reviews from the database.
    
    Args:
        db: Database session
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        
    Returns:
        List of Review objects ordered by creation date (newest first)
    """
    return db.query(models.Review).order_by(
        models.Review.created_at.desc()
    ).offset(skip).limit(limit).all()


def get_session_by_contact(db: Session, contact_number: str) -> models.Session:
    """
    Retrieve a conversation session by contact number.
    
    Args:
        db: Database session
        contact_number: WhatsApp contact number
        
    Returns:
        Session object or None if not found
    """
    return db.query(models.Session).filter(
        models.Session.contact_number == contact_number
    ).first()


def create_or_update_session(db: Session, contact_number: str, **kwargs) -> models.Session:
    """
    Create a new session or update an existing one.
    
    Args:
        db: Database session
        contact_number: WhatsApp contact number
        **kwargs: Fields to update (state, temp_product, temp_name)
        
    Returns:
        Updated or created Session object
    """
    session = get_session_by_contact(db, contact_number)
    
    if session:
        # Update existing session
        for key, value in kwargs.items():
            setattr(session, key, value)
    else:
        # Create new session
        session = models.Session(contact_number=contact_number, **kwargs)
        db.add(session)
    
    db.commit()
    db.refresh(session)
    return session


def delete_session(db: Session, contact_number: str) -> None:
    """
    Delete a conversation session.
    
    Args:
        db: Database session
        contact_number: WhatsApp contact number
    """
    session = get_session_by_contact(db, contact_number)
    if session:
        db.delete(session)
        db.commit()
