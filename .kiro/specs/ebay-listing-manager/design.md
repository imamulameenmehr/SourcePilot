# Design Document

## Overview

The eBay Listing Manager is a full-stack application consisting of a Next.js frontend, a thin FastAPI backend (Auth Proxy), and a Python-based Sourcing Bot service. The architecture follows a hybrid approach where the frontend directly calls eBay APIs and Google Sheets API for most operations, while the Auth Proxy handles OAuth flows and token management. The Sourcing Bot runs as a scheduled service that monitors supplier pricing and availability.

### Key Design Principles

1. **Minimal Backend**: Only OAuth, token refresh, and bot orchestration run server-side
2. **Client-Side First**: Frontend makes direct API calls to eBay and Google Sheets where possible
3. **Google Sheets as Database**: No traditional database; Sheets serves as the data layer
4. **Headless Automation**: Playwright for reliable supplier scraping
5. **Multi-Tenancy**: Support multiple eBay accounts per user with isolated token storage

## Architecture

### System Components

```mermaid
graph TB
    subgraph Frontend
        A[Next.js App]
        B[React Query Cache]
        C[Google Sheets Client]
    end
    
    subgraph Auth Proxy
        D[FastAPI Server]
        E[Token Manager]
        F[Secrets Manager]
    end
    
    subgraph Sourcing Bot
        G[Scheduler]
        H[Playwright Workers]
        I[Email Service]
    end
    
    subgraph External Services
        J[eBay APIs]
        K[Google Sheets API]
        L[Sam's Club]
        M[Amazon]
    end
    
    A --> D
    A --> J
    A --> K
    D --> F
    D --> J
    E --> F
    G --> H
    H --> L
    H --> M
    H --> K
    I --> A

```

### Technology Stack

**Frontend:**
- Next.js 14 (App Router)
- React Query for API state management
- TailwindCSS for styling
- Google Sheets API client library
- Axios for HTTP requests

**Auth Proxy (Backend):**
- FastAPI (Python)
- Google Cloud Secret Manager or AWS Secrets Manager
- Redis for short-lived token caching (optional)

**Sourcing Bot:**
- Python 3.11+
- Playwright for headless browser automation
- APScheduler for job scheduling
- SendGrid or Gmail API for email alerts

**Infrastructure:**
- Cloud Run or AWS Lambda for Auth Proxy
- Cloud Run or EC2 for Sourcing Bot
- Cloud Scheduler or EventBridge for cron triggers

## Components and Interfaces

### 1. Auth Proxy Service

The Auth Proxy is a minimal FastAPI service that handles OAuth flows and token management.

**Endpoints:**

```python
POST /oauth/start
# Initiates OAuth flow for an eBay account
# Request: { "account_name": str }
# Response: { "authorization_url": str, "state": str }

GET /oauth/callback
# Handles eBay OAuth callback
# Query params: code, state
# Response: { "success": bool, "account_id": str }

POST /token/refresh
# Refreshes an expired access token
# Request: { "account_id": str }
# Response: { "access_token": str, "expires_in": int }

GET /accounts
# Lists all connected eBay accounts with token health
# Response: [{ "account_id": str, "account_name": str, "token_valid": bool, "expires_at": str }]

POST /bot/run
# Manually triggers sourcing bot run
# Request: { "platform": str (optional) }
# Response: { "job_id": str, "status": str }

GET /bot/status/{job_id}
# Gets status of a sourcing bot job
# Response: { "status": str, "progress": int, "alerts": [] }
```

**Token Storage Schema:**

```json
{
  "account_id": "uuid",
  "account_name": "My Store 1",
  "refresh_token": "encrypted_token",
  "access_token": "short_lived_token",
  "expires_at": "2025-10-22T12:00:00Z",
  "scopes": ["sell.inventory", "sell.fulfillment", "sell.marketing"],
  "created_at": "2025-10-01T10:00:00Z"
}
```

### 2. Frontend Application

**Page Structure:**

```
/dashboard
  - Overview metrics (orders, active listings, messages)
  
/accounts
  - List of connected eBay accounts
  - Connect new account button
  - Token health indicators
  
/listings
  - Searchable grid with filters
  - Bulk actions (end, relist)
  - Create listing button
  
/listings/create
  - AI-assisted form
  - Image upload
  - Category selection
  
/messages
  - Inbox with threads
  - Reply interface
  - Image attachment support
  
/orders
  - Orders grid with filters
  - Order detail view
  - Fulfillment status
  
/sourcing
  - Products sheet sync status
  - Availability/price alerts
  - Manual bot trigger
```

**State Management:**

React Query handles all API state with these query keys:
- `['accounts']` - Connected eBay accounts
- `['listings', accountId, filters]` - Listings data
- `['messages', accountId]` - Message threads
- `['orders', accountId, filters]` - Orders data
- `['sourcing', 'alerts']` - Sourcing alerts from Sheets
- `['sheets', 'products']` - Products sheet data
- `['sheets', 'listings']` - Listings sheet data

**eBay API Client:**

```typescript
class EbayClient {
  constructor(accountId: string, authProxy: AuthProxyClient)
  
  // Inventory API
  async createOrReplaceInventoryItem(sku: string, data: InventoryItem): Promise<void>
  async getInventoryItem(sku: string): Promise<InventoryItem>
  async createOffer(data: Offer): Promise<OfferId>
  async bulkCreateOffer(offers: Offer[]): Promise<BulkResponse>
  async publishOffer(offerId: string): Promise<void>
  
  // Feed API
  async createFeedTask(taskType: string, file: File): Promise<TaskId>
  async getFeedTaskStatus(taskId: string): Promise<TaskStatus>
  async downloadFeedResult(taskId: string): Promise<Blob>
  
  // Trading API (SOAP)
  async getMyMessages(params: MessageFilter): Promise<Message[]>
  async addMemberMessageAAQ(orderId: string, message: string): Promise<void>
  async addMemberMessageRTQ(itemId: string, message: string): Promise<void>
  
  // Fulfillment API
  async getOrders(filter: OrderFilter): Promise<Order[]>
  async getOrder(orderId: string): Promise<OrderDetail>
}
```

### 3. Google Sheets Integration

**Products Sheet Schema:**

| Column | Type | Description |
|--------|------|-------------|
| sku | string | Unique product identifier |
| ebay_account | string | Account ID from auth proxy |
| ebay_item_id | string | eBay listing ID |
| sourcing_platform | string | "samsclub" or "amazon" |
| source_url | string | Product URL at supplier |
| preferred_store | string | Sam's Club store ID |
| zip | string | ZIP code for delivery checks |
| sheet_cost | number | Baseline supplier price |
| max_cost | number | Alert threshold price |
| in_stock | string | "Y" or "N" |
| current_cost | number | Last scraped price |
| fulfillment_mode | string | "pickup" or "delivery" |
| last_checked | datetime | Last bot check timestamp |
| notes | string | Free-form notes |

**Listings Sheet Schema:**

| Column | Type | Description |
|--------|------|-------------|
| sku | string | Links to products sheet |
| title | string | eBay listing title |
| price | number | Selling price |
| quantity | number | Available quantity |
| condition | string | NEW, USED, etc. |
| images | string | Comma-separated URLs |
| category_id | string | eBay category ID |
| policy_set | string | Payment/return/shipping policy IDs |
| status | string | draft, active, ended |
| offer_id | string | eBay offer ID |
| marketplace_id | string | EBAY_US, EBAY_UK, etc. |

**Sheets API Client:**

```typescript
class SheetsClient {
  constructor(serviceAccountKey: string)
  
  async readProducts(): Promise<ProductRow[]>
  async readListings(): Promise<ListingRow[]>
  async updateProductRow(sku: string, updates: Partial<ProductRow>): Promise<void>
  async updateListingRow(sku: string, updates: Partial<ListingRow>): Promise<void>
  async appendListing(listing: ListingRow): Promise<void>
}
```

### 4. Sourcing Bot Service

**Architecture:**

The bot runs as a scheduled service with these components:

1. **Scheduler**: APScheduler with interval trigger (30-59 min jitter)
2. **Worker Pool**: One worker per platform (Sam's Club, Amazon)
3. **Browser Manager**: Playwright context pool with stealth plugins
4. **Alert Aggregator**: Collects issues during run
5. **Email Reporter**: Sends summary at end of run

**Bot Flow:**

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant W as Worker
    participant P as Playwright
    participant G as Google Sheets
    participant E as Email Service
    
    S->>W: Trigger run
    W->>G: Read products sheet
    loop For each product row
        W->>P: Launch browser
        P->>P: Navigate to URL
        P->>P: Set location/ZIP
        P->>P: Scrape price & availability
        P->>W: Return data
        W->>G: Update row (current_cost, in_stock, last_checked)
        alt Price > max_cost OR unavailable
            W->>W: Add to alerts[]
        end
    end
    W->>E: Send alert email
    E->>E: Format table with deltas
```

**Scraper Implementations:**

```python
class SamsClubScraper:
    async def check_availability(self, url: str, store_id: str, zip_code: str) -> ScraperResult:
        # Set location to ZIP
        # Check pickup at store_id
        # Check delivery availability
        # Scrape price
        # Return { available: bool, price: float, fulfillment_mode: str }

class AmazonScraper:
    async def check_availability(self, url: str, zip_code: str) -> ScraperResult:
        # Set ship-to ZIP
        # Check "In Stock" status
        # Scrape price
        # Return { available: bool, price: float }
```

**Alert Email Template:**

```
Subject: Sourcing Alert - [N] Products Need Attention

Hi,

The sourcing bot found [N] products that need your attention:

UNAVAILABLE PRODUCTS:
| SKU | Platform | Last Price | Status |
|-----|----------|------------|--------|
| ... | ...      | ...        | Out of Stock |

PRICE ALERTS (Exceeded max_cost):
| SKU | Platform | Sheet Cost | Current Cost | Delta | Max Cost |
|-----|----------|------------|--------------|-------|----------|
| ... | ...      | $10.00     | $12.50       | +$2.50| $11.00   |

Last checked: 2025-10-22 10:30 AM

- eBay Listing Manager Bot
```

## Data Models

### TypeScript Models (Frontend)

```typescript
interface EbayAccount {
  id: string;
  name: string;
  tokenValid: boolean;
  expiresAt: string;
  scopes: string[];
}

interface InventoryItem {
  sku: string;
  product: {
    title: string;
    description: string;
    imageUrls: string[];
    aspects: Record<string, string[]>;
  };
  condition: string;
  availability: {
    shipToLocationAvailability: {
      quantity: number;
    };
  };
}

interface Offer {
  sku: string;
  marketplaceId: string;
  format: string; // FIXED_PRICE
  availableQuantity: number;
  categoryId: string;
  listingPolicies: {
    paymentPolicyId: string;
    returnPolicyId: string;
    fulfillmentPolicyId: string;
  };
  pricingSummary: {
    price: {
      value: string;
      currency: string;
    };
  };
}

interface Message {
  messageId: string;
  sender: string;
  subject: string;
  body: string;
  receivedDate: string;
  itemId?: string;
  orderId?: string;
}

interface Order {
  orderId: string;
  buyer: {
    username: string;
  };
  orderFulfillmentStatus: string;
  orderPaymentStatus: string;
  pricingSummary: {
    total: {
      value: string;
      currency: string;
    };
  };
  lineItems: LineItem[];
}

interface ProductRow {
  sku: string;
  ebayAccount: string;
  ebayItemId: string;
  sourcingPlatform: 'samsclub' | 'amazon';
  sourceUrl: string;
  preferredStore: string;
  zip: string;
  sheetCost: number;
  maxCost: number;
  inStock: 'Y' | 'N';
  currentCost: number;
  fulfillmentMode: 'pickup' | 'delivery';
  lastChecked: string;
  notes: string;
}

interface ListingRow {
  sku: string;
  title: string;
  price: number;
  quantity: number;
  condition: string;
  images: string;
  categoryId: string;
  policySet: string;
  status: 'draft' | 'active' | 'ended';
  offerId: string;
  marketplaceId: string;
}
```

### Python Models (Backend & Bot)

```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Literal

class TokenData(BaseModel):
    account_id: str
    account_name: str
    refresh_token: str
    access_token: Optional[str]
    expires_at: datetime
    scopes: list[str]

class ScraperResult(BaseModel):
    available: bool
    price: Optional[float]
    fulfillment_mode: Optional[Literal['pickup', 'delivery']]
    error: Optional[str]

class ProductAlert(BaseModel):
    sku: str
    platform: str
    issue_type: Literal['unavailable', 'price_exceeded']
    sheet_cost: float
    current_cost: Optional[float]
    max_cost: float
    delta: Optional[float]
```

## Error Handling

### Frontend Error Handling

**eBay API Errors:**
- 401 Unauthorized → Trigger token refresh via Auth Proxy
- 429 Rate Limit → Show user-friendly message, implement exponential backoff
- 400 Bad Request → Display validation errors from eBay response
- 500 Server Error → Retry with exponential backoff (max 3 attempts)

**Google Sheets Errors:**
- 403 Forbidden → Check service account permissions
- 404 Not Found → Prompt user to configure sheet IDs
- Network errors → Retry with backoff

**UI Error Display:**
- Toast notifications for transient errors
- Inline validation errors on forms
- Error boundary for component crashes
- Detailed error logs in browser console (dev mode only)

### Auth Proxy Error Handling

**OAuth Errors:**
- Invalid authorization code → Return clear error to frontend
- Token refresh failure → Mark account as invalid, notify user
- Secrets Manager unavailable → Return 503, log critical alert

**Rate Limiting:**
- Implement per-account rate limiting (5000 calls/day for eBay)
- Return 429 with Retry-After header
- Track usage in Redis cache

### Sourcing Bot Error Handling

**Scraping Errors:**
- Page load timeout → Skip product, log warning, continue
- Element not found → Mark as error in sheet, continue
- Captcha detected → Pause worker, send admin alert
- Network error → Retry with exponential backoff (max 3 attempts)

**Graceful Degradation:**
- If Sam's Club scraper fails completely → Continue with Amazon
- If Sheets API fails → Cache results, retry on next run
- If email service fails → Log alerts to file, retry send

**Monitoring:**
- Log all errors to structured logging service
- Track success rate per platform
- Alert on >10% failure rate

## Testing Strategy

### Frontend Testing

**Unit Tests (Vitest):**
- Component rendering and interactions
- API client methods with mocked responses
- Utility functions and helpers
- Form validation logic

**Integration Tests:**
- React Query hooks with mock API
- Multi-step flows (create listing → publish)
- Error handling and retry logic

**E2E Tests (Playwright):**
- Complete OAuth flow
- Create and publish listing
- Send message reply
- Bulk operations

### Backend Testing

**Unit Tests (pytest):**
- Token encryption/decryption
- OAuth flow logic
- Token refresh logic
- Endpoint request/response validation

**Integration Tests:**
- Full OAuth flow with eBay sandbox
- Token storage and retrieval
- Secrets Manager integration

### Sourcing Bot Testing

**Unit Tests:**
- Scraper logic with mocked Playwright
- Alert aggregation logic
- Email template generation

**Integration Tests:**
- Full scraping flow with real URLs (test products)
- Sheets API read/write operations
- Email sending

**Manual Testing:**
- Verify scraping accuracy on live sites
- Test with various product states (in stock, out of stock, price changes)
- Validate email formatting

### Test Coverage Goals

- Frontend: >80% coverage for business logic
- Backend: >90% coverage for auth flows
- Bot: >85% coverage for scraping logic

### Testing Environments

- **Development**: Local with mocked APIs
- **Staging**: eBay Sandbox environment + test Google Sheet
- **Production**: Real eBay production APIs with monitoring

## Security Considerations

### Authentication & Authorization

- eBay refresh tokens encrypted with AES-256 before storage
- Per-account encryption keys derived from master key + account_id
- Short-lived JWT tokens (15 min) issued to frontend
- CORS restricted to application domain only
- No sensitive tokens in frontend localStorage

### API Security

- All Auth Proxy endpoints require authentication
- Rate limiting per account and per IP
- Input validation on all endpoints
- SQL injection prevention (N/A - no SQL database)
- XSS prevention via React's built-in escaping

### Sourcing Bot Security

- Playwright runs in sandboxed containers
- No execution of arbitrary code from scraped content
- User-Agent rotation to avoid detection
- Respect robots.txt (acknowledge ToS risk)
- Secure credential storage for email service

### Compliance

- GDPR: No PII stored except eBay account names
- eBay API Terms: Comply with rate limits and usage policies
- Scraping ToS: Acknowledge risk, implement respectful scraping (delays, user-agent)

## Deployment Architecture

### Infrastructure Components

**Frontend (Next.js):**
- Deploy to Vercel or AWS Amplify
- Environment variables for Auth Proxy URL, Google Sheets config
- CDN for static assets

**Auth Proxy (FastAPI):**
- Deploy to Cloud Run (auto-scaling) or AWS Lambda
- Environment variables for Secrets Manager, eBay app credentials
- Health check endpoint for monitoring

**Sourcing Bot:**
- Deploy to Cloud Run (scheduled) or EC2 with cron
- Playwright browser binaries included in container
- Environment variables for Sheets API, email service

**Secrets Management:**
- Google Cloud Secret Manager or AWS Secrets Manager
- Separate secrets per environment (dev, staging, prod)
- Automatic rotation for service account keys

### Monitoring & Observability

- Application logs to Cloud Logging or CloudWatch
- Error tracking with Sentry
- Uptime monitoring for Auth Proxy
- Bot run success/failure metrics
- eBay API rate limit tracking

### Scaling Considerations

- Auth Proxy: Stateless, scales horizontally
- Frontend: Static, scales via CDN
- Bot: Vertical scaling (more CPU for parallel workers)
- Rate limiting: Redis for distributed rate limit tracking

## Performance Optimization

### Frontend

- React Query caching reduces API calls
- Virtualized lists for large datasets (listings, orders)
- Lazy loading for images
- Code splitting by route
- Debounced search inputs

### Auth Proxy

- Redis cache for access tokens (avoid refresh on every call)
- Connection pooling for Secrets Manager
- Async I/O for all external calls

### Sourcing Bot

- Parallel workers per platform (max 3 concurrent)
- Browser context reuse within worker
- Batch Sheets API updates (every 10 products)
- Jittered scheduling to avoid thundering herd

## Future Enhancements

1. **Amazon PA-API Integration**: Replace scraping with official API when approved
2. **Promoted Listings**: Integrate Sell Marketing API for campaigns
3. **Analytics Dashboard**: Sales trends, profit margins, inventory turnover
4. **Mobile App**: React Native app for on-the-go management
5. **Multi-User Support**: Team accounts with role-based access
6. **Webhook Integration**: Real-time order notifications from eBay
7. **AI Price Optimization**: ML model for dynamic pricing based on competition
