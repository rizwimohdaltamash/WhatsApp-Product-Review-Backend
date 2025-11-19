"""FastAPI main application."""

import logging
from fastapi import FastAPI, Request, Response, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from twilio.request_validator import RequestValidator

from app.database import Base, engine, get_db
from app import crud, schemas
from app.twilio_handler import handle_incoming_message
from app.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(title="WhatsApp Product Review Collector")

# Configure CORS for frontend access (allow all origins for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def validate_twilio_signature(request: Request) -> bool:
    """
    Validate Twilio request signature for webhook security.
    
    Args:
        request: FastAPI Request object
        
    Returns:
        True if signature is valid, False otherwise
    """
    # Get Twilio signature from header
    signature = request.headers.get("X-Twilio-Signature", "")
    
    # Get the full URL
    url = str(request.url)
    
    # Parse form data into dict
    form_data = await request.form()
    params = {key: value for key, value in form_data.items()}
    
    # Validate signature
    validator = RequestValidator(settings.TWILIO_AUTH_TOKEN)
    return validator.validate(url, params, signature)


@app.post("/webhook/whatsapp")
async def whatsapp_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Webhook endpoint for incoming WhatsApp messages from Twilio.
    
    Receives form data with 'From' and 'Body' fields and returns TwiML response.
    """
    # Validate Twilio signature (uncomment for production)
    # if not await validate_twilio_signature(request):
    #     logger.warning("Invalid Twilio signature")
    #     return Response(
    #         content="Forbidden",
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         media_type="text/plain"
    #     )
    
    # Parse form data
    form_data = await request.form()
    from_number = form_data.get("From")
    body = form_data.get("Body")
    
    # Log incoming message
    logger.info(f"Received message from {from_number}: {body}")
    
    # Validate required fields
    if not from_number or not body:
        logger.warning("Missing From or Body in request")
        return Response(
            content="Missing required fields: From and Body",
            status_code=status.HTTP_400_BAD_REQUEST,
            media_type="text/plain"
        )
    
    # Process message and get TwiML response
    twiml_response = handle_incoming_message(from_number, body, db)
    
    # Return TwiML XML response
    return Response(
        content=twiml_response,
        media_type="application/xml"
    )


@app.get("/api/reviews", response_model=list[schemas.ReviewOut])
def get_all_reviews(db: Session = Depends(get_db)):
    """
    Retrieve all product reviews.
    
    Returns a list of all reviews ordered by creation date (newest first).
    """
    reviews = crud.get_reviews(db)
    return reviews


@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "ok", "message": "WhatsApp Product Review Collector API"}
