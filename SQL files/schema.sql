-- ============================================================================
-- Stock Portfolio Management System - Database Schema
-- ============================================================================

-- Drop and create database
DROP DATABASE IF EXISTS stock_portfolio_db;
CREATE DATABASE stock_portfolio_db;
USE stock_portfolio_db;

-- Set proper character encoding
ALTER DATABASE stock_portfolio_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE DEFINITIONS
-- ============================================================================

-- ----------------------------------------------------------------------------
-- USER Table
-- ----------------------------------------------------------------------------
-- Stores user authentication and basic profile information
-- Each user starts with a $100 bonus balance in their trading account
-- ----------------------------------------------------------------------------
CREATE TABLE USER (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- ACCOUNT Table
-- ----------------------------------------------------------------------------
-- 1:1 relationship with USER
-- Manages trading account with cash balance
-- Each account gets $100 initial balance upon registration
-- ----------------------------------------------------------------------------
CREATE TABLE ACCOUNT (
    user_id INT PRIMARY KEY,
    account_number VARCHAR(20) UNIQUE NOT NULL,
    cash_balance DECIMAL(15, 2) DEFAULT 100.00 NOT NULL,
    account_type VARCHAR(20) DEFAULT 'STANDARD',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES USER(user_id) ON DELETE CASCADE,
    CHECK (cash_balance >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- COMPANIES_STOCKS Table
-- ----------------------------------------------------------------------------
-- Stores 100 major companies with real-time stock data
-- Prices updated every 3 minutes via Yahoo Finance API
-- ----------------------------------------------------------------------------
CREATE TABLE COMPANIES_STOCKS (
    company_id INT PRIMARY KEY AUTO_INCREMENT,
    ticker_symbol VARCHAR(10) UNIQUE NOT NULL,
    company_name VARCHAR(200) NOT NULL,
    sector_name VARCHAR(100),
    current_price DECIMAL(10, 2) NOT NULL,
    market_cap DECIMAL(20, 2),
    last_price_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_ticker (ticker_symbol),
    INDEX idx_sector (sector_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- PORTFOLIO_HOLDINGS Table
-- ----------------------------------------------------------------------------
-- Composite Primary Key: (user_id, company_id)
-- Each user can hold a specific company stock only once
-- Stores quantity owned and average purchase price for profit/loss calculation
-- ----------------------------------------------------------------------------
CREATE TABLE PORTFOLIO_HOLDINGS (
    user_id INT NOT NULL,
    company_id INT NOT NULL,
    qty_stocks_owned INT NOT NULL CHECK (qty_stocks_owned > 0),
    avg_buy_price DECIMAL(10, 2) NOT NULL,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, company_id),
    FOREIGN KEY (user_id) REFERENCES USER(user_id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES COMPANIES_STOCKS(company_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_company_id (company_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- TRANSACTIONS Table
-- ----------------------------------------------------------------------------
-- Immutable audit trail of all buy/sell trades
-- Uses surrogate key to allow multiple transactions for same user-company pair
-- ----------------------------------------------------------------------------
CREATE TABLE TRANSACTIONS (
    transact_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    company_id INT NOT NULL,
    no_of_shares INT NOT NULL CHECK (no_of_shares > 0),
    price_per_share DECIMAL(10, 2) NOT NULL,
    total_amt DECIMAL(15, 2) NOT NULL,
    type ENUM('BUY', 'SELL') NOT NULL,
    transact_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES USER(user_id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES COMPANIES_STOCKS(company_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_company_id (company_id),
    INDEX idx_type (type),
    INDEX idx_date (transact_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- DIVIDENDS Table
-- ----------------------------------------------------------------------------
-- Auto-generated dividend payments (demo feature)
-- Generated every 2-3 minutes for demonstration purposes
-- Trigger automatically credits account balance
-- ----------------------------------------------------------------------------
CREATE TABLE DIVIDENDS (
    dividend_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    company_id INT NOT NULL,
    shares_owned INT NOT NULL,
    dividend_per_share DECIMAL(10, 4) NOT NULL,
    total_dividend_amt DECIMAL(15, 2) NOT NULL,
    received_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES USER(user_id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES COMPANIES_STOCKS(company_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_company_id (company_id),
    INDEX idx_received_date (received_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- WATCHLIST Table
-- ----------------------------------------------------------------------------
-- Composite Primary Key: (user_id, company_id)
-- Each user can watch a specific company only once
-- Stores target prices and notes for stocks of interest
-- ----------------------------------------------------------------------------
CREATE TABLE WATCHLIST (
    user_id INT NOT NULL,
    company_id INT NOT NULL,
    target_price DECIMAL(10, 2),
    notes TEXT,
    added_to_watchlist TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, company_id),
    FOREIGN KEY (user_id) REFERENCES USER(user_id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES COMPANIES_STOCKS(company_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_company_id (company_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- USER_ACTIVITY_LOG Table (8th table)
-- ----------------------------------------------------------------------------
-- Audit trail of all user activities in the system
-- Auto-populated by application code and triggers
-- Provides security auditing and user behavior tracking
-- ----------------------------------------------------------------------------
CREATE TABLE USER_ACTIVITY_LOG (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    activity_type ENUM('REGISTER', 'LOGIN', 'LOGOUT', 'BUY', 'SELL', 
                       'DEPOSIT', 'WITHDRAW', 'DIVIDEND_RECEIVED') NOT NULL,
    activity_description VARCHAR(500),
    activity_amount DECIMAL(15, 2),
    activity_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES USER(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_activity_type (activity_type),
    INDEX idx_timestamp (activity_timestamp),
    INDEX idx_type_user (activity_type, user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- STORED PROCEDURES
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Procedure: register_user
-- Description: Registers new user with $100 initial account balance
-- Parameters: username, password (hashed), full_name
-- Returns: user_id, account_number, success message
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE PROCEDURE register_user(
    IN p_username VARCHAR(50),
    IN p_password VARCHAR(255),
    IN p_full_name VARCHAR(100)
)
BEGIN
    DECLARE v_user_id INT;
    DECLARE v_account_number VARCHAR(20);
    
    -- Insert user
    INSERT INTO USER (username, password, full_name)
    VALUES (p_username, p_password, p_full_name);
    
    SET v_user_id = LAST_INSERT_ID();
    
    -- Generate account number (format: ACC + user_id padded to 10 digits)
    SET v_account_number = CONCAT('ACC', LPAD(v_user_id, 10, '0'));
    
    -- Create account with $100 initial balance
    INSERT INTO ACCOUNT (user_id, account_number, cash_balance)
    VALUES (v_user_id, v_account_number, 100.00);
    
    SELECT v_user_id as user_id, v_account_number as account_number, 
           'User registered successfully with $100 initial balance' as message;
END //
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: deposit_cash
-- Description: Deposits cash into user's account
-- Parameters: user_id, amount
-- Returns: updated cash_balance, success message
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE PROCEDURE deposit_cash(
    IN p_user_id INT,
    IN p_amount DECIMAL(15, 2)
)
BEGIN
    IF p_amount <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Deposit amount must be positive';
    END IF;
    
    UPDATE ACCOUNT
    SET cash_balance = cash_balance + p_amount
    WHERE user_id = p_user_id;
    
    SELECT cash_balance, 'Deposit successful' as message
    FROM ACCOUNT
    WHERE user_id = p_user_id;
END //
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: withdraw_cash
-- Description: Withdraws cash from user's account (with validation)
-- Parameters: user_id, amount
-- Returns: updated cash_balance, success message
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE PROCEDURE withdraw_cash(
    IN p_user_id INT,
    IN p_amount DECIMAL(15, 2)
)
BEGIN
    DECLARE v_current_balance DECIMAL(15, 2);
    
    SELECT cash_balance INTO v_current_balance
    FROM ACCOUNT
    WHERE user_id = p_user_id;
    
    IF p_amount <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Withdrawal amount must be positive';
    END IF;
    
    IF v_current_balance < p_amount THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Insufficient funds';
    END IF;
    
    UPDATE ACCOUNT
    SET cash_balance = cash_balance - p_amount
    WHERE user_id = p_user_id;
    
    SELECT cash_balance, 'Withdrawal successful' as message
    FROM ACCOUNT
    WHERE user_id = p_user_id;
END //
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: buy_stock
-- Description: Buys stock with validation and transaction recording
--              Updates or creates portfolio holding
-- Parameters: user_id, company_id, quantity
-- Returns: success message, amount paid
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE PROCEDURE buy_stock(
    IN p_user_id INT,
    IN p_company_id INT,
    IN p_quantity INT
)
BEGIN
    DECLARE v_current_price DECIMAL(10, 2);
    DECLARE v_total_cost DECIMAL(15, 2);
    DECLARE v_cash_balance DECIMAL(15, 2);
    DECLARE v_existing_qty INT DEFAULT 0;
    DECLARE v_existing_avg_price DECIMAL(10, 2) DEFAULT 0;
    DECLARE v_new_avg_price DECIMAL(10, 2);
    
    -- Get current stock price
    SELECT current_price INTO v_current_price
    FROM COMPANIES_STOCKS
    WHERE company_id = p_company_id;
    
    -- Calculate total cost
    SET v_total_cost = p_quantity * v_current_price;
    
    -- Check cash balance
    SELECT cash_balance INTO v_cash_balance
    FROM ACCOUNT
    WHERE user_id = p_user_id;
    
    IF v_cash_balance < v_total_cost THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Insufficient funds to buy stock';
    END IF;
    
    -- Check if user already owns this stock
    SELECT qty_stocks_owned, avg_buy_price INTO v_existing_qty, v_existing_avg_price
    FROM PORTFOLIO_HOLDINGS
    WHERE user_id = p_user_id AND company_id = p_company_id;
    
    -- Calculate new average price
    IF v_existing_qty > 0 THEN
        SET v_new_avg_price = ((v_existing_qty * v_existing_avg_price) + (p_quantity * v_current_price)) 
                              / (v_existing_qty + p_quantity);
        
        -- Update existing holding
        UPDATE PORTFOLIO_HOLDINGS
        SET qty_stocks_owned = qty_stocks_owned + p_quantity,
            avg_buy_price = v_new_avg_price
        WHERE user_id = p_user_id AND company_id = p_company_id;
    ELSE
        -- Create new holding
        INSERT INTO PORTFOLIO_HOLDINGS (user_id, company_id, qty_stocks_owned, avg_buy_price)
        VALUES (p_user_id, p_company_id, p_quantity, v_current_price);
    END IF;
    
    -- Deduct cash from account
    UPDATE ACCOUNT
    SET cash_balance = cash_balance - v_total_cost
    WHERE user_id = p_user_id;
    
    -- Record transaction
    INSERT INTO TRANSACTIONS (user_id, company_id, no_of_shares, price_per_share, total_amt, type)
    VALUES (p_user_id, p_company_id, p_quantity, v_current_price, v_total_cost, 'BUY');
    
    SELECT 'Stock purchased successfully' as message, v_total_cost as amount_paid;
END //
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: sell_stock
-- Description: Sells stock with validation and transaction recording
--              Updates or removes portfolio holding
-- Parameters: user_id, company_id, quantity
-- Returns: success message, amount received
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE PROCEDURE sell_stock(
    IN p_user_id INT,
    IN p_company_id INT,
    IN p_quantity INT
)
BEGIN
    DECLARE v_current_price DECIMAL(10, 2);
    DECLARE v_total_amount DECIMAL(15, 2);
    DECLARE v_owned_qty INT;
    
    -- Check owned quantity
    SELECT qty_stocks_owned INTO v_owned_qty
    FROM PORTFOLIO_HOLDINGS
    WHERE user_id = p_user_id AND company_id = p_company_id;
    
    IF v_owned_qty IS NULL OR v_owned_qty < p_quantity THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Insufficient shares to sell';
    END IF;
    
    -- Get current stock price
    SELECT current_price INTO v_current_price
    FROM COMPANIES_STOCKS
    WHERE company_id = p_company_id;
    
    -- Calculate total amount
    SET v_total_amount = p_quantity * v_current_price;
    
    -- Update or delete holding
    IF v_owned_qty = p_quantity THEN
        -- Selling all shares, delete the holding
        DELETE FROM PORTFOLIO_HOLDINGS
        WHERE user_id = p_user_id AND company_id = p_company_id;
    ELSE
        -- Reduce quantity
        UPDATE PORTFOLIO_HOLDINGS
        SET qty_stocks_owned = qty_stocks_owned - p_quantity
        WHERE user_id = p_user_id AND company_id = p_company_id;
    END IF;
    
    -- Credit cash to account
    UPDATE ACCOUNT
    SET cash_balance = cash_balance + v_total_amount
    WHERE user_id = p_user_id;
    
    -- Record transaction
    INSERT INTO TRANSACTIONS (user_id, company_id, no_of_shares, price_per_share, total_amt, type)
    VALUES (p_user_id, p_company_id, p_quantity, v_current_price, v_total_amount, 'SELL');
    
    SELECT 'Stock sold successfully' as message, v_total_amount as amount_received;
END //
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: view_portfolio
-- Description: Displays user's complete portfolio with profit/loss
-- Parameters: user_id
-- Returns: Portfolio holdings with current prices and P&L
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE PROCEDURE view_portfolio(IN p_user_id INT)
BEGIN
    SELECT 
        c.ticker_symbol,
        c.company_name,
        c.sector_name,
        ph.qty_stocks_owned,
        ph.avg_buy_price,
        c.current_price,
        (ph.qty_stocks_owned * c.current_price) as current_value,
        (ph.qty_stocks_owned * ph.avg_buy_price) as total_invested,
        ((c.current_price - ph.avg_buy_price) * ph.qty_stocks_owned) as profit_loss,
        (((c.current_price - ph.avg_buy_price) / ph.avg_buy_price) * 100) as profit_loss_pct
    FROM PORTFOLIO_HOLDINGS ph
    JOIN COMPANIES_STOCKS c ON ph.company_id = c.company_id
    WHERE ph.user_id = p_user_id
    ORDER BY c.ticker_symbol;
END //
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: view_sector_analysis
-- Description: Shows portfolio breakdown by sector with allocation percentages
-- Parameters: user_id
-- Returns: Sector-wise portfolio analysis
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE PROCEDURE view_sector_analysis(IN p_user_id INT)
BEGIN
    SELECT 
        c.sector_name,
        COUNT(DISTINCT c.company_id) as num_stocks,
        SUM(ph.qty_stocks_owned * c.current_price) as sector_value,
        SUM(ph.qty_stocks_owned * ph.avg_buy_price) as sector_invested,
        (SUM(ph.qty_stocks_owned * c.current_price) - SUM(ph.qty_stocks_owned * ph.avg_buy_price)) as sector_profit_loss,
        (SUM(ph.qty_stocks_owned * c.current_price) / 
         (SELECT SUM(qty_stocks_owned * current_price) 
          FROM PORTFOLIO_HOLDINGS ph2 
          JOIN COMPANIES_STOCKS c2 ON ph2.company_id = c2.company_id 
          WHERE ph2.user_id = p_user_id) * 100) as allocation_percentage
    FROM PORTFOLIO_HOLDINGS ph
    JOIN COMPANIES_STOCKS c ON ph.company_id = c.company_id
    WHERE ph.user_id = p_user_id
    GROUP BY c.sector_name
    ORDER BY sector_value DESC;
END //
DELIMITER ;

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Trigger: after_dividend_insert
-- Description: Automatically credits dividend payments to account balance
-- Fires: AFTER INSERT on DIVIDENDS table
-- ----------------------------------------------------------------------------
DELIMITER //
CREATE TRIGGER after_dividend_insert
AFTER INSERT ON DIVIDENDS
FOR EACH ROW
BEGIN
    UPDATE ACCOUNT
    SET cash_balance = cash_balance + NEW.total_dividend_amt
    WHERE user_id = NEW.user_id;
END //
DELIMITER ;

-- ============================================================================
-- VIEWS
-- ============================================================================

-- ----------------------------------------------------------------------------
-- View: portfolio_view
-- Description: Complete portfolio view with current prices and P&L
-- ----------------------------------------------------------------------------
CREATE VIEW portfolio_view AS
SELECT 
    u.user_id,
    u.username,
    c.company_id,
    c.ticker_symbol,
    c.company_name,
    c.sector_name,
    ph.qty_stocks_owned,
    ph.avg_buy_price,
    c.current_price,
    (ph.qty_stocks_owned * c.current_price) as current_value,
    (ph.qty_stocks_owned * ph.avg_buy_price) as total_invested,
    ((c.current_price - ph.avg_buy_price) * ph.qty_stocks_owned) as unrealized_profit_loss,
    (((c.current_price - ph.avg_buy_price) / ph.avg_buy_price) * 100) as profit_loss_percentage
FROM USER u
JOIN PORTFOLIO_HOLDINGS ph ON u.user_id = ph.user_id
JOIN COMPANIES_STOCKS c ON ph.company_id = c.company_id;

-- ----------------------------------------------------------------------------
-- View: transaction_history_view
-- Description: Complete transaction history with user and stock details
-- ----------------------------------------------------------------------------
CREATE VIEW transaction_history_view AS
SELECT 
    t.transact_id,
    u.user_id,
    u.username,
    c.company_id,
    c.ticker_symbol,
    c.company_name,
    t.type,
    t.no_of_shares,
    t.price_per_share,
    t.total_amt,
    t.transact_date
FROM TRANSACTIONS t
JOIN USER u ON t.user_id = u.user_id
JOIN COMPANIES_STOCKS c ON t.company_id = c.company_id
ORDER BY t.transact_date DESC;

-- ----------------------------------------------------------------------------
-- View: watchlist_view
-- Description: Watchlist with current prices and target status
-- ----------------------------------------------------------------------------
CREATE VIEW watchlist_view AS
SELECT 
    u.user_id,
    u.username,
    c.company_id,
    c.ticker_symbol,
    c.company_name,
    c.sector_name,
    w.target_price,
    c.current_price,
    (c.current_price - w.target_price) as price_difference,
    CASE 
        WHEN c.current_price <= w.target_price THEN 'TARGET REACHED'
        ELSE 'WAITING'
    END as status,
    w.notes,
    w.added_to_watchlist
FROM WATCHLIST w
JOIN USER u ON w.user_id = u.user_id
JOIN COMPANIES_STOCKS c ON w.company_id = c.company_id;

-- ----------------------------------------------------------------------------
-- View: dividend_history_view
-- Description: Complete dividend payment history
-- ----------------------------------------------------------------------------
CREATE VIEW dividend_history_view AS
SELECT 
    d.dividend_id,
    u.user_id,
    u.username,
    c.company_id,
    c.ticker_symbol,
    c.company_name,
    d.shares_owned,
    d.dividend_per_share,
    d.total_dividend_amt,
    d.received_date
FROM DIVIDENDS d
JOIN USER u ON d.user_id = u.user_id
JOIN COMPANIES_STOCKS c ON d.company_id = c.company_id
ORDER BY d.received_date DESC;

-- ============================================================================
-- COMPLETION MESSAGE
-- ============================================================================

SELECT 'Database schema created successfully!' as Status,
       'Tables: 8 | Procedures: 12' as Summary;