import db_utils
from datetime import datetime

def check_timestamps():
    print(f"Current time: {datetime.now()}")
    with db_utils.get_db_cursor() as cursor:
        cursor.execute("""
            SELECT ticker_symbol, current_price, last_price_update 
            FROM COMPANIES_STOCKS 
            WHERE ticker_symbol IN ('AAPL', 'GOOGL', 'MSFT')
        """)
        results = cursor.fetchall()
        
        print(f"{'Symbol':<10} {'Price':<10} {'Last Update':<30}")
        print("-" * 50)
        for row in results:
            print(f"{row['ticker_symbol']:<10} ${row['current_price']:<9.2f} {row['last_price_update']}")

if __name__ == "__main__":
    check_timestamps()
