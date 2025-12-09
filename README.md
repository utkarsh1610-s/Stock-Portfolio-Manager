# Stock Portfolio Management System

A full-stack stock portfolio management application with real-time market data integration, featuring a MySQL database backend, Flask REST API, and modern React frontend.

## Project Overview

Author: Utkarsh Saraogi

This comprehensive system enables users to manage investment portfolios through both a command-line interface and a modern web application. The project demonstrates advanced database design, backend API development, real-time data processing, and contemporary frontend development practices.

## Core Features

### Multi-User Portfolio Management
- Secure authentication with bcrypt password hashing
- Individual trading accounts with $100 initial balance
- Real-time portfolio tracking with profit/loss calculations
- Sector allocation analysis and diversification metrics
- Top and bottom performers ranking

### Stock Trading System
- Buy and sell operations for 45 major companies across 6 sectors
- ACID-compliant transactions using MySQL stored procedures
- Real-time stock prices from Finnhub API
- Automatic price updates every 2 minutes via background service
- Balance validation and trade confirmation workflows

### Account Operations
- Deposit and withdraw cash with validation
- Transaction history tracking (immutable audit trail)
- Automatic dividend generation every 2.5 minutes
- Complete activity logging for security auditing

### Watchlist Monitoring
- Track stocks of interest with target price alerts
- Add notes and investment thesis for each watched stock
- Visual indicators when target prices are reached

### Analytics and Reporting
- Interactive dashboard with real-time statistics
- Portfolio performance charts and visualizations
- Sector allocation pie charts
- Transaction and dividend history views
- Trading summary statistics

## Technical Architecture

### Database Layer
- MySQL 8.0 with InnoDB engine
- 8 normalized tables in 3rd Normal Form
- 13 stored procedures for business logic
- 4 views for complex queries
- 1 trigger for automatic dividend crediting
- Composite primary keys for state tables
- Surrogate keys for event tables
- Full foreign key constraints with ON DELETE CASCADE

### Backend - CLI Application
- Python 3.8+ with PyMySQL connector
- Modular architecture with 14 Python modules
- Background services using daemon threads
- Real-time API integration with Finnhub
- Comprehensive error handling with try-catch blocks
- Input validation and user-friendly prompts

### Backend - Web API
- Flask REST API with CORS support
- RESTful endpoints for all CRUD operations
- JSON request/response handling
- Integrated background services (price updater, dividend generator)
- Comprehensive request/response logging
- Error handling with appropriate HTTP status codes

### Frontend - Web Application
- React 18 with functional components and hooks
- Material-UI (MUI) component library
- Recharts for data visualization
- React Router for navigation
- Notistack for toast notifications
- Dark theme with custom color palette
- Responsive design for mobile and desktop
- Real-time balance updates every 5 seconds

## Technology Stack

### Database
- MySQL 8.0
- MySQL Workbench 8.0

### Backend
- Python 3.8+
- Flask 3.0.0
- PyMySQL 1.0.2
- bcrypt 4.0.1
- finnhub-python 2.4.19

### Frontend
- React 18
- Material-UI (MUI)
- Recharts
- Axios
- React Router DOM
- Notistack

### External APIs
- Finnhub.io Stock Data API (60 calls/minute free tier)

## Installation Guide

### Prerequisites

1. MySQL Server 8.0 or higher (ensure service is running)
2. Python 3.8 or higher
3. Node.js 14+ and npm (for web frontend)
4. pip package manager

### Database Setup

Step 1: Create the database

```bash
mysql -u root -p < SQL\ files/FULL_SQL_DUMP.sql
```

This creates:
- 8 tables with all constraints
- 13 stored procedures
- 4 views
- 1 trigger
- 15 sample companies for immediate testing

Step 2: Load demo users (optional)

```bash
mysql -u root -p < SQL\ files/Sample_users.sql
```

Creates two demo accounts:
- Username: utkarsh
- Username: tim

Step 3: Configure database credentials

Edit `Python code/config.py`:

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YourPassword',
    'database': 'stock_portfolio_db',
    'charset': 'utf8mb4',
}

FINNHUB_API_KEY = 'your_api_key_here'
```

Get your free Finnhub API key from: https://finnhub.io/register

Step 4: Initialize stock data

```bash
cd Python\ code
python3 initialize_companies.py
```

This fetches real-time data for all 45 companies (takes 2-3 minutes).

### CLI Application Setup

Step 1: Install Python dependencies

```bash
cd Python\ code
pip3 install bcrypt pymysql finnhub-python
```

Step 2: Run the application

```bash
python3 main.py
```

Step 3: Register a new account
- Select option 2 (Register New Account)
- Receive $100 initial balance
- Start trading!

### Web Application Setup

Step 1: Install backend dependencies

```bash
cd frontend/backend
pip3 install -r requirements.txt
```

Step 2: Install frontend dependencies

```bash
cd frontend/client
npm install
```

Step 3: Start the backend (Flask API)

```bash
cd frontend/backend
python3 app.py
```

Backend starts on http://localhost:5001 with background services enabled.

Step 4: Start the frontend (React)

Open a NEW terminal:

```bash
cd frontend/client
npm start
```

Frontend opens automatically at http://localhost:3000

Step 5: Access the web application
- Browser opens to login page
- Register a new account or login with demo credentials
- Start trading through the modern web interface

## Database Schema

### Tables (8)

1. USER - User authentication and profile information
2. ACCOUNT - Trading account with cash balance (1:1 with USER)
3. COMPANIES_STOCKS - 45 tracked stocks with real-time prices
4. PORTFOLIO_HOLDINGS - User stock positions (composite PK: user_id, company_id)
5. TRANSACTIONS - Immutable trade history (surrogate PK)
6. DIVIDENDS - Dividend payment records
7. WATCHLIST - Monitored stocks with target prices (composite PK: user_id, company_id)
8. USER_ACTIVITY_LOG - Complete activity audit trail

### Stored Procedures (13)

- register_user - Create new user with account
- deposit_cash - Add funds with validation
- withdraw_cash - Remove funds with balance check
- buy_stock - Purchase stock with ACID compliance
- sell_stock - Sell stock with position management
- view_portfolio - Complete portfolio with P/L
- view_sector_analysis - Sector breakdown with allocation percentages
- get_user_transactions - Transaction history with optional limit
- get_user_dividends - Dividend history with optional limit
- get_user_watchlist - Watchlist with target status
- get_user_activity_log - Activity audit trail
- add_to_watchlist - Add stock to monitoring
- remove_from_watchlist - Remove stock from monitoring

### Views (4)

- portfolio_view - Complete portfolio with current prices and P/L
- transaction_history_view - Transaction details with user and stock info
- watchlist_view - Watchlist with target price status
- dividend_history_view - Dividend payments with stock details

### Triggers (1)

- after_dividend_insert - Automatically credits dividend payments to account balance

## Application Architecture

### CLI Application (21 Operations)

Portfolio Operations (1-3):
- View complete portfolio with profit/loss
- Sector allocation analysis
- Top/bottom performers ranking

Trading Operations (4-7):
- Buy stock with balance validation
- Sell stock (full or partial positions)
- Browse all 45 available stocks
- Search stocks by symbol or name

Account Operations (8-10):
- View account summary with total value
- Deposit cash using stored procedure
- Withdraw cash with validation

Watchlist Operations (11-13):
- View watchlist with target status
- Add stocks with target prices
- Remove stocks from watchlist

History Operations (14-18):
- View transaction history (all or recent)
- View dividend payment history
- Display trading summary statistics
- Show complete activity log
- Clear activity log

### Web Application (React Frontend)

Pages:
- Login/Register - Authentication with form validation
- Dashboard - Portfolio overview with interactive charts
- Trading - Stock cards with buy/sell dialogs
- Portfolio - Holdings table with sector pie chart
- Account - Balance management with transaction history

Components:
- Sidebar - Collapsible navigation with user info
- Navbar - Top bar with live balance display
- Toast Notifications - Success/error messages with auto-dismiss
- Interactive Dialogs - Confirmation modals for all transactions
- Real-time Charts - Portfolio performance and sector allocation

### REST API Endpoints

Authentication:
- POST /api/auth/login - User login
- POST /api/auth/register - User registration

Portfolio:
- GET /api/portfolio/:userId - Get user portfolio
- GET /api/portfolio/summary/:userId - Get portfolio summary

Trading:
- GET /api/stocks - Get all available stocks
- GET /api/stocks/search?q=query - Search stocks
- POST /api/trading/buy - Buy stock
- POST /api/trading/sell - Sell stock

Account:
- GET /api/account/:userId - Get account details
- POST /api/account/deposit - Deposit cash
- POST /api/account/withdraw - Withdraw cash

History:
- GET /api/transactions/:userId - Get transaction history
- GET /api/dividends/:userId - Get dividend history

Watchlist:
- GET /api/watchlist/:userId - Get watchlist
- POST /api/watchlist/add - Add to watchlist
- POST /api/watchlist/remove - Remove from watchlist

## Background Services

### Price Updater
- Runs every 2 minutes (120 seconds)
- Fetches current prices for all 45 stocks from Finnhub API
- Updates COMPANIES_STOCKS table with latest prices
- Respects API rate limits (1.5s delay between calls)
- Automatic retry logic for failed requests

### Dividend Generator
- Runs every 2.5 minutes (150 seconds)
- Generates dividend payments for all portfolio holdings
- Variable dividend rates per stock (80-120% of base rate)
- Automatic account balance crediting via trigger
- Demo feature for realistic portfolio simulation

## User Workflows

### Workflow 1: New User Registration to First Trade
1. Launch application (CLI: python3 main.py OR Web: http://localhost:3000)
2. Register new account with username and password
3. Receive $100 initial balance automatically
4. Deposit additional funds if needed
5. Browse or search available stocks
6. Execute buy order creating portfolio position
7. View portfolio to see holdings and P/L

### Workflow 2: Watchlist-Driven Trading
1. Search for stock of interest
2. Add to watchlist with target price and notes
3. Monitor watchlist for price movements
4. Receive visual indicator when target price reached
5. Execute trade based on watchlist alert
6. Remove from watchlist after position taken

### Workflow 3: Portfolio Analysis
1. View complete portfolio with current positions
2. Analyze sector diversification percentages
3. Identify top and bottom performing holdings
4. Review complete transaction history
5. Check dividend income received
6. Make informed decisions to adjust positions

## Design Decisions and Insights

### Database Design

Normalization:
- All tables normalized to 3rd Normal Form
- No unnecessary data redundancy
- Composite primary keys for state tables (PORTFOLIO_HOLDINGS, WATCHLIST)
- Surrogate keys for event tables (TRANSACTIONS, DIVIDENDS)

ACID Transaction Management:
- Stored procedures ensure atomic operations
- Explicit transaction control (BEGIN/COMMIT/ROLLBACK)
- Critical for financial data integrity
- All-or-nothing execution for multi-step operations

Data Type Consistency:
- MySQL DECIMAL(10,2) for precise financial calculations
- Consistent float conversion at application layer
- Prevents arithmetic errors from mixed numeric types

### Backend Architecture

Threading for Background Services:
- Daemon threads for price updater and dividend generator
- Non-blocking execution alongside main application
- Automatic cleanup when main process terminates
- Proper error handling and retry logic

API Integration:
- Finnhub API rate limiting respected (60 calls/minute)
- 1.5-second delays between sequential calls
- Graceful degradation when API is unavailable
- Real-time data during market hours (9:30 AM - 4:00 PM ET)

Modularity:
- Separation of concerns across 14 Python modules
- Reusable database utility layer
- Business logic encapsulated in stored procedures
- Clean separation between CLI and web backends

### Frontend Architecture

Component-Based Design:
- Reusable React components for consistent UI
- Custom hooks for data fetching
- Centralized API service layer
- Protected routes for authenticated access

State Management:
- React hooks (useState, useEffect) for local state
- LocalStorage for session persistence
- Real-time polling for balance updates
- Optimistic UI updates with error rollback

User Experience:
- Toast notifications for all actions (success/failure)
- Auto-closing dialogs after successful operations
- Loading states and error boundaries
- Responsive design for all screen sizes

## Technical Specifications

### Database Schema Highlights

Tables: 8 (exceeds 6-table minimum for individual project)
Foreign Keys: 10+ relationships with ON DELETE CASCADE
Constraints: NOT NULL, UNIQUE, CHECK, DEFAULT, AUTO_INCREMENT
Indexes: Strategic indexing on frequently queried columns

### Application Metrics

Lines of Code:
- Python (CLI): ~2,000 lines across 14 modules
- Python (Flask API): ~400 lines
- JavaScript (React): ~1,500 lines across 7 components
- SQL: ~800 lines (schema, procedures, views, triggers)

CRUD Operations:
- CREATE: User registration, buy stock, add to watchlist, transaction logging
- READ: Portfolio view, transaction history, stock search, dividend history
- UPDATE: Sell stock (quantity adjustment), deposit/withdraw cash, price updates
- DELETE: Remove from watchlist, sell all shares, clear activity log

### Performance Characteristics

Database:
- InnoDB storage engine for ACID compliance
- Transaction isolation for concurrent users
- Indexed queries for sub-second response times

API:
- RESTful design with appropriate HTTP status codes
- JSON serialization with Decimal-to-float conversion
- CORS enabled for cross-origin requests
- Request/response logging for debugging

Frontend:
- Component lazy loading for faster initial render
- Memoized calculations to prevent unnecessary re-renders
- Debounced search input for better performance
- Optimized chart rendering with Recharts

## Known Limitations and Constraints

### Market Hours
- Finnhub API returns static prices when market is closed
- Price updates during off-hours show no change
- Realistic simulation only during market hours (9:30 AM - 4:00 PM ET)
- Weekend trading shows previous Friday's closing prices

### Dividend Generation
- Dividends generated every 2.5 minutes for demonstration
- Real-world: quarterly payments with ex-dividend dates
- Variability (80-120% of base rate) adds realism
- Clearly marked as demonstration feature

### API Rate Limits
- Finnhub free tier: 60 API calls per minute
- Current implementation: 1.5-second delays between calls
- Cannot scale to 100+ stocks without paid tier
- Initialization of 45 stocks takes approximately 68 seconds

### Browser Compatibility
- Optimized for modern browsers (Chrome, Firefox, Safari, Edge)
- Requires JavaScript enabled
- LocalStorage required for session persistence
- Minimum screen width: 320px (mobile devices)

## File Structure

```
SaraogiU_Final_Project/
├── Python code/
│   ├── main.py - CLI application entry point
│   ├── db_utils.py - Database abstraction layer
│   ├── auth.py - Authentication logic
│   ├── trading.py - Buy/sell operations
│   ├── portfolio_manager.py - Portfolio views
│   ├── account_manager.py - Account operations
│   ├── watchlist_manager.py - Watchlist CRUD
│   ├── transaction_history.py - History views
│   ├── price_updater.py - Background price service
│   ├── dividend_generator.py - Background dividend service
│   ├── initialize_companies.py - Stock data initialization
│   ├── config.py - Configuration settings
│   └── [utility scripts]
├── SQL files/
│   ├── FULL_SQL_DUMP.sql - Complete database dump
│   ├── schema.sql - Table definitions only
│   ├── procedures.sql - Stored procedures
│   ├── Companies.sql - 45 company records
│   └── Sample_users.sql - Demo user accounts
├── frontend/
│   ├── backend/
│   │   ├── app.py - Flask REST API
│   └── client/
│       ├── public/
│       ├── src/
│       │   ├── components/
│       │   │   ├── Login.js
│       │   │   ├── Dashboard.js
│       │   │   ├── Trading.js
│       │   │   ├── Portfolio.js
│       │   │   ├── Account.js
│       │   │   ├── Sidebar.js
│       │   │   └── Navbar.js
│       │   ├── services/
│       │   │   └── api.js
│       │   ├── App.js
│       │   ├── index.js
│       │   └── index.css
│       └── package.json
└── SQL_stock_system.pdf
```

## Running the Application

### Option 1: CLI Application

```bash
cd "Python code"
python3 main.py
```

Provides text-based interface with 21 menu options across 5 categories.

### Option 2: Web Application

Terminal 1 - Start Flask API with background services:
```bash
cd frontend/backend
python3 app.py
```

Terminal 2 - Start React development server:
```bash
cd frontend/client
npm start
```

Access at http://localhost:3000

## API Documentation

### Authentication Endpoints

POST /api/auth/register
Request: {"username": "string", "password": "string", "full_name": "string"}
Response: {"success": true, "message": "string", "user_id": number}

POST /api/auth/login
Request: {"username": "string", "password": "string"}
Response: {"success": true, "message": "string", "user": {...}}

### Portfolio Endpoints

GET /api/portfolio/:userId
Response: {"success": true, "portfolio": [...]}

GET /api/portfolio/summary/:userId
Response: {"success": true, "summary": {...}, "cash_balance": number, "total_account_value": number}

### Trading Endpoints

GET /api/stocks
Response: {"success": true, "stocks": [...]}

POST /api/trading/buy
Request: {"user_id": number, "company_id": number, "quantity": number}
Response: {"success": true, "message": "string", "amount_paid": number}

POST /api/trading/sell
Request: {"user_id": number, "company_id": number, "quantity": number}
Response: {"success": true, "message": "string", "amount_received": number}

### Account Endpoints

GET /api/account/:userId
Response: {"success": true, "account": {...}}

POST /api/account/deposit
Request: {"user_id": number, "amount": number}
Response: {"success": true, "message": "string", "new_balance": number}

POST /api/account/withdraw
Request: {"user_id": number, "amount": number}
Response: {"success": true, "message": "string", "new_balance": number}

## Data Flow

### User Registration Flow
1. User submits registration form (CLI or Web)
2. Backend validates username format and password strength
3. Password hashed using bcrypt with salt
4. Stored procedure creates USER record
5. Stored procedure creates ACCOUNT record with $100 balance
6. Activity logged in USER_ACTIVITY_LOG
7. Success response returned to frontend

### Stock Trading Flow
1. User selects stock and quantity
2. Frontend validates input and checks available balance
3. API call to /api/trading/buy or /api/trading/sell
4. Flask calls buy_stock or sell_stock stored procedure
5. Procedure validates funds/shares
6. Procedure updates PORTFOLIO_HOLDINGS (or creates new record)
7. Procedure updates ACCOUNT cash_balance
8. Procedure inserts TRANSACTIONS record
9. All operations committed atomically
10. Activity logged
11. Success response with updated balance
12. Frontend refreshes portfolio and balance

### Real-Time Price Update Flow
1. Background thread wakes every 2 minutes
2. Fetches all 45 stock symbols from database
3. Calls Finnhub API for each stock (with 1.5s delays)
4. Updates COMPANIES_STOCKS.current_price
5. Updates COMPANIES_STOCKS.last_price_update timestamp
6. Logs success/failure count
7. Sleeps until next cycle

## Lessons Learned

### Technical Expertise Gained

Database Design:
- Normalized schema design prevents data anomalies
- Composite keys appropriate for state tables
- Surrogate keys better for event/audit tables
- Foreign key constraints critical for referential integrity

Transaction Management:
- Stored procedures essential for multi-step operations
- ACID compliance non-negotiable for financial systems
- Explicit transaction control provides predictability
- Rollback mechanisms prevent partial updates

Type Consistency:
- Mixed numeric types (Decimal, float) cause runtime errors
- Consistent conversion at data layer prevents issues
- Python Decimal objects not JSON-serializable
- Float conversion necessary for API responses

Threading and Concurrency:
- Daemon threads terminate with main process
- Race conditions possible without proper locking
- Error handling critical in background threads
- Retry logic improves reliability

API Integration:
- Rate limiting must be designed into system
- Graceful degradation when external services fail
- Retry with exponential backoff for transient errors
- Market hours affect data availability

### Development Insights

Time Management:
- Database schema design: 10 hours
- Python CLI application: 20 hours
- Flask API development: 8 hours
- React frontend: 12 hours
- API integration and testing: 12 hours
- Documentation: 8 hours
- Total: ~70 hours

What Worked Well:
- Incremental development (schema first, then features)
- Early API integration testing prevented late surprises
- Realistic sample data exposed edge cases early
- Modular code structure enabled parallel development
- Version control with Git prevented code loss

What Could Be Improved:
- Earlier decision on float vs Decimal would save refactoring
- Automated tests would catch bugs faster
- More comprehensive error messages for debugging
- Earlier frontend planning would inform API design
- Performance profiling should start earlier


## Project Statistics

- Development Time: 70 hours over 6 weeks
- Database Tables: 8 (fully normalized to 3NF)
- Stored Procedures: 13
- Views: 4
- Triggers: 1
- Python Modules: 14 (CLI) + 1 (Flask API)
- React Components: 7
- API Endpoints: 15
- Tracked Companies: 45 across 6 sectors
- Lines of Code: ~4,700 total

## Contact

Utkarsh Saraogi
Email: utkarshsaraogi2000@gmail.com
LinkedIn: linkedin.com/in/us1610
GitHub: github.com/utkarsh1610-s

Northeastern University
MS Computer Science, Expected May 2027
Current GPA: 4.0