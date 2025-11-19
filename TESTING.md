# Testing Guide

## Install Pytest

```bash
cd backend
.\venv\Scripts\activate  # Windows
pip install pytest pytest-cov
```

Update `requirements.txt`:
```
pytest
pytest-cov
```

## Run Tests

### Run all tests
```bash
pytest tests/
```

### Run with verbose output
```bash
pytest tests/ -v
```

### Run specific test file
```bash
pytest tests/test_api.py
```

### Run specific test function
```bash
pytest tests/test_api.py::test_full_conversation_flow -v
```

### Run with coverage report
```bash
pytest tests/ --cov=app --cov-report=html
```

### Run with output (print statements)
```bash
pytest tests/ -v -s
```

## Test Structure

```
backend/
├── tests/
│   ├── __init__.py
│   └── test_api.py         # API endpoint tests
├── app/
│   ├── main.py
│   ├── models.py
│   └── ...
└── pytest.ini              # Optional pytest configuration
```

## Test Coverage

The test suite covers:

1. **Health Check**: Root endpoint
2. **Empty Database**: Getting reviews when none exist
3. **Full Conversation Flow**: Complete WhatsApp interaction
4. **Multiple Reviews**: Different users submitting reviews
5. **Missing Fields**: Error handling for incomplete requests
6. **Conversation Restart**: Starting new conversation after completion
7. **Review Ordering**: Verifying correct sort order

## Create pytest.ini (Optional)

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --strict-markers
markers =
    slow: marks tests as slow
    integration: marks tests as integration tests
```

## Continuous Integration

### GitHub Actions Example

Create `.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd backend
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        cd backend
        pytest tests/ --cov=app --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./backend/coverage.xml
```

## Advanced Testing

### Test with Redis (if using Redis sessions)

```python
import fakeredis
import pytest

@pytest.fixture
def mock_redis(monkeypatch):
    fake_redis = fakeredis.FakeRedis()
    monkeypatch.setattr("app.session_store.redis_client", fake_redis)
    return fake_redis

def test_redis_session(client, mock_redis):
    # Your test here
    pass
```

### Test Twilio Signature Validation

```python
def test_invalid_signature(client):
    response = client.post(
        "/webhook/whatsapp",
        data={"From": "whatsapp:+123", "Body": "Hi"},
        headers={"X-Twilio-Signature": "invalid_signature"}
    )
    # Should return 403 if validation is enabled
    assert response.status_code == 403
```

## Debugging Tests

### Run single test with debugging
```bash
pytest tests/test_api.py::test_full_conversation_flow -v -s --pdb
```

### Show local variables on failure
```bash
pytest tests/ -l
```

### Stop at first failure
```bash
pytest tests/ -x
```

## Test Database

Tests use an isolated SQLite database (`test.db`) that is:
- Created fresh for each test function
- Automatically cleaned up after each test
- Independent of your development database

## Best Practices

1. ✅ Use fixtures for common setup
2. ✅ Test happy path and error cases
3. ✅ Keep tests independent and isolated
4. ✅ Use descriptive test names
5. ✅ Mock external services (Twilio, Redis)
6. ✅ Test edge cases and boundary conditions
7. ✅ Maintain high test coverage (>80%)
