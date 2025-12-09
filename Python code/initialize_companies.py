import finnhub
import pymysql
from datetime import datetime
import time
import config

def get_db_connection():
    """Create and return a database connection"""
    try:
        connection = pymysql.connect(
            host=config.DB_CONFIG['host'],
            user=config.DB_CONFIG['user'],
            password=config.DB_CONFIG['password'],
            database=config.DB_CONFIG['database'],
            charset=config.DB_CONFIG['charset']
        )
        print("✓ Successfully connected to MySQL database")
        return connection
    except pymysql.MySQLError as e:
        print(f"✗ Error connecting to MySQL: {e}")
        print("\nPlease check your database credentials in config.py")
        return None


def fetch_company_info(finnhub_client, symbol):
    """Fetch company information from Finnhub"""
    try:
        # Get company profile
        profile = finnhub_client.company_profile2(symbol=symbol)
        
        # Get current quote
        quote = finnhub_client.quote(symbol)
        
        current_price = quote.get('c', 0)  # 'c' is current price
        
        company_data = {
            'ticker_symbol': symbol,
            'company_name': profile.get('name', symbol),
            'sector_name': profile.get('finnhubIndustry', 'Unknown'),
            'current_price': float(current_price) if current_price else 0.0,
            'market_cap': profile.get('marketCapitalization', 0) * 1000000 if profile.get('marketCapitalization') else 0  # Finnhub returns in millions
        }
        
        return company_data
    except Exception as e:
        print(f"  ✗ Error fetching data for {symbol}: {str(e)[:50]}")
        return None


def insert_company(cursor, company_data):
    """Insert or update company data in the database"""
    try:
        query = """
        INSERT INTO COMPANIES_STOCKS (ticker_symbol, company_name, sector_name, current_price, market_cap)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            company_name = VALUES(company_name),
            sector_name = VALUES(sector_name),
            current_price = VALUES(current_price),
            market_cap = VALUES(market_cap),
            last_price_update = CURRENT_TIMESTAMP
        """
        
        values = (
            company_data['ticker_symbol'],
            company_data['company_name'],
            company_data['sector_name'],
            company_data['current_price'],
            company_data['market_cap']
        )
        
        cursor.execute(query, values)
        return True
    except pymysql.MySQLError as e:
        print(f"  ✗ Database error for {company_data['ticker_symbol']}: {e}")
        return False


def initialize_companies():
    """Main function to initialize 45 companies"""
    # Check if API key is set
    if config.FINNHUB_API_KEY == 'YOUR_API_KEY_HERE':
        print("\n" + "="*80)
        print("ERROR: Finnhub API Key Not Set")
        print("="*80)
        print("\nPlease follow these steps:")
        print("1. Go to https://finnhub.io/register")
        print("2. Sign up for a free account")
        print("3. Copy your API key from the dashboard")
        print("4. Open config.py and replace 'YOUR_API_KEY_HERE' with your actual key")
        print("="*80)
        return
    
    connection = get_db_connection()
    if not connection:
        return
    
    cursor = connection.cursor()
    
    # Initialize Finnhub client
    try:
        finnhub_client = finnhub.Client(api_key=config.FINNHUB_API_KEY)
        print("✓ Finnhub client initialized")
    except Exception as e:
        print(f"✗ Failed to initialize Finnhub client: {e}")
        print("Please check your API key in config.py")
        cursor.close()
        connection.close()
        return
    
    successful = 0
    failed = 0
    failed_symbols = []
    
    print(f"\n{'='*80}")
    print(f"Starting initialization of {len(config.STOCK_SYMBOLS)} companies...")
    print(f"{'='*80}\n")
    
    start_time = time.time()
    
    for i, symbol in enumerate(config.STOCK_SYMBOLS, 1):
        print(f"[{i:3d}/{len(config.STOCK_SYMBOLS)}] Processing {symbol:6s}...", end=' ')
        
        # Fetch company information
        company_data = fetch_company_info(finnhub_client, symbol)
        
        if company_data and company_data['current_price'] > 0:
            # Insert company data
            if insert_company(cursor, company_data):
                connection.commit()
                successful += 1
                print(f"✓ ${company_data['current_price']:>8.2f} | {company_data['sector_name']}")
            else:
                failed += 1
                failed_symbols.append(symbol)
                print(f"✗ Database insert failed")
        else:
            failed += 1
            failed_symbols.append(symbol)
            print(f"✗ Failed to fetch data")
        
        if i < len(config.STOCK_SYMBOLS):
            time.sleep(config.API_RATE_LIMIT_DELAY)
    
    elapsed_time = time.time() - start_time
    
    cursor.close()
    connection.close()
    
    # Print summary
    print(f"\n{'='*80}")
    print(f"INITIALIZATION COMPLETE")
    print(f"{'='*80}")
    print(f"✓ Successful: {successful}/{len(config.STOCK_SYMBOLS)} ({successful/len(config.STOCK_SYMBOLS)*100:.1f}%)")
    print(f"✗ Failed:     {failed}/{len(config.STOCK_SYMBOLS)} ({failed/len(config.STOCK_SYMBOLS)*100:.1f}%)")
    print(f"⏱ Time elapsed: {elapsed_time:.1f} seconds")
    
    if failed_symbols:
        print(f"\nFailed symbols: {', '.join(failed_symbols)}")
        print("\nNote: Some symbols may fail due to:")
        print("  - Incorrect ticker symbols")
        print("  - Finnhub API rate limits")
        print("  - Temporary network issues")
    
    print(f"\n{'='*80}")
    print("✓ Companies successfully populated!")
    print("✓ You can now run: python main.py")
    print(f"{'='*80}\n")


def update_stock_prices(symbols=None):
    """
    Update stock prices for existing companies or specific symbols
    This function should be called every 2 minutes as per project requirements
    
    Args:
        symbols: List of specific symbols to update, or None to update all
    """
    # Check if API key is set
    if config.FINNHUB_API_KEY == 'YOUR_API_KEY_HERE':
        print("Error: Finnhub API key not set in config.py")
        return
    
    connection = get_db_connection()
    if not connection:
        return
    
    cursor = connection.cursor()
    
    # Initialize Finnhub client
    try:
        finnhub_client = finnhub.Client(api_key=config.FINNHUB_API_KEY)
    except Exception as e:
        print(f"Failed to initialize Finnhub client: {e}")
        cursor.close()
        connection.close()
        return
    
    if symbols:
        placeholders = ','.join(['%s'] * len(symbols))
        query = f"SELECT company_id, ticker_symbol FROM COMPANIES_STOCKS WHERE ticker_symbol IN ({placeholders})"
        cursor.execute(query, symbols)
    else:
        cursor.execute("SELECT company_id, ticker_symbol FROM COMPANIES_STOCKS")
    
    companies = cursor.fetchall()
    
    print(f"\n{'='*80}")
    print(f"Updating prices for {len(companies)} companies...")
    print(f"{'='*80}\n")
    
    updated = 0
    failed = 0
    
    for company in companies:
        company_id = company[0]
        symbol = company[1]
        
        try:
            # Get current quote from Finnhub
            quote = finnhub_client.quote(symbol)
            current_price = quote.get('c', 0)  # 'c' is current price
            
            if current_price and current_price > 0:
                query = """
                UPDATE COMPANIES_STOCKS 
                SET current_price = %s, 
                    last_price_update = CURRENT_TIMESTAMP 
                WHERE company_id = %s
                """
                cursor.execute(query, (float(current_price), company_id))
                connection.commit()
                print(f"✓ {symbol:6s} updated to ${current_price:>8.2f}")
                updated += 1
            else:
                print(f"✗ {symbol:6s} - No price data available")
                failed += 1
        
        except Exception as e:
            print(f"✗ {symbol:6s} - Error: {str(e)[:40]}")
            failed += 1
        
        time.sleep(config.API_RATE_LIMIT_DELAY)  # Rate limiting
    
    cursor.close()
    connection.close()
    
    print(f"\n{'='*80}")
    print(f"Price update complete!")
    print(f"✓ Updated: {updated}/{len(companies)}")
    print(f"✗ Failed: {failed}/{len(companies)}")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    print("\n" + "="*80)
    print("STOCK PORTFOLIO MANAGEMENT SYSTEM - COMPANY INITIALIZATION")
    print("CS 5200 Final Project - Utkarsh Saraogi")
    print("="*80)
    print("\nThis script will:")
    print("  1. Fetch information for 45 major companies from Finnhub")
    print("  2. Populate the COMPANIES_STOCKS table")
    print("  3. Store real-time stock prices")
    
    response = input("\nProceed with initialization? (yes/no): ")
    
    if response.lower() in ['yes', 'y']:
        initialize_companies()
    else:
        print("\nInitialization cancelled.")