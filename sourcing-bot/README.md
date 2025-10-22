# Sourcing Bot

Automated service for monitoring supplier availability and pricing for the eBay Listing Manager.

## Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers:
```bash
playwright install chromium
```

3. Copy `.env.example` to `.env` and configure:
```bash
cp .env.example .env
```

4. Set up Google Service Account:
   - Create a service account in Google Cloud Console
   - Download the JSON key file
   - Share your Google Sheets with the service account email
   - Update `GOOGLE_SERVICE_ACCOUNT_FILE` in `.env`

5. Configure email service (SendGrid or Gmail):
   - For SendGrid: Get API key from SendGrid dashboard
   - For Gmail: Enable 2FA and create an app password

## Running the Bot

Run the bot with scheduler:
```bash
python main.py
```

The bot will:
- Run immediately on startup
- Schedule subsequent runs with random jitter (30-59 minutes)
- Process Sam's Club and Amazon products separately
- Send email alerts for unavailable products or price increases

## Project Structure

```
sourcing-bot/
├── main.py              # Entry point with scheduler
├── config.py            # Configuration settings
├── scrapers/            # Platform-specific scrapers
│   ├── base.py
│   ├── samsclub_scraper.py
│   └── amazon_scraper.py
├── workers/             # Worker logic for each platform
│   ├── base_worker.py
│   ├── samsclub_worker.py
│   └── amazon_worker.py
└── utils/               # Utility functions
    ├── logger.py
    ├── sheets_client.py
    └── email_service.py
```

## Development

The current implementation includes placeholder logic for:
- Google Sheets API integration
- Playwright scraping logic for Sam's Club and Amazon
- Email alert formatting and sending

These will be implemented in subsequent tasks.

## Logging

Logs are written to:
- Console (stdout)
- `sourcing-bot.log` file

Configure log level in `.env` with `LOG_LEVEL` (DEBUG, INFO, WARNING, ERROR).
