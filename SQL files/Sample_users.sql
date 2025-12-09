USE stock_portfolio_db;

INSERT INTO USER (username, password, full_name) VALUES
('utkarsh', '$2b$12$aI4c5wP9MJsb0cNKdanjAOKJ7Z1gDj405ZKp5Eblb065a2EVTumq.', 'Utkarsh Saraogi'),
('tim', '$2b$12$aI4c5wP9MJsb0cNKdanjAOKJ7Z1gDj405ZKp5Eblb065a2EVTumq.', 'Tim Ford');


INSERT INTO ACCOUNT (user_id, account_number, cash_balance, account_type) VALUES
(1, 'ACC0000000001', 5000.00, 'STANDARD'),  -- Aniket has $5,000 cash
(2, 'ACC0000000002', 10000.00, 'STANDARD'); -- Howard has $10,000 cash


INSERT INTO PORTFOLIO_HOLDINGS (user_id, company_id, qty_stocks_owned, avg_buy_price) VALUES
(1, 1, 30, 220.00),    -- AAPL - 30 shares @ $220.00 avg
(1, 2, 15, 410.00),    -- MSFT - 15 shares @ $410.00 avg
(1, 4, 10, 480.00);    -- NVDA - 10 shares @ $480.00 avg

INSERT INTO PORTFOLIO_HOLDINGS (user_id, company_id, qty_stocks_owned, avg_buy_price) VALUES
(2, 1, 50, 215.00),    -- AAPL - 50 shares @ $215.00 avg
(2, 6, 20, 170.00),    -- AMZN - 20 shares @ $170.00 avg
(2, 11, 40, 190.00),   -- JPM - 40 shares @ $190.00 avg
(2, 14, 25, 148.00);   -- JNJ - 25 shares @ $148.00 avg


-- Aniket's Trading History
INSERT INTO TRANSACTIONS (user_id, company_id, no_of_shares, price_per_share, total_amt, type, transact_date) VALUES
(1, 1, 30, 220.00, 6600.00, 'BUY', '2024-11-15 10:30:00'),
(1, 2, 15, 410.00, 6150.00, 'BUY', '2024-11-16 14:20:00'),
(1, 4, 10, 480.00, 4800.00, 'BUY', '2024-11-18 11:45:00');

-- Howard's Trading History
INSERT INTO TRANSACTIONS (user_id, company_id, no_of_shares, price_per_share, total_amt, type, transact_date) VALUES
(2, 1, 50, 215.00, 10750.00, 'BUY', '2024-11-10 09:15:00'),
(2, 6, 20, 170.00, 3400.00, 'BUY', '2024-11-12 13:30:00'),
(2, 11, 40, 190.00, 7600.00, 'BUY', '2024-11-14 10:00:00'),
(2, 14, 25, 148.00, 3700.00, 'BUY', '2024-11-17 15:20:00');

-- Aniket's Watchlist
INSERT INTO WATCHLIST (user_id, company_id, target_price, notes) VALUES
(1, 5, 450.00, 'Waiting for META price drop'),
(1, 7, 230.00, 'TSLA entry point');

-- Howard's Watchlist  
INSERT INTO WATCHLIST (user_id, company_id, target_price, notes) VALUES
(2, 4, 475.00, 'NVDA pullback opportunity'),
(2, 15, 105.00, 'XOM energy sector exposure');

-- Aniket's Dividends
INSERT INTO DIVIDENDS (user_id, company_id, shares_owned, dividend_per_share, total_dividend_amt, received_date) VALUES
(1, 1, 30, 0.24, 7.20, '2024-11-20 09:00:00'),
(1, 2, 15, 0.75, 11.25, '2024-11-20 09:00:00'),
(1, 4, 10, 0.04, 0.40, '2024-11-20 09:00:00');

-- Howard's Dividends
INSERT INTO DIVIDENDS (user_id, company_id, shares_owned, dividend_per_share, total_dividend_amt, received_date) VALUES
(2, 1, 50, 0.24, 12.00, '2024-11-20 09:00:00'),
(2, 11, 40, 1.05, 42.00, '2024-11-20 09:00:00'),
(2, 14, 25, 1.13, 28.25, '2024-11-20 09:00:00');