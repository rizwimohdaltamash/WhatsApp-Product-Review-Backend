# Running the Backend

## 1. Create PostgreSQL Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE whatsapp_reviews;

# Exit psql
\q
```

## 2. Configure Environment Variables

```bash
# Copy example env file
cp .env.example .env

# Edit .env and fill in your values:
# DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/whatsapp_reviews
# TWILIO_ACCOUNT_SID=your_account_sid
# TWILIO_AUTH_TOKEN=your_auth_token
# HOST_URL=http://localhost:8000
```

## 3. Activate Virtual Environment

**Windows:**
```powershell
.\venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

## 4. Run the Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## 5. Test the Webhook (Simulate Twilio)

```bash
# Test incoming WhatsApp message
curl -X POST http://localhost:8000/webhook/whatsapp -d "From=whatsapp:+1234567890" -d "Body=Hi"

# Check reviews API
curl http://localhost:8000/api/reviews
```
