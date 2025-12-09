import time
from datetime import datetime
import random
import db_utils
import config

def generate_dividends_for_all_users():    
    total_payments = 0
    total_amount = 0.0
    
    # Get all users with holdings
    with db_utils.get_db_cursor() as cursor:
        if not cursor:
            print("[Dividend Generator] Database connection failed")
            return 0, 0.0
        
        # Get all holdings
        cursor.execute("""
            SELECT 
                ph.user_id,
                ph.company_id,
                ph.qty_stocks_owned,
                c.ticker_symbol,
                c.company_name
            FROM PORTFOLIO_HOLDINGS ph
            JOIN COMPANIES_STOCKS c ON ph.company_id = c.company_id
        """)
        
        holdings = cursor.fetchall()
    
    if not holdings:
        return 0, 0.0
    
    # Generate dividends for each holding
    for holding in holdings:
        user_id = holding['user_id']
        company_id = holding['company_id']
        shares_owned = holding['qty_stocks_owned']
        symbol = holding['ticker_symbol']
        
        # Get dividend rate for this stock
        dividend_per_share = config.DIVIDEND_RATES.get(symbol, config.DEFAULT_DIVIDEND_RATE)
        
        # Skip if this stock doesn't pay dividends
        if dividend_per_share == 0:
            continue
        
        # Add some randomness (80% to 120% of base rate) to make it more realistic
        dividend_per_share = dividend_per_share * random.uniform(0.8, 1.2)
        
        # Calculate total dividend
        total_dividend = shares_owned * dividend_per_share
        
        # Insert dividend record (trigger will automatically credit account)
        try:
            with db_utils.get_db_cursor(commit=True) as cursor:
                if cursor:
                    cursor.execute("""
                        INSERT INTO DIVIDENDS (user_id, company_id, shares_owned, dividend_per_share, total_dividend_amt)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (user_id, company_id, shares_owned, dividend_per_share, total_dividend))
                    
                    total_payments += 1
                    total_amount += total_dividend
        
        except Exception as e:
            # Silent failure for individual dividends
            pass
    
    if total_payments > 0:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Dividend Generator: Generated {total_payments} payments totaling ${total_amount:.2f}")
    else:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Dividend Generator: No dividends generated this cycle")
    
    return total_payments, total_amount


def auto_generate_loop():
    generation_count = 0
    
    while True:
        try:
            generation_count += 1            
            # Generate dividends
            payments, amount = generate_dividends_for_all_users()
            
            # Calculate next generation time
            next_generation = datetime.now().timestamp() + config.DIVIDEND_GENERATION_INTERVAL
            next_generation_str = datetime.fromtimestamp(next_generation).strftime('%H:%M:%S')
                        
            # Sleep until next generation
            time.sleep(config.DIVIDEND_GENERATION_INTERVAL)
            
        except KeyboardInterrupt:
            print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Dividend Generator: Service stopped by user")
            break
        
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Dividend Generator: Error - {e}")
            print(f"[Dividend Generator] Retrying in {config.DIVIDEND_GENERATION_INTERVAL} seconds...")
            time.sleep(config.DIVIDEND_GENERATION_INTERVAL)


def generate_dividends_for_user(user_id):    
    payment_count = 0
    total_amount = 0.0
    
    # Get user's holdings
    portfolio = db_utils.get_user_portfolio(user_id)
    
    if not portfolio:
        return 0, 0.0
    
    # Generate dividend for each holding
    for holding in portfolio:
        company_id = holding['company_id']
        symbol = holding['ticker_symbol']
        shares_owned = holding['qty_stocks_owned']
        
        # Get dividend rate
        dividend_per_share = config.DIVIDEND_RATES.get(symbol, config.DEFAULT_DIVIDEND_RATE)
        
        if dividend_per_share == 0:
            continue
        
        # Add randomness
        dividend_per_share = dividend_per_share * random.uniform(0.8, 1.2)
        
        # Calculate total
        total_dividend = shares_owned * dividend_per_share
        
        # Insert dividend
        try:
            with db_utils.get_db_cursor(commit=True) as cursor:
                if cursor:
                    cursor.execute("""
                        INSERT INTO DIVIDENDS (user_id, company_id, shares_owned, dividend_per_share, total_dividend_amt)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (user_id, company_id, shares_owned, dividend_per_share, total_dividend))
                    
                    payment_count += 1
                    total_amount += total_dividend
                    
                    print(f"[Dividend Generator] {symbol}: {shares_owned} shares × ${dividend_per_share:.4f} = ${total_dividend:.2f}")
        
        except Exception as e:
            print(f"[Dividend Generator] Error generating dividend for {symbol}: {e}")
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Dividend Generator: Generated {payment_count} dividends totaling ${total_amount:.2f}")
    
    return payment_count, total_amount


def show_dividend_info():
    print("\n" + "="*80)
    print("DIVIDEND INFORMATION")
    print("="*80)
    
    print("\nDividend Generation:")
    print(f"  - Frequency: Every {config.DIVIDEND_GENERATION_INTERVAL} seconds (~{config.DIVIDEND_GENERATION_INTERVAL//60} minutes)")
    print(f"  - Variability: 80% to 120% of base rate (adds realism)")

    print("\nConfigured Dividend Rates (per share):")
    print(f"\n{'Symbol':<8} {'Rate':<12}")
    print("-" * 25)
    
    # Show configured rates
    for symbol, rate in sorted(config.DIVIDEND_RATES.items()):
        if rate > 0:
            print(f"{symbol:<8} ${rate:<11.4f}")
    
    print(f"\nDefault Rate: ${config.DEFAULT_DIVIDEND_RATE:.4f} (for stocks not listed above)")
    print(f"No Dividend: Some stocks like AMZN, META, TSLA don't pay dividends")
    
    print("="*80)


if __name__ == "__main__":
    print("\n" + "="*80)
    
    # Show dividend information
    show_dividend_info()
    
    # Test database connection
    if not db_utils.test_connection():
        print("\n✗ Database connection failed. Please check config.py")
        exit(1)
    
    input("\nPress Enter to start the dividend generator service...")
    
    # Start the generation loop
    try:
        auto_generate_loop()
    except KeyboardInterrupt:
        print("\n\nService stopped.")