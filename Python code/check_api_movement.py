import finnhub
import config
import time

def check_price_movement():
    try:
        finnhub_client = finnhub.Client(api_key=config.FINNHUB_API_KEY)
        symbol = 'AAPL'
        
        print(f"Fetching {symbol} price...")
        quote1 = finnhub_client.quote(symbol)
        price1 = quote1.get('c', 0)
        print(f"Price 1: ${price1}")
        
        print("Waiting 2 seconds...")
        time.sleep(2)
        
        print(f"Fetching {symbol} price again...")
        quote2 = finnhub_client.quote(symbol)
        price2 = quote2.get('c', 0)
        print(f"Price 2: ${price2}")
        
        if price1 == price2:
            print("\nResult: Price did NOT change (Market is likely closed or data is static).")
        else:
            print(f"\nResult: Price changed by ${price2 - price1}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_price_movement()
