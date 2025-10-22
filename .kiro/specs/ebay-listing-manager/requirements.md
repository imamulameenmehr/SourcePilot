# Requirements Document

## Introduction

The eBay Listing Manager is a multi-account eBay management system that enables sellers to manage listings, messages, and orders across multiple eBay accounts while using Google Sheets as the central data hub. The system includes an automated sourcing bot that monitors supplier availability and pricing (Sam's Club, Amazon) and alerts owners when products become unavailable or exceed cost thresholds.

## Glossary

- **System**: The eBay Listing Manager application
- **Auth Proxy**: A thin backend service that handles OAuth token exchange, refresh, and API call signing
- **Sourcing Bot**: An automated service that checks supplier availability and pricing using headless browser automation
- **Inventory Item**: An eBay product representation created via the Inventory API
- **Offer**: An eBay listing offer that references an inventory item and includes pricing/quantity
- **Feed Task**: A bulk operation job submitted to eBay's Feed API for batch listing operations
- **Refresh Token**: A long-lived OAuth token stored server-side for API authentication
- **Products Sheet**: A Google Sheet containing sourcing data, pricing, and availability thresholds
- **Listings Sheet**: A Google Sheet containing eBay listing details and metadata
- **Preferred Store**: The Sam's Club store ID where pickup availability is checked
- **Max Cost**: The maximum acceptable supplier price before triggering an alert
- **Sheet Cost**: The baseline supplier price recorded in the Products Sheet

## Requirements

### Requirement 1: Multi-Account eBay Authentication

**User Story:** As a seller managing multiple eBay accounts, I want to connect and authenticate each account separately, so that I can manage listings across all my stores from one interface.

#### Acceptance Criteria

1. THE System SHALL provide an OAuth initiation endpoint at /oauth/start that redirects users to eBay's authorization page
2. WHEN an eBay OAuth callback is received, THE Auth Proxy SHALL exchange the authorization code for access and refresh tokens
3. THE Auth Proxy SHALL store refresh tokens securely in a secrets manager with per-account encryption
4. THE System SHALL display token health status for each connected eBay account in the accounts panel
5. WHEN an access token expires, THE Auth Proxy SHALL automatically refresh it using the stored refresh token

### Requirement 2: Inventory and Offer Management via REST API

**User Story:** As a seller, I want to create, update, and publish eBay listings using the modern Inventory API, so that I can manage my inventory efficiently.

#### Acceptance Criteria

1. WHEN a user creates a listing, THE System SHALL call createOrReplaceInventoryItem with SKU and product details
2. WHEN an inventory item exists, THE System SHALL call createOffer with pricing, quantity, and policy references
3. WHEN an offer is created, THE System SHALL call publishOffer to make the listing live on eBay
4. THE System SHALL retrieve inventory items using getInventoryItem by SKU
5. THE System SHALL retrieve offers using getOffers for a given inventory item

### Requirement 3: Bulk Listing Operations via Feed API

**User Story:** As a seller with many listings, I want to perform bulk add, revise, and end operations, so that I can manage large inventories efficiently.

#### Acceptance Criteria

1. WHEN a user initiates a bulk operation, THE System SHALL create an FX_LISTING task via POST /sell/feed/v1/task
2. THE System SHALL upload the bulk operation file in the format required by eBay's Feed API
3. THE System SHALL poll task status using GET /sell/feed/v1/task/{taskId} until completion
4. WHEN a feed task completes, THE System SHALL download the result report via GET /sell/feed/v1/task/{taskId}/download
5. THE System SHALL display task status and results to the user in the listings grid

### Requirement 4: Message Management via Trading API

**User Story:** As a seller, I want to read and respond to buyer messages, so that I can maintain good customer communication.

#### Acceptance Criteria

1. THE System SHALL retrieve messages using GetMyMessages from the Trading API
2. THE System SHALL display message threads in an inbox interface with sender and timestamp
3. WHEN a user replies to an order-related message, THE System SHALL send the response using AddMemberMessageAAQToPartner
4. WHEN a user replies to a listing question, THE System SHALL send the response using AddMemberMessageRTQ
5. THE System SHALL support attaching EPS-hosted image URLs in message replies

### Requirement 5: Orders Dashboard via Fulfillment API

**User Story:** As a seller, I want to view order details and fulfillment status, so that I can track my sales and shipping obligations.

#### Acceptance Criteria

1. THE System SHALL retrieve orders using GET /sell/fulfillment/v1/order with filter parameters
2. WHEN a user selects an order, THE System SHALL fetch detailed order information via getOrder
3. THE System SHALL display shipping fulfillment details using getShippingFulfillment
4. THE System SHALL filter orders by status, date range, and eBay account
5. THE System SHALL display order information in a read-only dashboard context

### Requirement 6: Google Sheets Integration

**User Story:** As a seller, I want to use Google Sheets as my data hub for pricing and sourcing information, so that I can easily update and view data in a familiar interface.

#### Acceptance Criteria

1. THE System SHALL read from a Products Sheet containing SKU, sourcing URLs, pricing, and thresholds
2. THE System SHALL read from a Listings Sheet containing listing details and metadata
3. THE System SHALL write availability and pricing updates to the Products Sheet via Google Sheets API
4. THE System SHALL authenticate with Google Sheets using a service account
5. WHEN listing data changes, THE System SHALL update the Listings Sheet with current status and offer IDs

### Requirement 7: Automated Sourcing Bot for Sam's Club

**User Story:** As a seller sourcing from Sam's Club, I want automated availability and price checks at my preferred store, so that I know when products become unavailable or too expensive.

#### Acceptance Criteria

1. WHEN the Sourcing Bot processes a Sam's Club URL, THE System SHALL use Playwright to navigate to the product page
2. THE System SHALL set the location to the ZIP code specified in the Products Sheet
3. THE System SHALL check pickup availability at the preferred store ID
4. THE System SHALL check home delivery availability to the specified ZIP code
5. THE System SHALL scrape the current price and update the Products Sheet with current_cost and last_checked timestamp

### Requirement 8: Automated Sourcing Bot for Amazon

**User Story:** As a seller sourcing from Amazon, I want automated availability and price checks for delivery to my ZIP code, so that I can monitor product availability and pricing.

#### Acceptance Criteria

1. WHEN the Sourcing Bot processes an Amazon URL, THE System SHALL use Playwright to navigate to the product page
2. THE System SHALL set the ship-to address to the ZIP code specified in the Products Sheet
3. THE System SHALL check in-stock status for the specified ZIP code
4. THE System SHALL scrape the current price and update the Products Sheet
5. THE System SHALL update the in_stock field with Y or N based on availability

### Requirement 9: Sourcing Alert System

**User Story:** As a seller, I want to receive email alerts when products become unavailable or exceed my cost thresholds, so that I can take action on problematic inventory.

#### Acceptance Criteria

1. WHEN current_cost exceeds max_cost, THE System SHALL add the product to the alerts list
2. WHEN a product becomes unavailable, THE System SHALL add the product to the alerts list
3. WHEN the Sourcing Bot completes a run, THE System SHALL send an email report to the owner with all alerts
4. THE System SHALL include a table of price deltas and unavailable items in the email
5. THE System SHALL send emails using SendGrid or Gmail API

### Requirement 10: Sourcing Bot Scheduling

**User Story:** As a seller, I want the sourcing bot to run automatically at regular intervals, so that my pricing and availability data stays current without manual intervention.

#### Acceptance Criteria

1. THE System SHALL schedule the Sourcing Bot to run every 30 to 59 minutes with random jitter
2. THE System SHALL process one row at a time with jitter per account to spread load
3. WHEN a sourcing check fails, THE System SHALL implement exponential backoff before retrying
4. THE System SHALL run separate workers for each supplier platform (Sam's Club, Amazon)
5. THE System SHALL respect rate limits for eBay API calls per account

### Requirement 11: AI-Assisted Listing Creation

**User Story:** As a seller, I want to use an AI form to generate listing details, so that I can quickly create professional listings with minimal manual data entry.

#### Acceptance Criteria

1. THE System SHALL provide a form interface for AI-assisted listing creation
2. WHEN a user submits the form, THE System SHALL write a new row to the Listings Sheet
3. THE System SHALL call createOrReplaceInventoryItem with the generated listing data
4. THE System SHALL call createOffer with pricing and quantity from the form
5. THE System SHALL call publishOffer to make the listing live on eBay

### Requirement 12: Listings Grid Interface

**User Story:** As a seller, I want to view and manage all my listings in a searchable grid, so that I can quickly find and take action on specific listings.

#### Acceptance Criteria

1. THE System SHALL display all listings in a grid with search and filter capabilities
2. THE System SHALL filter listings by status (draft, active, ended), eBay account, and marketplace
3. THE System SHALL support bulk end operations for selected listings
4. THE System SHALL support bulk relist operations for ended listings
5. WHEN a user performs a bulk action, THE System SHALL update the Listings Sheet with new status values

### Requirement 13: Security and Token Management

**User Story:** As a system administrator, I want secure storage and handling of authentication credentials, so that sensitive data is protected from unauthorized access.

#### Acceptance Criteria

1. THE System SHALL store eBay refresh tokens in a secrets manager with encryption at rest
2. THE System SHALL store Google service account keys in a secrets manager
3. THE Auth Proxy SHALL issue signed short-lived access tokens to the frontend
4. THE System SHALL enforce CORS restrictions to allow requests only from the application domain
5. THE System SHALL encrypt refresh tokens per account before storage
