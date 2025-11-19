# Redis Session Storage Setup

## Install Redis

**Windows:**
- Download from: https://github.com/microsoftarchive/redis/releases
- Or use WSL: `sudo apt-get install redis-server`
- Or use Docker: `docker run -d -p 6379:6379 redis:7`

**macOS:**
```bash
brew install redis
brew services start redis
```

**Linux:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis-server
```

## Install Python Redis Client

```bash
cd backend
.\venv\Scripts\activate  # Windows
pip install redis
```

Update `requirements.txt`:
```
redis
```

## Configure Environment

Add to `backend/.env`:
```env
REDIS_URL=redis://localhost:6379/0
```

## Update Configuration

Add to `backend/app/config.py`:
```python
class Settings(BaseSettings):
    # ... existing fields ...
    
    # Redis connection URL
    REDIS_URL: str = "redis://localhost:6379/0"
```

## Switch to Redis Sessions

### Option 1: Replace existing handler

Rename files:
```bash
mv app/twilio_handler.py app/twilio_handler_db.py
mv app/twilio_handler_redis.py app/twilio_handler.py
```

### Option 2: Update imports in main.py

In `backend/app/main.py`, change:
```python
from app.twilio_handler import handle_incoming_message
```

To:
```python
from app.twilio_handler_redis import handle_incoming_message
```

## Benefits of Redis Sessions

- **Fast**: In-memory storage
- **TTL**: Automatic expiration after 1 hour
- **Scalable**: Can handle high concurrency
- **Stateless**: Backend servers can scale horizontally
- **Persistence**: Optional Redis persistence configuration

## Redis Commands for Debugging

```bash
# Connect to Redis CLI
redis-cli

# List all sessions
KEYS session:*

# Get specific session
GET session:whatsapp:+15005550006

# Delete specific session
DEL session:whatsapp:+15005550006

# Check TTL
TTL session:whatsapp:+15005550006

# Clear all sessions
FLUSHDB
```

## Docker Compose Update

Add Redis service to `docker-compose.yml`:

```yaml
services:
  redis:
    image: redis:7-alpine
    container_name: whatsapp_redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes

  backend:
    # ... existing config ...
    environment:
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - postgres
      - redis

volumes:
  postgres_data:
  redis_data:
```

## Testing Redis Sessions

```python
# Test in Python shell
from app import session_store

# Set session
session_store.set_session("test:+123", {"state": "ASK_PRODUCT", "temp_product": "iPhone"})

# Get session
data = session_store.get_session("test:+123")
print(data)

# Update session
session_store.update_session("test:+123", state="ASK_NAME", temp_name="John")

# Delete session
session_store.delete_session("test:+123")
```
