"""Handler for incoming WhatsApp messages via Twilio (Redis version)."""

from sqlalchemy.orm import Session
from twilio.twiml.messaging_response import MessagingResponse
from app import crud, schemas
from app import session_store


def handle_incoming_message(from_number: str, body: str, db: Session) -> str:
    """
    Process incoming WhatsApp messages and manage conversation flow using Redis.
    
    Args:
        from_number: WhatsApp contact number
        body: Message text from user
        db: Database session
        
    Returns:
        TwiML response string
    """
    # Get session from Redis
    session = session_store.get_session(from_number)
    
    # Create TwiML response object
    resp = MessagingResponse()
    
    # No existing session - start new conversation
    if not session:
        session_store.set_session(from_number, {"state": "ASK_PRODUCT"})
        resp.message("Which product is this review for?")
        return str(resp)
    
    state = session.get("state")
    
    # State: Asking for product name
    if state == "ASK_PRODUCT":
        session_store.update_session(
            from_number,
            state="ASK_NAME",
            temp_product=body.strip()
        )
        resp.message("What's your name?")
        return str(resp)
    
    # State: Asking for user name
    elif state == "ASK_NAME":
        session_store.update_session(
            from_number,
            state="ASK_REVIEW",
            temp_name=body.strip()
        )
        product = session.get("temp_product", "the product")
        resp.message(f"Please send your review for {product}.")
        return str(resp)
    
    # State: Asking for review text
    elif state == "ASK_REVIEW":
        # Create review in database
        review = schemas.ReviewCreate(
            contact_number=from_number,
            user_name=session.get("temp_name"),
            product_name=session.get("temp_product"),
            product_review=body.strip()
        )
        crud.create_review(db, review)
        
        # Delete session to complete conversation
        session_store.delete_session(from_number)
        
        resp.message(
            f"Thanks {session.get('temp_name')} — your review for {session.get('temp_product')} has been recorded."
        )
        return str(resp)
    
    # Fallback: Invalid state, reset conversation
    else:
        session_store.set_session(from_number, {"state": "ASK_PRODUCT"})
        resp.message("Which product is this review for?")
        return str(resp)
