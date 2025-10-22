# eBay Auth Proxy

FastAPI service for handling OAuth flows and token management for the eBay Listing Manager.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and configure:
```bash
cp .env.example .env
```

3. Generate an encryption key:
```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

4. Run the server:
```bash
python main.py
```

Or with uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

### OAuth
- `POST /oauth/start` - Initiate OAuth flow
- `GET /oauth/callback` - Handle OAuth callback

### Token Management
- `POST /token/refresh` - Refresh access token

### Accounts
- `GET /accounts` - List connected accounts

### Bot Control
- `POST /bot/run` - Trigger sourcing bot
- `GET /bot/status/{job_id}` - Get bot job status

## Project Structure

```
auth-proxy/
├── main.py              # FastAPI application entry point
├── config.py            # Configuration and settings
├── models/              # Pydantic models
│   └── token.py
├── routers/             # API route handlers
│   ├── oauth.py
│   ├── token.py
│   ├── accounts.py
│   └── bot.py
├── services/            # Business logic services
│   ├── encryption.py
│   └── secrets_manager.py
└── utils/               # Utility functions
    └── ebay_client.py
```

## Development

The current implementation includes placeholder logic for:
- OAuth token exchange
- Secrets manager integration (GCP/AWS)
- Token refresh logic

These will be implemented in subsequent tasks.
