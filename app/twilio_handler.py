"""Handler for incoming WhatsApp messages via Twilio."""

from sqlalchemy.orm import Session
from twilio.twiml.messaging_response import MessagingResponse
from app import crud, schemas


def handle_incoming_message(from_number: str, body: str, db: Session) -> str:
    """
    Process incoming WhatsApp messages and manage conversation flow.
    
    Args:
        from_number: WhatsApp contact number
        body: Message text from user
        db: Database session
        
    Returns:
        TwiML response string
    """
    # Get or create user session
    session = crud.get_session_by_contact(db, from_number)
    
    # Create TwiML response object
    resp = MessagingResponse()
    
    # No existing session - start new conversation
    if not session:
        crud.create_or_update_session(db, from_number, state="ASK_PRODUCT")
        resp.message("Which product is this review for?")
        return str(resp)
    
    # State: Asking for product name
    if session.state == "ASK_PRODUCT":
        crud.create_or_update_session(
            db, 
            from_number, 
            state="ASK_NAME",
            temp_product=body.strip()
        )
        resp.message("What's your name?")
        return str(resp)
    
    # State: Asking for user name
    elif session.state == "ASK_NAME":
        crud.create_or_update_session(
            db,
            from_number,
            state="ASK_REVIEW",
            temp_name=body.strip()
        )
        resp.message(f"Please send your review for {session.temp_product}.")
        return str(resp)
    
    # State: Asking for review text
    elif session.state == "ASK_REVIEW":
        # Create review in database
        review = schemas.ReviewCreate(
            contact_number=from_number,
            user_name=session.temp_name,
            product_name=session.temp_product,
            product_review=body.strip()
        )
        crud.create_review(db, review)
        
        # Delete session to complete conversation
        crud.delete_session(db, from_number)
        
        resp.message(
            f"Thanks {session.temp_name} — your review for {session.temp_product} has been recorded."
        )
        return str(resp)
    
    # Fallback: Invalid state, reset conversation
    else:
        crud.create_or_update_session(db, from_number, state="ASK_PRODUCT")
        resp.message("Which product is this review for?")
        return str(resp)
