-- ============================================================================
-- Stock Portfolio Management System - COMPLETE DATABASE DUMP
-- CS 5200 Final Project - Utkarsh Saraogi
-- ============================================================================
-- This file contains everything needed to recreate the database:
-- - Database creation
-- - 8 Tables with constraints
-- - 13 Stored procedures
-- - 4 Views
-- - 1 Trigger
-- - Sample company data (15 companies for immediate testing)
-- ============================================================================

-- Drop and create database
DROP DATABASE IF EXISTS stock_portfolio_db;
CREATE DATABASE stock_portfolio_db;
USE stock_portfolio_db;

-- Set proper character encoding
ALTER DATABASE stock_portfolio_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- ============================================================================
-- TABLE DEFINITIONS (8 Tables)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. USER Table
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
-- 2. ACCOUNT Table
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
-- 3. COMPANIES_STOCKS Table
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
-- 4. PORTFOLIO_HOLDINGS Table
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
-- 5. TRANSACTIONS Table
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
-- 6. DIVIDENDS Table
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
-- 7. WATCHLIST Table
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
-- 8. USER_ACTIVITY_LOG Table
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
-- STORED PROCEDURES (13 Procedures)
-- ============================================================================

DELIMITER //

-- Procedure 1: register_user
CREATE PROCEDURE register_user(
    IN p_username VARCHAR(50),
    IN p_password VARCHAR(255),
    IN p_full_name VARCHAR(100)
)
BEGIN
    DECLARE v_user_id INT;
    DECLARE v_account_number VARCHAR(20);
    
    INSERT INTO USER (username, password, full_name)
    VALUES (p_username, p_password, p_full_name);
    
    SET v_user_id = LAST_INSERT_ID();
    SET v_account_number = CONCAT('ACC', LPAD(v_user_id, 10, '0'));
    
    INSERT INTO ACCOUNT (user_id, account_number, cash_balance)
    VALUES (v_user_id, v_account_number, 100.00);
    
    SELECT v_user_id as user_id, v_account_number as account_number, 
           'User registered successfully with $100 initial balance' as message;
END //

-- Procedure 2: deposit_cash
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

-- Procedure 3: withdraw_cash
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

-- Procedure 4: buy_stock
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
    
    SELECT current_price INTO v_current_price
    FROM COMPANIES_STOCKS
    WHERE company_id = p_company_id;
    
    SET v_total_cost = p_quantity * v_current_price;
    
    SELECT cash_balance INTO v_cash_balance
    FROM ACCOUNT
    WHERE user_id = p_user_id;
    
    IF v_cash_balance < v_total_cost THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Insufficient funds to buy stock';
    END IF;
    
    SELECT qty_stocks_owned, avg_buy_price INTO v_existing_qty, v_existing_avg_price
    FROM PORTFOLIO_HOLDINGS
    WHERE user_id = p_user_id AND company_id = p_company_id;
    
    IF v_existing_qty > 0 THEN
        SET v_new_avg_price = ((v_existing_qty * v_existing_avg_price) + (p_quantity * v_current_price)) 
                              / (v_existing_qty + p_quantity);
        
        UPDATE PORTFOLIO_HOLDINGS
        SET qty_stocks_owned = qty_stocks_owned + p_quantity,
            avg_buy_price = v_new_avg_price
        WHERE user_id = p_user_id AND company_id = p_company_id;
    ELSE
        INSERT INTO PORTFOLIO_HOLDINGS (user_id, company_id, qty_stocks_owned, avg_buy_price)
        VALUES (p_user_id, p_company_id, p_quantity, v_current_price);
    END IF;
    
    UPDATE ACCOUNT
    SET cash_balance = cash_balance - v_total_cost
    WHERE user_id = p_user_id;
    
    INSERT INTO TRANSACTIONS (user_id, company_id, no_of_shares, price_per_share, total_amt, type)
    VALUES (p_user_id, p_company_id, p_quantity, v_current_price, v_total_cost, 'BUY');
    
    SELECT 'Stock purchased successfully' as message, v_total_cost as amount_paid;
END //

-- Procedure 5: sell_stock
CREATE PROCEDURE sell_stock(
    IN p_user_id INT,
    IN p_company_id INT,
    IN p_quantity INT
)
BEGIN
    DECLARE v_current_price DECIMAL(10, 2);
    DECLARE v_total_amount DECIMAL(15, 2);
    DECLARE v_owned_qty INT;
    
    SELECT qty_stocks_owned INTO v_owned_qty
    FROM PORTFOLIO_HOLDINGS
    WHERE user_id = p_user_id AND company_id = p_company_id;
    
    IF v_owned_qty IS NULL OR v_owned_qty < p_quantity THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Insufficient shares to sell';
    END IF;
    
    SELECT current_price INTO v_current_price
    FROM COMPANIES_STOCKS
    WHERE company_id = p_company_id;
    
    SET v_total_amount = p_quantity * v_current_price;
    
    IF v_owned_qty = p_quantity THEN
        DELETE FROM PORTFOLIO_HOLDINGS
        WHERE user_id = p_user_id AND company_id = p_company_id;
    ELSE
        UPDATE PORTFOLIO_HOLDINGS
        SET qty_stocks_owned = qty_stocks_owned - p_quantity
        WHERE user_id = p_user_id AND company_id = p_company_id;
    END IF;
    
    UPDATE ACCOUNT
    SET cash_balance = cash_balance + v_total_amount
    WHERE user_id = p_user_id;
    
    INSERT INTO TRANSACTIONS (user_id, company_id, no_of_shares, price_per_share, total_amt, type)
    VALUES (p_user_id, p_company_id, p_quantity, v_current_price, v_total_amount, 'SELL');
    
    SELECT 'Stock sold successfully' as message, v_total_amount as amount_received;
END //

-- Procedure 6: view_portfolio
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

-- Procedure 7: view_sector_analysis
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

-- Procedure 8: get_user_transactions
CREATE PROCEDURE get_user_transactions(
    IN p_user_id INT,
    IN p_limit INT
)
BEGIN
    IF p_limit IS NULL OR p_limit = 0 THEN
        SELECT * FROM transaction_history_view 
        WHERE user_id = p_user_id 
        ORDER BY transact_date DESC;
    ELSE
        SELECT * FROM transaction_history_view 
        WHERE user_id = p_user_id 
        ORDER BY transact_date DESC 
        LIMIT p_limit;
    END IF;
END //

-- Procedure 9: get_user_dividends
CREATE PROCEDURE get_user_dividends(
    IN p_user_id INT,
    IN p_limit INT
)
BEGIN
    IF p_limit IS NULL OR p_limit = 0 THEN
        SELECT * FROM dividend_history_view 
        WHERE user_id = p_user_id 
        ORDER BY received_date DESC;
    ELSE
        SELECT * FROM dividend_history_view 
        WHERE user_id = p_user_id 
        ORDER BY received_date DESC 
        LIMIT p_limit;
    END IF;
END //

-- Procedure 10: get_user_watchlist
CREATE PROCEDURE get_user_watchlist(IN p_user_id INT)
BEGIN
    SELECT * FROM watchlist_view 
    WHERE user_id = p_user_id 
    ORDER BY ticker_symbol;
END //

-- Procedure 11: get_user_activity_log
CREATE PROCEDURE get_user_activity_log(
    IN p_user_id INT,
    IN p_limit INT
)
BEGIN
    IF p_limit IS NULL OR p_limit = 0 THEN
        SELECT log_id, activity_type, activity_description, 
               activity_amount, activity_timestamp
        FROM USER_ACTIVITY_LOG
        WHERE user_id = p_user_id
        ORDER BY activity_timestamp DESC;
    ELSE
        SELECT log_id, activity_type, activity_description, 
               activity_amount, activity_timestamp
        FROM USER_ACTIVITY_LOG
        WHERE user_id = p_user_id
        ORDER BY activity_timestamp DESC
        LIMIT p_limit;
    END IF;
END //

-- Procedure 12: add_to_watchlist
CREATE PROCEDURE add_to_watchlist(
    IN p_user_id INT,
    IN p_company_id INT,
    IN p_target_price DECIMAL(10, 2),
    IN p_notes TEXT
)
BEGIN
    INSERT INTO WATCHLIST (user_id, company_id, target_price, notes)
    VALUES (p_user_id, p_company_id, p_target_price, p_notes);
    
    SELECT 'Stock added to watchlist successfully' as message;
END //

-- Procedure 13: remove_from_watchlist
CREATE PROCEDURE remove_from_watchlist(
    IN p_user_id INT,
    IN p_company_id INT
)
BEGIN
    DELETE FROM WATCHLIST 
    WHERE user_id = p_user_id AND company_id = p_company_id;
    
    SELECT 'Stock removed from watchlist successfully' as message;
END //

DELIMITER ;

-- ============================================================================
-- TRIGGER (1 Trigger)
-- ============================================================================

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
-- VIEWS (4 Views)
-- ============================================================================

-- View 1: portfolio_view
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

-- View 2: transaction_history_view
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

-- View 3: watchlist_view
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

-- View 4: dividend_history_view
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
-- SAMPLE COMPANY DATA (15 companies for immediate testing)
-- Use initialize_companies.py to fetch all 45 with real-time prices
-- ============================================================================

INSERT INTO COMPANIES_STOCKS (ticker_symbol, company_name, sector_name, current_price, market_cap) VALUES
-- Technology Sector
('AAPL', 'Apple Inc.', 'Technology', 227.50, 3500000000000.00),
('MSFT', 'Microsoft Corporation', 'Technology', 420.25, 3100000000000.00),
('GOOGL', 'Alphabet Inc.', 'Technology', 171.80, 2150000000000.00),
('NVDA', 'NVIDIA Corporation', 'Technology', 495.00, 1220000000000.00),
('META', 'Meta Platforms Inc.', 'Technology', 485.20, 1230000000000.00),

-- Consumer Sectors
('AMZN', 'Amazon.com Inc.', 'Consumer Cyclical', 178.50, 1850000000000.00),
('TSLA', 'Tesla Inc.', 'Consumer Cyclical', 242.80, 770000000000.00),
('WMT', 'Walmart Inc.', 'Consumer Defensive', 167.90, 450000000000.00),
('KO', 'The Coca-Cola Company', 'Consumer Defensive', 62.40, 270000000000.00),
('PG', 'Procter & Gamble', 'Consumer Defensive', 168.50, 395000000000.00),

-- Financial Sector
('JPM', 'JPMorgan Chase & Co.', 'Financial', 198.75, 580000000000.00),
('V', 'Visa Inc.', 'Financial', 285.30, 580000000000.00),
('BAC', 'Bank of America Corp', 'Financial', 42.15, 335000000000.00),

-- Healthcare & Energy
('JNJ', 'Johnson & Johnson', 'Healthcare', 155.80, 385000000000.00),
('XOM', 'Exxon Mobil Corporation', 'Energy', 108.90, 450000000000.00);