"""
Pytest tests for WhatsApp Product Review Collector backend.

Run tests with:
    pytest tests/
    pytest tests/ -v
    pytest tests/test_api.py::test_full_conversation_flow -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app import models


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def test_db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(test_db):
    """Create a test client with database dependency override."""
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health_check(client):
    """Test the root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_get_reviews_empty(client):
    """Test getting reviews when database is empty."""
    response = client.get("/api/reviews")
    assert response.status_code == 200
    assert response.json() == []


def test_full_conversation_flow(client):
    """
    Test complete WhatsApp conversation flow:
    1. Initial message - ask for product
    2. Product name - ask for user name
    3. User name - ask for review
    4. Review text - confirm and save
    5. Verify review was saved in database
    """
    contact = "whatsapp:+15005550006"
    
    # Step 1: Initial message
    response = client.post(
        "/webhook/whatsapp",
        data={"From": contact, "Body": "Hi"}
    )
    assert response.status_code == 200
    assert "Which product is this review for?" in response.text
    
    # Step 2: Send product name
    response = client.post(
        "/webhook/whatsapp",
        data={"From": contact, "Body": "iPhone 15"}
    )
    assert response.status_code == 200
    assert "What's your name?" in response.text
    
    # Step 3: Send user name
    response = client.post(
        "/webhook/whatsapp",
        data={"From": contact, "Body": "Aditi"}
    )
    assert response.status_code == 200
    assert "Please send your review for iPhone 15" in response.text
    
    # Step 4: Send review
    response = client.post(
        "/webhook/whatsapp",
        data={"From": contact, "Body": "Amazing battery life."}
    )
    assert response.status_code == 200
    assert "Thanks Aditi" in response.text
    assert "your review for iPhone 15 has been recorded" in response.text
    
    # Step 5: Verify review was saved
    response = client.get("/api/reviews")
    assert response.status_code == 200
    
    reviews = response.json()
    assert len(reviews) == 1
    
    review = reviews[0]
    assert review["contact_number"] == contact
    assert review["user_name"] == "Aditi"
    assert review["product_name"] == "iPhone 15"
    assert review["product_review"] == "Amazing battery life."
    assert "created_at" in review
    assert "id" in review


def test_multiple_reviews(client):
    """Test submitting multiple reviews from different users."""
    # First review
    contact1 = "whatsapp:+15005550001"
    client.post("/webhook/whatsapp", data={"From": contact1, "Body": "Hi"})
    client.post("/webhook/whatsapp", data={"From": contact1, "Body": "MacBook Pro"})
    client.post("/webhook/whatsapp", data={"From": contact1, "Body": "John"})
    client.post("/webhook/whatsapp", data={"From": contact1, "Body": "Great performance!"})
    
    # Second review
    contact2 = "whatsapp:+15005550002"
    client.post("/webhook/whatsapp", data={"From": contact2, "Body": "Hello"})
    client.post("/webhook/whatsapp", data={"From": contact2, "Body": "AirPods Pro"})
    client.post("/webhook/whatsapp", data={"From": contact2, "Body": "Sarah"})
    client.post("/webhook/whatsapp", data={"From": contact2, "Body": "Excellent sound quality!"})
    
    # Verify both reviews
    response = client.get("/api/reviews")
    assert response.status_code == 200
    
    reviews = response.json()
    assert len(reviews) == 2
    
    # Reviews should be ordered by created_at desc (newest first)
    assert reviews[0]["user_name"] == "Sarah"
    assert reviews[1]["user_name"] == "John"


def test_webhook_missing_fields(client):
    """Test webhook with missing required fields."""
    # Missing Body
    response = client.post(
        "/webhook/whatsapp",
        data={"From": "whatsapp:+15005550006"}
    )
    assert response.status_code == 400
    
    # Missing From
    response = client.post(
        "/webhook/whatsapp",
        data={"Body": "Hello"}
    )
    assert response.status_code == 400


def test_conversation_restart(client):
    """Test restarting conversation after completion."""
    contact = "whatsapp:+15005550006"
    
    # Complete first conversation
    client.post("/webhook/whatsapp", data={"From": contact, "Body": "Hi"})
    client.post("/webhook/whatsapp", data={"From": contact, "Body": "Product A"})
    client.post("/webhook/whatsapp", data={"From": contact, "Body": "User A"})
    client.post("/webhook/whatsapp", data={"From": contact, "Body": "Review A"})
    
    # Start new conversation
    response = client.post(
        "/webhook/whatsapp",
        data={"From": contact, "Body": "Hi again"}
    )
    assert response.status_code == 200
    assert "Which product is this review for?" in response.text
    
    # Complete second conversation
    client.post("/webhook/whatsapp", data={"From": contact, "Body": "Product B"})
    client.post("/webhook/whatsapp", data={"From": contact, "Body": "User B"})
    client.post("/webhook/whatsapp", data={"From": contact, "Body": "Review B"})
    
    # Verify both reviews
    response = client.get("/api/reviews")
    reviews = response.json()
    assert len(reviews) == 2


def test_reviews_ordering(client):
    """Test that reviews are returned in descending order by created_at."""
    # Create multiple reviews with slight delays
    contacts = [f"whatsapp:+1500555000{i}" for i in range(3)]
    
    for i, contact in enumerate(contacts):
        client.post("/webhook/whatsapp", data={"From": contact, "Body": "Hi"})
        client.post("/webhook/whatsapp", data={"From": contact, "Body": f"Product{i}"})
        client.post("/webhook/whatsapp", data={"From": contact, "Body": f"User{i}"})
        client.post("/webhook/whatsapp", data={"From": contact, "Body": f"Review{i}"})
    
    response = client.get("/api/reviews")
    reviews = response.json()
    
    assert len(reviews) == 3
    # Newest should be first
    assert reviews[0]["product_name"] == "Product2"
    assert reviews[1]["product_name"] == "Product1"
    assert reviews[2]["product_name"] == "Product0"
