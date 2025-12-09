USE stock_portfolio_db;

-- Delete existing sample companies to avoid duplicates
DELETE FROM COMPANIES_STOCKS WHERE company_id <= 15;

-- Insert 45 companies with approximate current prices
INSERT INTO COMPANIES_STOCKS (ticker_symbol, company_name, sector_name, current_price, market_cap) VALUES
-- Technology (10 stocks)
('AAPL', 'Apple Inc.', 'Technology', 227.50, 3500000000000),
('MSFT', 'Microsoft Corporation', 'Technology', 420.25, 3100000000000),
('GOOGL', 'Alphabet Inc.', 'Technology', 171.80, 2150000000000),
('AMZN', 'Amazon.com Inc.', 'Technology', 178.50, 1850000000000),
('NVDA', 'NVIDIA Corporation', 'Technology', 495.00, 1220000000000),
('META', 'Meta Platforms Inc.', 'Technology', 485.20, 1230000000000),
('TSLA', 'Tesla Inc.', 'Technology', 242.80, 770000000000),
('NFLX', 'Netflix Inc.', 'Technology', 485.00, 210000000000),
('ADBE', 'Adobe Inc.', 'Technology', 495.30, 225000000000),
('ORCL', 'Oracle Corporation', 'Technology', 125.40, 340000000000),

-- Financial (10 stocks)
('JPM', 'JPMorgan Chase & Co.', 'Financial', 198.75, 580000000000),
('BAC', 'Bank of America Corp', 'Financial', 42.15, 335000000000),
('WFC', 'Wells Fargo & Company', 'Financial', 58.90, 210000000000),
('GS', 'Goldman Sachs Group Inc.', 'Financial', 485.20, 165000000000),
('MS', 'Morgan Stanley', 'Financial', 115.30, 180000000000),
('V', 'Visa Inc.', 'Financial', 285.30, 580000000000),
('MA', 'Mastercard Inc.', 'Financial', 485.60, 455000000000),
('AXP', 'American Express Company', 'Financial', 265.40, 190000000000),
('BLK', 'BlackRock Inc.', 'Financial', 895.20, 135000000000),
('SCHW', 'Charles Schwab Corporation', 'Financial', 72.85, 135000000000),

-- Healthcare (10 stocks)
('JNJ', 'Johnson & Johnson', 'Healthcare', 155.80, 385000000000),
('UNH', 'UnitedHealth Group Inc.', 'Healthcare', 525.30, 490000000000),
('PFE', 'Pfizer Inc.', 'Healthcare', 26.45, 150000000000),
('ABBV', 'AbbVie Inc.', 'Healthcare', 185.60, 328000000000),
('TMO', 'Thermo Fisher Scientific', 'Healthcare', 525.40, 205000000000),
('ABT', 'Abbott Laboratories', 'Healthcare', 115.20, 200000000000),
('MRK', 'Merck & Co. Inc.', 'Healthcare', 98.75, 250000000000),
('LLY', 'Eli Lilly and Company', 'Healthcare', 785.40, 745000000000),
('DHR', 'Danaher Corporation', 'Healthcare', 245.60, 180000000000),
('BMY', 'Bristol-Myers Squibb', 'Healthcare', 52.30, 110000000000),

-- Consumer Cyclical (5 stocks)
('HD', 'The Home Depot Inc.', 'Consumer Cyclical', 385.20, 385000000000),
('MCD', 'McDonald\'s Corporation', 'Consumer Cyclical', 285.40, 205000000000),
('NKE', 'Nike Inc.', 'Consumer Cyclical', 72.85, 110000000000),
('SBUX', 'Starbucks Corporation', 'Consumer Cyclical', 95.20, 110000000000),
('LOW', 'Lowe\'s Companies Inc.', 'Consumer Cyclical', 265.30, 155000000000),

-- Consumer Defensive (5 stocks)
('WMT', 'Walmart Inc.', 'Consumer Defensive', 167.90, 450000000000),
('PG', 'Procter & Gamble', 'Consumer Defensive', 168.50, 395000000000),
('KO', 'The Coca-Cola Company', 'Consumer Defensive', 62.40, 270000000000),
('PEP', 'PepsiCo Inc.', 'Consumer Defensive', 165.80, 230000000000),
('COST', 'Costco Wholesale Corp.', 'Consumer Defensive', 885.40, 395000000000),

-- Energy (3 stocks)
('XOM', 'Exxon Mobil Corporation', 'Energy', 108.90, 450000000000),
('CVX', 'Chevron Corporation', 'Energy', 158.75, 295000000000),
('COP', 'ConocoPhillips', 'Energy', 112.40, 140000000000),

-- Telecommunications (2 stocks)
('T', 'AT&T Inc.', 'Telecommunications', 22.15, 160000000000),
('VZ', 'Verizon Communications', 'Telecommunications', 41.25, 173000000000);

SELECT '✓ Successfully populated 45 companies!' as Status;
SELECT COUNT(*) as Total FROM COMPANIES_STOCKS;