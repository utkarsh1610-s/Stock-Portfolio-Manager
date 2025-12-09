USE stock_portfolio_db;

-- ============================================================================
-- Additional Stored Procedures for CS 5200 Compliance
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Procedure: get_user_transactions
-- ----------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS get_user_transactions;
DELIMITER //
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
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: get_user_dividends
-- ----------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS get_user_dividends;
DELIMITER //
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
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: get_user_watchlist
-- ----------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS get_user_watchlist;
DELIMITER //
CREATE PROCEDURE get_user_watchlist(IN p_user_id INT)
BEGIN
    SELECT * FROM watchlist_view 
    WHERE user_id = p_user_id 
    ORDER BY ticker_symbol;
END //
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: get_user_activity_log
-- ----------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS get_user_activity_log;
DELIMITER //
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
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: add_to_watchlist
-- ----------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS add_to_watchlist;
DELIMITER //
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
DELIMITER ;

-- ----------------------------------------------------------------------------
-- Procedure: remove_from_watchlist
-- ----------------------------------------------------------------------------
DROP PROCEDURE IF EXISTS remove_from_watchlist;
DELIMITER //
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
-- VERIFICATION
-- ============================================================================

SELECT '✓ Additional stored procedures created!' as Status;

SELECT ROUTINE_NAME, ROUTINE_TYPE 
FROM INFORMATION_SCHEMA.ROUTINES 
WHERE ROUTINE_SCHEMA = 'stock_portfolio_db' 
  AND ROUTINE_TYPE = 'PROCEDURE'
ORDER BY ROUTINE_NAME;