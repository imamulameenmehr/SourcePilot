# Implementation Plan

- [x] 1. Set up project structure and configuration




  - [x] 1.1 Create Next.js 14 frontend project


    - Initialize Next.js 14 project with App Router and TypeScript
    - Configure TailwindCSS and install UI dependencies
    - Set up project folder structure (app, components, lib, types)
    - Create base layout and navigation components
    - Configure environment variables (.env.local template)
    - _Requirements: 1.1, 6.4_
  


  - [x] 1.2 Create FastAPI Auth Proxy project

    - Initialize FastAPI project with Poetry or pip
    - Set up project structure (routers, models, services, utils)
    - Configure CORS middleware
    - Create requirements.txt or pyproject.toml
    - Set up environment variables template (.env.example)


    - _Requirements: 1.1, 1.3, 13.1_
  
  - [x] 1.3 Create Python Sourcing Bot project

    - Initialize Python project with required dependencies
    - Install Playwright and stealth plugins
    - Set up project structure (scrapers, workers, utils)

    - Configure logging and error handling
    - Create requirements.txt with all dependencies
    - _Requirements: 7.1, 8.1, 10.1_
  
  - [x] 1.4 Configure secrets management structure

    - Set up Google Cloud Secret Manager or AWS Secrets Manager
    - Create secret naming conventions for environments
    - Document secret structure for eBay tokens and service accounts
    - Create helper scripts for secret rotation
    - _Requirements: 1.3, 13.1, 13.2_

- [ ] 2. Implement Auth Proxy OAuth flow
  - [ ] 2.1 Create FastAPI endpoints for OAuth initiation and callback
    - Implement POST /oauth/start endpoint that generates eBay authorization URL
    - Implement GET /oauth/callback endpoint that exchanges code for tokens
    - Add state parameter validation for CSRF protection
    - _Requirements: 1.1, 1.2_
  
  - [ ] 2.2 Implement token storage with encryption
    - Create TokenData model with Pydantic
    - Implement AES-256 encryption for refresh tokens
    - Integrate with Google Cloud Secret Manager or AWS Secrets Manager
    - Create helper functions for storing and retrieving encrypted tokens
    - _Requirements: 1.3, 13.1, 13.5_
  
  - [ ] 2.3 Implement token refresh endpoint
    - Create POST /token/refresh endpoint
    - Implement logic to refresh expired access tokens using refresh token
    - Update stored token data with new access token and expiry
    - Add error handling for invalid refresh tokens
    - _Requirements: 1.5_
  
  - [ ] 2.4 Create accounts management endpoint
    - Implement GET /accounts endpoint to list connected accounts
    - Return account ID, name, token validity, and expiration
    - Add token health check logic
    - _Requirements: 1.4_

- [ ] 3. Build frontend OAuth integration
  - [ ] 3.1 Create Auth Proxy client service
    - Implement TypeScript client for Auth Proxy endpoints
    - Add token refresh interceptor for API calls
    - Create React Query hooks for account management
    - _Requirements: 1.1, 1.5_
  
  - [ ] 3.2 Build accounts management UI
    - Create /accounts page with list of connected accounts
    - Add "Connect Account" button that initiates OAuth flow
    - Display token health indicators (valid/expired)
    - Handle OAuth callback and display success/error messages
    - _Requirements: 1.4_

- [ ] 4. Implement eBay Inventory API integration
  - [ ] 4.1 Create eBay API client for Inventory operations
    - Implement createOrReplaceInventoryItem method
    - Implement getInventoryItem method
    - Implement createOffer method
    - Implement publishOffer method
    - Add automatic token refresh on 401 errors
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_
  
  - [ ] 4.2 Build listing creation flow
    - Create /listings/create page with form
    - Implement form validation for required fields
    - Wire up form submission to call createOrReplaceInventoryItem → createOffer → publishOffer
    - Display success message and redirect to listings grid
    - _Requirements: 2.1, 2.2, 2.3, 11.3, 11.4, 11.5_
  
  - [ ] 4.3 Create listings grid view
    - Build /listings page with data grid component
    - Implement search and filter functionality (status, account, marketplace)
    - Fetch listings data using getInventoryItem and getOffers
    - Display listing details (title, price, quantity, status)
    - _Requirements: 12.1, 12.2_

- [ ] 5. Implement eBay Feed API for bulk operations
  - [ ] 5.1 Add Feed API methods to eBay client
    - Implement createFeedTask method for FX_LISTING tasks
    - Implement getFeedTaskStatus method for polling
    - Implement downloadFeedResult method for result reports
    - _Requirements: 3.1, 3.3, 3.4_
  
  - [ ] 5.2 Build bulk operations UI
    - Add bulk selection checkboxes to listings grid
    - Create bulk action buttons (End, Relist)
    - Implement bulk end operation using Feed API
    - Display task status and progress indicator
    - Show result report when task completes
    - _Requirements: 3.2, 3.5, 12.3, 12.4, 12.5_

- [ ] 6. Implement Trading API for messages
  - [ ] 6.1 Add Trading API SOAP client
    - Implement GetMyMessages method with XML request/response parsing
    - Implement AddMemberMessageAAQToPartner method for order messages
    - Implement AddMemberMessageRTQ method for listing questions
    - Handle SOAP envelope construction and parsing
    - _Requirements: 4.1, 4.3, 4.4_
  
  - [ ] 6.2 Build messages inbox UI
    - Create /messages page with message threads list
    - Display sender, subject, timestamp for each message
    - Implement message detail view
    - Create reply interface with text input
    - Add support for attaching EPS-hosted image URLs
    - Wire up reply submission to appropriate Trading API method
    - _Requirements: 4.2, 4.5_

- [ ] 7. Implement Fulfillment API for orders
  - [ ] 7.1 Add Fulfillment API methods to eBay client
    - Implement getOrders method with filter support
    - Implement getOrder method for order details
    - Implement getShippingFulfillment method
    - _Requirements: 5.1, 5.2, 5.3_
  
  - [ ] 7.2 Build orders dashboard UI
    - Create /orders page with orders grid
    - Implement filters (status, date range, account)
    - Display order summary (ID, buyer, total, status)
    - Create order detail view with fulfillment information
    - _Requirements: 5.4, 5.5_

- [ ] 8. Implement Google Sheets integration
  - [ ] 8.1 Create Google Sheets API client
    - Set up service account authentication
    - Implement readProducts method to fetch Products sheet data
    - Implement readListings method to fetch Listings sheet data
    - Implement updateProductRow method for single row updates
    - Implement updateListingRow method
    - Implement appendListing method for new listings
    - _Requirements: 6.1, 6.2, 6.3, 6.4_
  
  - [ ] 8.2 Integrate Sheets with listing creation
    - Update listing creation flow to write to Listings sheet
    - Store offer_id and status in Listings sheet after publish
    - _Requirements: 6.5, 11.2_
  
  - [ ] 8.3 Build sourcing monitor UI
    - Create /sourcing page to display Products sheet data
    - Show availability status and price deltas
    - Highlight products with alerts (unavailable or price exceeded)
    - Add manual bot trigger button
    - _Requirements: 6.1, 9.1, 9.2_

- [ ] 9. Implement Sourcing Bot for Sam's Club
  - [ ] 9.1 Create Playwright scraper for Sam's Club
    - Set up Playwright with stealth plugins
    - Implement navigation to product URL
    - Implement location setting to specified ZIP code
    - Implement pickup availability check at preferred store ID
    - Implement home delivery availability check
    - Implement price scraping
    - Return ScraperResult with availability, price, fulfillment_mode
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_
  
  - [ ] 9.2 Create bot worker for Sam's Club processing
    - Read Products sheet rows filtered by sourcing_platform='samsclub'
    - Loop through each row and call Sam's Club scraper
    - Update Products sheet with current_cost, in_stock, last_checked
    - Collect alerts for unavailable or price-exceeded products
    - _Requirements: 7.5, 9.1, 9.2_

- [ ] 10. Implement Sourcing Bot for Amazon
  - [ ] 10.1 Create Playwright scraper for Amazon
    - Implement navigation to Amazon product URL
    - Implement ship-to ZIP code setting
    - Implement in-stock status check
    - Implement price scraping
    - Return ScraperResult with availability and price
    - _Requirements: 8.1, 8.2, 8.3, 8.4_
  
  - [ ] 10.2 Create bot worker for Amazon processing
    - Read Products sheet rows filtered by sourcing_platform='amazon'
    - Loop through each row and call Amazon scraper
    - Update Products sheet with current_cost, in_stock, last_checked
    - Collect alerts for unavailable or price-exceeded products
    - _Requirements: 8.5, 9.1, 9.2_

- [ ] 11. Implement alert system and email notifications
  - [ ] 11.1 Create alert aggregation logic
    - Compare current_cost with max_cost for each product
    - Add products to alerts list when current_cost > max_cost
    - Add products to alerts list when in_stock = 'N'
    - Calculate price deltas for alert email
    - _Requirements: 9.1, 9.2_
  
  - [ ] 11.2 Implement email service integration
    - Set up SendGrid or Gmail API client
    - Create email template with alerts table
    - Format unavailable products section
    - Format price alerts section with deltas
    - Send email to owner when alerts exist
    - _Requirements: 9.3, 9.4, 9.5_

- [ ] 12. Implement bot scheduling and orchestration
  - [ ] 12.1 Set up APScheduler for bot runs
    - Configure interval trigger with 30-59 minute random jitter
    - Create job that triggers bot workers
    - Implement per-row jitter to spread load
    - _Requirements: 10.1, 10.2_
  
  - [ ] 12.2 Add bot control endpoints to Auth Proxy
    - Implement POST /bot/run endpoint to manually trigger bot
    - Implement GET /bot/status/{job_id} endpoint for status
    - Track job progress and return to frontend
    - _Requirements: 10.1_
  
  - [ ] 12.3 Implement error handling and retry logic
    - Add exponential backoff for failed scraping attempts
    - Implement separate workers per platform
    - Add rate limiting for eBay API calls per account
    - Log errors and track success rates
    - _Requirements: 10.3, 10.4, 10.5_

- [ ] 13. Build AI-assisted listing creation
  - [ ] 13.1 Create AI listing form UI
    - Build form with fields for product description input
    - Add image upload component
    - Add category selection dropdown
    - Implement form that generates listing data
    - _Requirements: 11.1_
  
  - [ ] 13.2 Wire AI form to listing creation flow
    - Connect form submission to Sheets appendListing
    - Trigger createOrReplaceInventoryItem with form data
    - Trigger createOffer with pricing from form
    - Trigger publishOffer to make listing live
    - _Requirements: 11.2, 11.3, 11.4, 11.5_

- [ ] 14. Implement security hardening
  - [ ] 14.1 Add CORS configuration
    - Configure Auth Proxy to only accept requests from application domain
    - Set appropriate CORS headers
    - _Requirements: 13.4_
  
  - [ ] 14.2 Implement rate limiting
    - Add rate limiting middleware to Auth Proxy
    - Track eBay API usage per account
    - Return 429 with Retry-After header when limit exceeded
    - _Requirements: 10.5_
  
  - [ ] 14.3 Add input validation
    - Validate all Auth Proxy endpoint inputs with Pydantic
    - Validate frontend form inputs before submission
    - Sanitize user inputs to prevent XSS
    - _Requirements: 13.3_

- [ ] 15. Set up deployment infrastructure
  - [ ] 15.1 Containerize Auth Proxy
    - Create Dockerfile for FastAPI application
    - Configure environment variables
    - Set up health check endpoint
    - Deploy to Cloud Run or AWS Lambda
    - _Requirements: 13.1, 13.2_
  
  - [ ] 15.2 Containerize Sourcing Bot
    - Create Dockerfile with Playwright dependencies
    - Configure environment variables for Sheets and email
    - Deploy to Cloud Run or EC2
    - Set up Cloud Scheduler or EventBridge cron trigger
    - _Requirements: 10.1_
  
  - [ ] 15.3 Deploy Next.js frontend
    - Configure environment variables for Auth Proxy URL
    - Deploy to Vercel or AWS Amplify
    - Set up CDN for static assets
    - _Requirements: 13.4_

- [ ] 16. Add monitoring and logging
  - [ ] 16.1 Set up application logging
    - Configure structured logging for Auth Proxy
    - Configure logging for Sourcing Bot
    - Send logs to Cloud Logging or CloudWatch
    - _Requirements: 10.3_
  
  - [ ] 16.2 Add error tracking
    - Integrate Sentry for frontend error tracking
    - Integrate Sentry for backend error tracking
    - Configure alerts for critical errors
    - _Requirements: 10.3_
  
  - [ ] 16.3 Set up monitoring dashboards

    - Create dashboard for bot success rates
    - Create dashboard for eBay API rate limit usage
    - Set up uptime monitoring for Auth Proxy
    - _Requirements: 10.5_
