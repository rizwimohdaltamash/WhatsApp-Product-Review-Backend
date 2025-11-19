# Screencast Recording Guide

## 📹 Recording Checklist

### Preparation

**Recommended Tools:**
- OBS Studio (https://obsproject.com/)
- Windows Game Bar (Win + G)
- macOS QuickTime Screen Recording
- Simple Screen Recorder (Linux)

### 1. Start All Services

#### PostgreSQL (if using local database)
```bash
# Windows (if installed as service)
net start postgresql

# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql

# Or use SQLite (no setup needed)
```

#### Backend Server
```bash
cd backend
# Activate venv
.\venv\Scripts\activate   # Windows
# source venv/bin/activate  # macOS/Linux

# Start FastAPI
uvicorn app.main:app --reload --port 8000
```

#### Frontend Server
```bash
cd frontend
npm run dev
```

**Verify:**
- Backend: http://localhost:8000
- Frontend: http://localhost:5173

### 2. Setup ngrok Tunnel

```bash
# Start ngrok
ngrok http 8000

# Copy the HTTPS forwarding URL
# Example: https://abc123.ngrok.io
```

### 3. Configure Twilio Webhook

1. Open Twilio Console: https://console.twilio.com/
2. Navigate to: **Messaging → Try it out → Send a WhatsApp message**
3. Go to **Sandbox Settings**
4. In "When a message comes in" field, paste:
   ```
   https://your-ngrok-url.ngrok.io/webhook/whatsapp
   ```
5. Set HTTP Method to: **POST**
6. Click **Save**

### 4. WhatsApp Conversation Flow (Record This)

**Open WhatsApp on your phone and send to Twilio sandbox number:**

```
Step 1: Initial Message
You: Hi
Bot: Which product is this review for?

Step 2: Product Name
You: iPhone 15
Bot: What's your name?

Step 3: User Name
You: Aditi
Bot: Please send your review for iPhone 15.

Step 4: Review Text
You: Amazing battery life.
Bot: Thanks Aditi — your review for iPhone 15 has been recorded.
```

**Record another review (optional):**
```
You: Hello
Bot: Which product is this review for?
You: MacBook Pro
Bot: What's your name?
You: John
Bot: Please send your review for MacBook Pro.
You: Great performance and display!
Bot: Thanks John — your review for MacBook Pro has been recorded.
```

### 5. Verify Backend API (Record Terminal)

**PowerShell:**
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/api/reviews" -Method GET | Select-Object -ExpandProperty Content
```

**Bash/curl:**
```bash
curl http://localhost:8000/api/reviews
```

**Show the JSON response with all reviews.**

### 6. Show Frontend Dashboard (Record Browser)

1. Open browser to: http://localhost:5173
2. Show the reviews table with all submitted data
3. Point out key columns:
   - User Name
   - Product
   - Review
   - Timestamp
   - Contact Number
4. Optionally refresh to show real-time updates

### 7. Optional: Show Code Structure

Briefly show:
- `backend/app/main.py` - FastAPI routes
- `backend/app/twilio_handler.py` - Conversation logic
- `frontend/src/components/ReviewsTable.jsx` - React component
- `backend/db/schema.sql` - Database schema

## 🎬 Recording Tips

1. **Start Recording** before executing any commands
2. **Speak clearly** and explain what you're doing
3. **Keep window sizes** consistent and readable
4. **Zoom in** on terminal text if needed
5. **Pause briefly** between major steps
6. **Show errors** if any occur and how you fix them
7. **End with summary** of what was accomplished

## 📋 Screencast Outline

**Suggested Structure (5-10 minutes):**

1. **Introduction (30 sec)**
   - "WhatsApp Product Review Collector Demo"
   - Tech stack overview

2. **Backend Setup (1 min)**
   - Show running backend server
   - Show API endpoint with curl/Postman

3. **Frontend Setup (30 sec)**
   - Show React app running
   - Show empty or sample table

4. **Twilio Configuration (1 min)**
   - Show ngrok tunnel
   - Show Twilio webhook configuration

5. **WhatsApp Demo (3 min)**
   - Complete conversation flow
   - Submit 2-3 reviews

6. **Verify Results (2 min)**
   - Check API response
   - Show frontend table with new reviews
   - Highlight timestamp and data fields

7. **Conclusion (30 sec)**
   - Summary of features
   - Mention GitHub repo

## ✅ Final Checklist

Before recording:
- [ ] All services running (backend, frontend, ngrok)
- [ ] Twilio webhook configured
- [ ] WhatsApp sandbox joined
- [ ] Clean terminal windows
- [ ] Browser tabs organized
- [ ] Test the full flow once
- [ ] Close unnecessary applications
- [ ] Disable notifications
- [ ] Check audio levels

After recording:
- [ ] Review the video
- [ ] Add captions if needed
- [ ] Export in high quality (1080p recommended)
- [ ] Upload to YouTube/Vimeo/Google Drive
- [ ] Add link to README.md

## 🎥 Export Settings

**Recommended:**
- Resolution: 1920x1080 (1080p)
- Frame rate: 30 fps
- Format: MP4
- Codec: H.264
- Audio: AAC, 128 kbps

---

**Good luck with your screencast! 🚀**
