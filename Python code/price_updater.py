import time
from datetime import datetime
import finnhub
import db_utils
import db_utils
import config
import random

def update_all_stock_prices():
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Price Updater: Starting price update...")
    
    # Check if API key is set
    if config.FINNHUB_API_KEY == 'YOUR_API_KEY_HERE':
        print("[Price Updater] ERROR: Finnhub API key not set in config.py")
        return 0, 0
    
    # Initialize Finnhub client
    try:
        finnhub_client = finnhub.Client(api_key=config.FINNHUB_API_KEY)
    except Exception as e:
        print(f"[Price Updater] Failed to initialize Finnhub client: {e}")
        return 0, 0
    
    # Get all companies
    with db_utils.get_db_cursor() as cursor:
        if not cursor:
            print("[Price Updater] Database connection failed")
            return 0, 0
        
        cursor.execute("SELECT company_id, ticker_symbol FROM COMPANIES_STOCKS")
        companies = cursor.fetchall()
    
    if not companies:
        print("[Price Updater] No companies found in database")
        return 0, 0
    
    successful = 0
    failed = 0
    
    for company in companies:
        company_id = company['company_id']
        symbol = company['ticker_symbol']
        
        try:
            # Fetch current price from Finnhub
            quote = finnhub_client.quote(symbol)
            current_price = quote.get('c', 0)  # 'c' is current price
            
            if current_price and current_price > 0:
                # Update database
                with db_utils.get_db_cursor(commit=True) as cursor:
                    if cursor:
                        cursor.execute("""
                            UPDATE COMPANIES_STOCKS 
                            SET current_price = %s, 
                                last_price_update = CURRENT_TIMESTAMP 
                            WHERE company_id = %s
                        """, (float(current_price), company_id))
                        successful += 1
                    else:
                        failed += 1
            else:
                failed += 1
        
        except Exception as e:
            # Silent failure - don't spam console with errors
            failed += 1
        
        # Rate limiting
        time.sleep(config.API_RATE_LIMIT_DELAY)
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Price Updater: Complete. Updated {successful}/{len(companies)} stocks")
    
    return successful, failed


def auto_update_loop():
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Price Updater: Service started")
    print(f"[Price Updater] Update interval: {config.PRICE_UPDATE_INTERVAL} seconds ({config.PRICE_UPDATE_INTERVAL//60} minutes)")
    
    update_count = 0
    
    while True:
        try:
            update_count += 1
            print(f"\n[Price Updater] ========== Update #{update_count} ==========")
            
            # Update prices
            successful, failed = update_all_stock_prices()
            
            # Calculate next update time
            next_update = datetime.now().timestamp() + config.PRICE_UPDATE_INTERVAL
            next_update_str = datetime.fromtimestamp(next_update).strftime('%H:%M:%S')
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Price Updater: Next update at {next_update_str}")
            
            # Sleep until next update
            time.sleep(config.PRICE_UPDATE_INTERVAL)
            
        except KeyboardInterrupt:
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Price Updater: Service stopped by user")
            break
        
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Price Updater: Error - {e}")
            print(f"[Price Updater] Retrying in {config.PRICE_UPDATE_INTERVAL} seconds...")
            time.sleep(config.PRICE_UPDATE_INTERVAL)


def update_specific_stocks(symbols):
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Price Updater: Updating {len(symbols)} specific stocks...")
    
    # Check if API key is set
    if config.FINNHUB_API_KEY == 'YOUR_API_KEY_HERE':
        print("[Price Updater] ERROR: Finnhub API key not set in config.py")
        return 0, 0
    
    # Initialize Finnhub client
    try:
        finnhub_client = finnhub.Client(api_key=config.FINNHUB_API_KEY)
    except Exception as e:
        print(f"[Price Updater] Failed to initialize Finnhub client: {e}")
        return 0, 0
    
    successful = 0
    failed = 0
    
    for symbol in symbols:
        try:
            # Get company from database
            company = db_utils.get_company_by_symbol(symbol)
            
            if not company:
                print(f"[Price Updater] Stock {symbol} not found in database")
                failed += 1
                continue
            
            # Fetch current price from Finnhub
            quote = finnhub_client.quote(symbol)
            current_price = quote.get('c', 0)  # 'c' is current price
            
            if current_price and current_price > 0:
                # Update database
                with db_utils.get_db_cursor(commit=True) as cursor:
                    if cursor:
                        cursor.execute("""
                            UPDATE COMPANIES_STOCKS 
                            SET current_price = %s, 
                                last_price_update = CURRENT_TIMESTAMP 
                            WHERE company_id = %s
                        """, (float(current_price), company['company_id']))
                        
                        print(f"[Price Updater] {symbol}: ${current_price:.2f}")
                        successful += 1
                    else:
                        failed += 1
            else:
                failed += 1
        
        except Exception as e:
            print(f"[Price Updater] Error updating {symbol}: {e}")
            failed += 1
        
        time.sleep(config.API_RATE_LIMIT_DELAY)
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Price Updater: Updated {successful}/{len(symbols)} stocks")
    
    return successful, failed


if __name__ == "__main__":
    print("\n" + "="*80)
    print("STOCK PRICE UPDATER SERVICE")
    print("="*80)
    print("\nThis service will update stock prices every 2 minutes using Finnhub API.")
    print("Press Ctrl+C to stop the service.")
    print("="*80)
    
    if not db_utils.test_connection():
        print("\n✗ Database connection failed. Please check config.py")
        exit(1)
    
    if config.FINNHUB_API_KEY == 'YOUR_API_KEY_HERE':
        print("\n✗ Finnhub API key not set in config.py")
        print("Please add your API key from https://finnhub.io")
        exit(1)
    
    # Start the update loop
    try:
        auto_update_loop()
    except KeyboardInterrupt:
        print("\n\nService stopped. Goodbye!")