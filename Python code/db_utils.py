import pymysql
from pymysql.cursors import DictCursor
import config
from contextlib import contextmanager

def get_db_connection():
    """
    Create and return a database connection
    
    Returns:
        pymysql.Connection: Database connection object or None if failed
    """
    try:
        connection = pymysql.connect(
            host=config.DB_CONFIG['host'],
            user=config.DB_CONFIG['user'],
            password=config.DB_CONFIG['password'],
            database=config.DB_CONFIG['database'],
            charset=config.DB_CONFIG['charset'],
            cursorclass=DictCursor  # Returns results as dictionaries
        )
        return connection
    except pymysql.MySQLError as e:
        print(f"Error connecting to database: {e}")
        return None


@contextmanager
def get_db_cursor(commit=False):
    """
    Context manager for database operations
    Automatically handles connection and cursor cleanup
    
    Args:
        commit: Whether to commit the transaction (default: False)
        
    Usage:
        with get_db_cursor(commit=True) as cursor:
            cursor.execute("INSERT INTO ...")
    """
    connection = get_db_connection()
    if connection is None:
        yield None
        return
    
    cursor = connection.cursor()
    try:
        yield cursor
        if commit:
            connection.commit()
    except Exception as e:
        connection.rollback()
        print(f"Database error: {e}")
        raise
    finally:
        cursor.close()
        connection.close()


def execute_query(query, params=None, fetch_one=False, commit=False):
    """
    Execute a SQL query and return results
    
    Args:
        query: SQL query string
        params: Query parameters (tuple or dict)
        fetch_one: If True, return single row; if False, return all rows
        commit: If True, commit the transaction
        
    Returns:
        Query results (dict or list of dicts) or None if error
    """
    with get_db_cursor(commit=commit) as cursor:
        if cursor is None:
            return None
        
        try:
            cursor.execute(query, params)
            
            if fetch_one:
                return cursor.fetchone()
            else:
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            print(f"Query execution error: {e}")
            return None


def call_procedure(procedure_name, params=None):
    """
    Call a stored procedure - FIXED VERSION
    
    Args:
        procedure_name: Name of the stored procedure
        params: Procedure parameters (tuple)
        
    Returns:
        Result set from the procedure or None if error
    """
    connection = get_db_connection()
    if connection is None:
        return None
    
    cursor = connection.cursor()
    try:
        cursor.callproc(procedure_name, params or ())
        
        # Fetch all results directly
        results = cursor.fetchall()
        
        connection.commit()
        return results if results else []
    
    except pymysql.MySQLError as e:
        connection.rollback()
        print(f"Procedure call error: {e}")
        return None
    finally:
        cursor.close()
        connection.close()


def get_user_by_username(username):
    """
    Fetch user information by username
    
    Args:
        username: Username to search for
        
    Returns:
        User record (dict) or None if not found
    """
    query = "SELECT * FROM USER WHERE username = %s"
    return execute_query(query, (username,), fetch_one=True)


def get_user_account(user_id):
    """
    Fetch account information for a user
    
    Args:
        user_id: User ID
        
    Returns:
        Account record (dict) or None if not found
    """
    query = "SELECT * FROM ACCOUNT WHERE user_id = %s"
    return execute_query(query, (user_id,), fetch_one=True)


def get_company_by_symbol(symbol):
    """
    Fetch company information by ticker symbol
    
    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL')
        
    Returns:
        Company record (dict) or None if not found
    """
    query = "SELECT * FROM COMPANIES_STOCKS WHERE ticker_symbol = %s"
    return execute_query(query, (symbol,), fetch_one=True)


def get_company_by_id(company_id):
    """
    Fetch company information by company ID
    
    Args:
        company_id: Company ID
        
    Returns:
        Company record (dict) or None if not found
    """
    query = "SELECT * FROM COMPANIES_STOCKS WHERE company_id = %s"
    return execute_query(query, (company_id,), fetch_one=True)


def get_all_companies():
    """
    Fetch all companies
    
    Returns:
        List of company records (list of dicts)
    """
    query = "SELECT * FROM COMPANIES_STOCKS ORDER BY ticker_symbol"
    return execute_query(query) or []


def search_companies(search_term):
    """
    Search companies by symbol or name
    
    Args:
        search_term: Search string
        
    Returns:
        List of matching company records
    """
    query = """
    SELECT * FROM COMPANIES_STOCKS 
    WHERE ticker_symbol LIKE %s OR company_name LIKE %s
    ORDER BY ticker_symbol
    """
    pattern = f"%{search_term}%"
    return execute_query(query, (pattern, pattern)) or []


def get_user_portfolio(user_id):
    """
    Fetch user's complete portfolio with current prices and P&L
    USES VIEW (not stored procedure for compatibility)
    
    Args:
        user_id: User ID
        
    Returns:
        List of portfolio holdings (list of dicts)
    """
    query = "SELECT * FROM portfolio_view WHERE user_id = %s ORDER BY ticker_symbol"
    return execute_query(query, (user_id,)) or []


def get_user_transactions(user_id, limit=None):
    """
    Fetch user's transaction history
    USES VIEW (not stored procedure for compatibility)
    
    Args:
        user_id: User ID
        limit: Maximum number of transactions to return (None = all)
        
    Returns:
        List of transactions (list of dicts)
    """
    if limit:
        query = """
        SELECT * FROM transaction_history_view 
        WHERE user_id = %s 
        ORDER BY transact_date DESC 
        LIMIT %s
        """
        return execute_query(query, (user_id, limit)) or []
    else:
        query = "SELECT * FROM transaction_history_view WHERE user_id = %s ORDER BY transact_date DESC"
        return execute_query(query, (user_id,)) or []


def get_user_watchlist(user_id):
    """
    Fetch user's watchlist
    USES VIEW (not stored procedure for compatibility)
    
    Args:
        user_id: User ID
        
    Returns:
        List of watchlist items (list of dicts)
    """
    query = "SELECT * FROM watchlist_view WHERE user_id = %s ORDER BY ticker_symbol"
    results =  execute_query(query, (user_id,)) or []

    for item in results:
        if item.get('current_price'):
            item['current_price'] = float(item['current_price'])
        if item.get('target_price'):
            item['target_price'] = float(item['target_price'])
        if item.get('price_difference'):
            item['price_difference'] = float(item['price_difference'])
    
    return results


def get_user_dividends(user_id, limit=None):
    """
    Fetch user's dividend history
    USES VIEW (not stored procedure for compatibility)
    
    Args:
        user_id: User ID
        limit: Maximum number of dividends to return (None = all)
        
    Returns:
        List of dividend payments (list of dicts)
    """
    if limit:
        query = """
        SELECT * FROM dividend_history_view 
        WHERE user_id = %s 
        ORDER BY received_date DESC 
        LIMIT %s
        """
        return execute_query(query, (user_id, limit)) or []
    else:
        query = "SELECT * FROM dividend_history_view WHERE user_id = %s ORDER BY received_date DESC"
        return execute_query(query, (user_id,)) or []


def add_to_watchlist(user_id, company_id, target_price=None, notes=None):
    """
    Add a stock to user's watchlist
    
    Args:
        user_id: User ID
        company_id: Company ID
        target_price: Target price (optional)
        notes: Notes (optional)
        
    Returns:
        True if successful, False otherwise
    """
    query = """
    INSERT INTO WATCHLIST (user_id, company_id, target_price, notes)
    VALUES (%s, %s, %s, %s)
    """
    result = execute_query(query, (user_id, company_id, target_price, notes), commit=True)
    return result is not None


def remove_from_watchlist(user_id, company_id):
    """
    Remove a stock from user's watchlist
    
    Args:
        user_id: User ID
        company_id: Company ID
        
    Returns:
        True if successful, False otherwise
    """
    query = "DELETE FROM WATCHLIST WHERE user_id = %s AND company_id = %s"
    result = execute_query(query, (user_id, company_id), commit=True)
    return result is not None


def check_holding_exists(user_id, company_id):
    """
    Check if user owns a specific stock
    
    Args:
        user_id: User ID
        company_id: Company ID
        
    Returns:
        Holdings record if exists, None otherwise
    """
    query = "SELECT * FROM PORTFOLIO_HOLDINGS WHERE user_id = %s AND company_id = %s"
    return execute_query(query, (user_id, company_id), fetch_one=True)


def get_portfolio_summary(user_id):
    """
    Get summary statistics for user's portfolio
    
    Args:
        user_id: User ID
        
    Returns:
        Dictionary with portfolio summary statistics
    """
    portfolio = get_user_portfolio(user_id)
    
    if not portfolio:
        return {
            'total_stocks': 0,
            'total_invested': 0.0,
            'current_value': 0.0,
            'total_profit_loss': 0.0,
            'total_return_pct': 0.0
        }
    
    total_invested = sum(float(item['total_invested']) for item in portfolio)
    current_value = sum(float(item['current_value']) for item in portfolio)
    total_profit_loss = current_value - total_invested
    total_return_pct = (total_profit_loss / total_invested * 100) if total_invested > 0 else 0.0
    
    return {
        'total_stocks': len(portfolio),
        'total_invested': total_invested,
        'current_value': current_value,
        'total_profit_loss': total_profit_loss,
        'total_return_pct': total_return_pct
    }


def test_connection():
    """
    Test database connection
    
    Returns:
        True if connection successful, False otherwise
    """
    connection = get_db_connection()
    if connection:
        connection.close()
        print("✓ Database connection successful!")
        return True
    else:
        print("✗ Database connection failed!")
        return False


def log_user_activity(user_id, activity_type, description="", amount=None):
    """
    Log user activity to USER_ACTIVITY_LOG table
    
    Args:
        user_id: User ID
        activity_type: Type of activity (REGISTER, LOGIN, BUY, SELL, etc.)
        description: Description of the activity
        amount: Transaction amount (optional)
        
    Returns:
        True if successful, False otherwise
    """
    query = """
    INSERT INTO USER_ACTIVITY_LOG (user_id, activity_type, activity_description, activity_amount)
    VALUES (%s, %s, %s, %s)
    """
    
    try:
        with get_db_cursor(commit=True) as cursor:
            if not cursor:
                return False
            
            cursor.execute(query, (user_id, activity_type, description, amount))
            return True
    except Exception as e:
        print(f"[Activity Log] Error: {e}")
        return False


def get_user_activity(user_id, limit=None):
    """
    Get user's activity log
    
    Args:
        user_id: User ID
        limit: Maximum number of activities to return (None = all)
        
    Returns:
        List of activity records
    """
    if limit:
        query = """
        SELECT * FROM USER_ACTIVITY_LOG 
        WHERE user_id = %s 
        ORDER BY activity_timestamp DESC 
        LIMIT %s
        """
        return execute_query(query, (user_id, limit)) or []
    else:
        query = "SELECT * FROM USER_ACTIVITY_LOG WHERE user_id = %s ORDER BY activity_timestamp DESC"
        return execute_query(query, (user_id,)) or []


# ============================================================================
# STORED PROCEDURE WRAPPERS - Added for CS 5200 Compliance
# ============================================================================

def sp_get_user_transactions(user_id, limit=None):
    """Fetch transactions using stored procedure"""
    try:
        results = call_procedure('get_user_transactions', (user_id, limit if limit else 0))
        return results if results else []
    except Exception as e:
        print(f"Error calling get_user_transactions: {e}")
        return []


def sp_get_user_dividends(user_id, limit=None):
    """Fetch dividends using stored procedure"""
    try:
        results = call_procedure('get_user_dividends', (user_id, limit if limit else 0))
        return results if results else []
    except Exception as e:
        print(f"Error calling get_user_dividends: {e}")
        return []


def sp_get_user_watchlist(user_id):
    """Fetch watchlist using stored procedure"""
    try:
        results = call_procedure('get_user_watchlist', (user_id,))
        return results if results else []
    except Exception as e:
        print(f"Error calling get_user_watchlist: {e}")
        return []


def sp_get_user_activity(user_id, limit=None):
    """Get activity log using stored procedure"""
    try:
        results = call_procedure('get_user_activity_log', (user_id, limit if limit else 0))
        return results if results else []
    except Exception as e:
        print(f"Error calling get_user_activity_log: {e}")
        return []


def sp_add_to_watchlist(user_id, company_id, target_price=None, notes=None):
    """Add to watchlist using stored procedure"""
    try:
        results = call_procedure('add_to_watchlist', (user_id, company_id, target_price, notes))
        return results is not None
    except Exception as e:
        print(f"Error calling add_to_watchlist: {e}")
        return False


def sp_remove_from_watchlist(user_id, company_id):
    """Remove from watchlist using stored procedure"""
    try:
        results = call_procedure('remove_from_watchlist', (user_id, company_id))
        return results is not None
    except Exception as e:
        print(f"Error calling remove_from_watchlist: {e}")
        return False


def sp_view_portfolio(user_id):
    """View portfolio using stored procedure"""
    try:
        results = call_procedure('view_portfolio', (user_id,))
        return results if results else []
    except Exception as e:
        print(f"Error calling view_portfolio: {e}")
        return []


def sp_deposit_cash(user_id, amount):
    """Deposit cash using stored procedure"""
    try:
        results = call_procedure('deposit_cash', (user_id, amount))
        return True, "Deposit successful", results
    except Exception as e:
        return False, f"Error: {str(e)}", None


def sp_withdraw_cash(user_id, amount):
    """Withdraw cash using stored procedure"""
    try:
        results = call_procedure('withdraw_cash', (user_id, amount))
        return True, "Withdrawal successful", results
    except Exception as e:
        return False, f"Error: {str(e)}", None


if __name__ == "__main__":
    # Test the database connection when run directly
    print("\n" + "="*80)
    print("Testing Database Connection")
    print("="*80 + "\n")
    
    if test_connection():
        print("\n✓ All database utilities are ready to use!")
        print("✓ You can now run other parts of the application")
    else:
        print("\n✗ Please check your database credentials in config.py")
        print("✗ Make sure MySQL is running and the database exists")
    
    print("\n" + "="*80 + "\n")