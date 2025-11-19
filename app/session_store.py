"""Redis-based session storage for WhatsApp conversations."""

import json
import redis
from typing import Optional, Dict, Any
from app.config import settings


# Redis client configuration
# Add REDIS_URL to your .env file: REDIS_URL=redis://localhost:6379/0
try:
    redis_client = redis.from_url(
        settings.REDIS_URL,
        decode_responses=True
    )
except Exception as e:
    print(f"Warning: Could not connect to Redis: {e}")
    redis_client = None

# Session TTL in seconds (1 hour)
SESSION_TTL = 3600


def get_session(contact_number: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve session data for a contact number.
    
    Args:
        contact_number: WhatsApp contact number
        
    Returns:
        Dictionary with session data or None if not found
    """
    if redis_client is None:
        return None
    
    key = f"session:{contact_number}"
    data = redis_client.get(key)
    
    if data:
        return json.loads(data)
    return None


def set_session(contact_number: str, session_data: Dict[str, Any]) -> None:
    """
    Store session data for a contact number with TTL.
    
    Args:
        contact_number: WhatsApp contact number
        session_data: Dictionary containing session state and data
    """
    if redis_client is None:
        return
    
    key = f"session:{contact_number}"
    redis_client.setex(
        key,
        SESSION_TTL,
        json.dumps(session_data)
    )


def delete_session(contact_number: str) -> None:
    """
    Delete session data for a contact number.
    
    Args:
        contact_number: WhatsApp contact number
    """
    if redis_client is None:
        return
    
    key = f"session:{contact_number}"
    redis_client.delete(key)


def update_session(contact_number: str, **kwargs) -> None:
    """
    Update specific fields in an existing session.
    
    Args:
        contact_number: WhatsApp contact number
        **kwargs: Fields to update in the session
    """
    session = get_session(contact_number)
    
    if session is None:
        session = {"state": "ASK_PRODUCT"}
    
    session.update(kwargs)
    set_session(contact_number, session)
