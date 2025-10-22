# eBay Listing Manager

A multi-account eBay management system that enables sellers to manage listings, messages, and orders across multiple eBay accounts while using Google Sheets as the central data hub. Includes an automated sourcing bot that monitors supplier availability and pricing.

## Project Structure

```
ebay-listing-manager/
├── frontend/              # Next.js 14 web application
├── auth-proxy/           # FastAPI OAuth and token management service
├── sourcing-bot/         # Python automated sourcing service
├── scripts/              # Helper scripts for secrets management
├── docs/                 # Documentation
└── .kiro/                # Kiro spec files
```

## Features

- **Multi-Account Support**: Connect and manage multiple eBay accounts with secure OAuth authentication
- **Automated Sourcing**: Monitor supplier pricing and availability with automated bots (Sam's Club, Amazon)
- **Google Sheets Integration**: Use Google Sheets as your central data hub for products and listings
- **Bulk Operations**: Perform bulk listing operations efficiently with eBay's Feed API
- **Message Management**: Read and respond to buyer messages across all accounts
- **Orders Dashboard**: View order details and fulfillment status
- **AI-Assisted Listing Creation**: Generate professional listings with minimal manual data entry

## Quick Start

### Prerequisites

- Node.js 18+ (for frontend)
- Python 3.11+ (for backend services)
- Google Cloud or AWS account (for secrets management)
- eBay Developer Account with API credentials
- Google Service Account with Sheets API access

### 1. Frontend Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local
# Edit .env.local with your configuration
npm run dev
```

Frontend will be available at http://localhost:3000

### 2. Auth Proxy Setup

```bash
cd auth-proxy
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
python main.py
```

Auth Proxy will be available at http://localhost:8000

### 3. Sourcing Bot Setup

```bash
cd sourcing-bot
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
# Edit .env with your configuration
python main.py
```

### 4. Secrets Management Setup

```bash
cd scripts
pip install -r requirements.txt

# Setup secrets structure
python setup-secrets.py --provider gcp --environment production --create-encryption-key

# Follow the output instructions to create secrets
```

## Documentation

- [Secrets Management Guide](docs/secrets-management.md) - Comprehensive guide for managing secrets
- [Frontend README](frontend/README.md) - Next.js application documentation
- [Auth Proxy README](auth-proxy/README.md) - FastAPI service documentation
- [Sourcing Bot README](sourcing-bot/README.md) - Automated sourcing service documentation
- [Scripts README](scripts/README.md) - Helper scripts documentation

## Architecture

### System Components

- **Frontend (Next.js)**: User interface for managing listings, messages, orders, and accounts
- **Auth Proxy (FastAPI)**: Handles OAuth flows, token management, and bot orchestration
- **Sourcing Bot (Python)**: Automated service for monitoring supplier pricing and availability
- **Google Sheets**: Central data hub for products and listings
- **Secrets Manager**: Secure storage for OAuth tokens and API credentials (GCP or AWS)

### Technology Stack

**Frontend:**
- Next.js 14 with App Router
- React Query for state management
- TailwindCSS for styling
- TypeScript

**Backend:**
- FastAPI (Auth Proxy)
- Python 3.11+ (Sourcing Bot)
- Playwright for web scraping
- APScheduler for job scheduling

**Infrastructure:**
- Google Cloud Secret Manager or AWS Secrets Manager
- Cloud Run or AWS Lambda (for Auth Proxy)
- Cloud Run or EC2 (for Sourcing Bot)
- Vercel or AWS Amplify (for Frontend)

## Development

### Running Tests

```bash
# Frontend tests
cd frontend
npm test

# Backend tests (when implemented)
cd auth-proxy
pytest

cd sourcing-bot
pytest
```

### Building for Production

```bash
# Frontend
cd frontend
npm run build

# Auth Proxy (Docker)
cd auth-proxy
docker build -t auth-proxy .

# Sourcing Bot (Docker)
cd sourcing-bot
docker build -t sourcing-bot .
```

## Deployment

Refer to individual service READMEs for deployment instructions:
- [Frontend Deployment](frontend/README.md#deployment)
- [Auth Proxy Deployment](auth-proxy/README.md#deployment)
- [Sourcing Bot Deployment](sourcing-bot/README.md#deployment)

## Security

- OAuth tokens are encrypted with AES-256 before storage
- Secrets are stored in cloud-based secrets managers (GCP or AWS)
- CORS restrictions enforce allowed origins
- Service accounts follow principle of least privilege
- Regular secret rotation schedules are enforced

See [Secrets Management Guide](docs/secrets-management.md) for detailed security practices.

## Contributing

This is a private project. For questions or issues, contact the project maintainer.

## License

Proprietary - All rights reserved

## Support

For issues or questions:
1. Check the documentation in the `docs/` directory
2. Review individual service READMEs
3. Contact the project maintainer

## Roadmap

See `.kiro/specs/ebay-listing-manager/tasks.md` for the complete implementation plan.

Current status: Project structure and configuration complete (Task 1)

Next steps:
- Implement Auth Proxy OAuth flow (Task 2)
- Build frontend OAuth integration (Task 3)
- Implement eBay API integrations (Tasks 4-7)
- Complete Google Sheets integration (Task 8)
- Implement sourcing bot scrapers (Tasks 9-10)
- Add alert system and scheduling (Tasks 11-12)
# SourcePilot
# SourcePilot
# SourcePilot
