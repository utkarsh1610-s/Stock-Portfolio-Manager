import db_utils
import config

def clear_activity_log(user_id):
    print("\n" + "="*80)
    print("CLEAR ACTIVITY LOG")
    print("="*80)
    
    activities = db_utils.get_user_activity(user_id)
    
    if not activities or len(activities) == 0:
        print("\nYour activity log is already empty.")
        return
    
    activity_count = len(activities)
    
    print(f"\nCurrent activity log entries: {activity_count}")
    print("\n⚠️  WARNING: This will permanently delete all activity log entries.")
    print("Transaction history and portfolio data will NOT be affected.")
    print("New activities will be logged normally after clearing.")
    
    confirm = input(f"\nClear all {activity_count} activity log entries? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("\n✗ Cancelled - Activity log not cleared")
        return
    
    double_confirm = input(f"Are you absolutely sure? This cannot be undone. (yes/no): ").strip().lower()
    
    if double_confirm not in ['yes', 'y']:
        print("\n✗ Cancelled - Activity log not cleared")
        return
    
    try:
        with db_utils.get_db_cursor(commit=True) as cursor:
            if not cursor:
                print("\n✗ Database connection failed")
                return
            
            cursor.execute("""
                DELETE FROM USER_ACTIVITY_LOG 
                WHERE user_id = %s
            """, (user_id,))
            
            deleted_count = cursor.rowcount
            
            print(f"\n✓ Activity log cleared successfully!")
            print(f"✓ Deleted {deleted_count} entries")
            print(f"✓ New activities will be logged starting now")
    
    except Exception as e:
        print(f"\n✗ Failed to clear activity log: {e}")


def view_transaction_history(user_id, limit=None):
    print("\n" + "="*80)
    print("TRANSACTION HISTORY")
    print("="*80)
    
    # Get transactions
    transactions = db_utils.get_user_transactions(user_id, limit)
    
    if not transactions or len(transactions) == 0:
        print("\nNo transactions found.")
        return
    
    print(f"\n{'Date':<20} {'Type':<6} {'Symbol':<8} {'Company':<25} {'Qty':<6} {'Price':<10} {'Total':<12}")
    print("-" * 80)
    
    for txn in transactions:
        date = str(txn['transact_date'])
        txn_type = txn['type']
        symbol = txn['ticker_symbol']
        company = txn['company_name'][:23]
        qty = txn['no_of_shares']
        price = float(txn['price_per_share'])
        total = float(txn['total_amt'])
        
        # Color coding for buy/sell
        type_display = "BUY " if txn_type == "BUY" else "SELL"
        
        print(f"{date:<20} {type_display:<6} {symbol:<8} {company:<25} {qty:<6} ${price:<9.2f} ${total:>10.2f}")
    
    print("-" * 80)
    
    if limit and len(transactions) == limit:
        print(f"Showing last {limit} transactions")
    else:
        print(f"Total transactions: {len(transactions)}")
    
    print("="*80)


def view_dividend_history(user_id, limit=None):
    print("\n" + "="*80)
    print("DIVIDEND HISTORY")
    print("="*80)
    
    # Get dividends
    dividends = db_utils.get_user_dividends(user_id, limit)
    
    if not dividends or len(dividends) == 0:
        print("\nNo dividends received yet.")
        return
    
    print(f"\n{'Date':<20} {'Symbol':<8} {'Company':<30} {'Shares':<8} {'Per Share':<12} {'Total':<12}")
    print("-" * 80)
    
    total_dividends = 0.0
    
    for div in dividends:
        date = str(div['received_date'])
        symbol = div['ticker_symbol']
        company = div['company_name'][:28]
        shares = div['shares_owned']
        per_share = float(div['dividend_per_share'])
        total = float(div['total_dividend_amt'])
        
        total_dividends += float(total)
        
        print(f"{date:<20} {symbol:<8} {company:<30} {shares:<8} ${per_share:<11.4f} ${total:>10.2f}")
    
    print("-" * 80)
    
    if limit and len(dividends) == limit:
        print(f"Showing last {limit} dividends | Total shown: ${total_dividends:,.2f}")
    else:
        print(f"Total dividends received: {len(dividends)} | Total amount: ${total_dividends:,.2f}")
    
    print("="*80)


def view_activity_log(user_id, limit=None):
    """
    View user's activity log - similar to transaction and dividend history
    
    Args:
        user_id: User ID
        limit: Maximum number of activities to return (None = all)
    """
    print("\n" + "="*80)
    print("USER ACTIVITY LOG")
    print("="*80)
    
    # Get activities directly from the table
    if limit:
        activities = db_utils.get_user_activity(user_id, limit)
    else:
        activities = db_utils.get_user_activity(user_id, None)

    
    if not activities or len(activities) == 0:
        print("\nNo activity log entries found.")
        return
    
    print(f"\n{'Timestamp':<20} {'Type':<15} {'Description':<45} {'Amount':<12}")
    print("-" * 80)
    
    for activity in activities:
        timestamp = str(activity['activity_timestamp'])
        activity_type = activity['activity_type']
        description = activity['activity_description'][:43] if activity['activity_description'] else 'N/A'
        amount = f"${float(activity['activity_amount']):.2f}" if activity['activity_amount'] else "N/A"
        
        print(f"{timestamp:<20} {activity_type:<15} {description:<45} {amount:<12}")
    
    print("-" * 80)
    
    if limit and len(activities) == limit:
        print(f"Showing last {limit} activities")
    else:
        print(f"Total activities: {len(activities)}")
    
    print("="*80)


def view_recent_activity(user_id):
    print("\n" + "="*80)
    print("RECENT ACTIVITY")
    print("="*80)
    
    print("\n--- RECENT TRANSACTIONS ---")
    view_transaction_history(user_id, limit=5)
    
    print("\n--- RECENT DIVIDENDS ---")
    view_dividend_history(user_id, limit=5)


def view_trading_summary(user_id):
    print("\n" + "="*80)
    print("TRADING SUMMARY")
    print("="*80)
    
    transactions = db_utils.get_user_transactions(user_id)
    
    if not transactions or len(transactions) == 0:
        print("\nNo trading activity yet.")
        return
    
    # Calculate statistics
    total_transactions = len(transactions)
    buy_count = sum(1 for t in transactions if t['type'] == 'BUY')
    sell_count = sum(1 for t in transactions if t['type'] == 'SELL')
    
    total_bought = sum(float(t['total_amt']) for t in transactions if t['type'] == 'BUY')
    total_sold = sum(float(t['total_amt']) for t in transactions if t['type'] == 'SELL')
    
    shares_bought = sum(t['no_of_shares'] for t in transactions if t['type'] == 'BUY')
    shares_sold = sum(t['no_of_shares'] for t in transactions if t['type'] == 'SELL')
    
    # Get unique stocks traded
    unique_stocks = set()
    for t in transactions:
        unique_stocks.add(t['ticker_symbol'])
    
    print("\n" + "-"*80)
    print("TRADING STATISTICS")
    print("-"*80)
    print(f"{'Total Transactions:':<30} {total_transactions}")
    print(f"{'Buy Orders:':<30} {buy_count}")
    print(f"{'Sell Orders:':<30} {sell_count}")
    print(f"{'Unique Stocks Traded:':<30} {len(unique_stocks)}")
    
    print("\n" + "-"*80)
    print("VOLUME")
    print("-"*80)
    print(f"{'Total Amount Bought:':<30} ${total_bought:,.2f}")
    print(f"{'Total Amount Sold:':<30} ${total_sold:,.2f}")
    print(f"{'Shares Bought:':<30} {shares_bought:,}")
    print(f"{'Shares Sold:':<30} {shares_sold:,}")
    
    # Most traded stocks
    stock_counts = {}
    for t in transactions:
        symbol = t['ticker_symbol']
        stock_counts[symbol] = stock_counts.get(symbol, 0) + 1
    
    most_traded = sorted(stock_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    
    print("\n" + "-"*80)
    print("MOST TRADED STOCKS")
    print("-"*80)
    for i, (symbol, count) in enumerate(most_traded, 1):
        print(f"{i}. {symbol:<8} - {count} transactions")
    
    print("="*80)


def view_dividend_summary(user_id):
    print("\n" + "="*80)
    print("DIVIDEND SUMMARY")
    print("="*80)
    
    dividends = db_utils.get_user_dividends(user_id)
    
    if not dividends or len(dividends) == 0:
        print("\nNo dividends received yet.")
        return
    
    # Calculate statistics
    total_payments = len(dividends)
    total_amount = sum(float(d['total_dividend_amt']) for d in dividends)
    
    # Dividends by stock
    stock_dividends = {}
    for d in dividends:
        symbol = d['ticker_symbol']
        amount = float(d['total_dividend_amt'])
        
        if symbol not in stock_dividends:
            stock_dividends[symbol] = {
                'count': 0,
                'total': 0.0,
                'company': d['company_name']
            }
        
        stock_dividends[symbol]['count'] += 1
        stock_dividends[symbol]['total'] += amount
    
    print("\n" + "-"*80)
    print("DIVIDEND STATISTICS")
    print("-"*80)
    print(f"{'Total Dividend Payments:':<30} {total_payments}")
    print(f"{'Total Dividends Received:':<30} ${total_amount:,.2f}")
    print(f"{'Average per Payment:':<30} ${total_amount/total_payments:,.2f}")
    print(f"{'Stocks Paying Dividends:':<30} {len(stock_dividends)}")
    
    print("\n" + "-"*80)
    print("DIVIDENDS BY STOCK")
    print("-"*80)
    print(f"\n{'Symbol':<8} {'Company':<35} {'Payments':<10} {'Total':<12}")
    print("-" * 80)
    
    # Sort by total amount
    sorted_stocks = sorted(stock_dividends.items(), key=lambda x: x[1]['total'], reverse=True)
    
    for symbol, data in sorted_stocks:
        company = data['company'][:33]
        count = data['count']
        total = data['total']
        
        print(f"{symbol:<8} {company:<35} {count:<10} ${total:>10.2f}")
    
    print("="*80)


def history_menu(user_data):
    while True:
        print("\n" + "="*80)
        print("HISTORY MENU")
        print("="*80)
        print("\n1. View All Transactions")
        print("2. View Recent Transactions (Last 10)")
        print("3. View All Dividends")
        print("4. View Recent Dividends (Last 10)")
        print("5. View All Activities")
        print("6. View Recent Activities (Last 20)")
        print("7. View Recent Activity Summary")
        print("8. View Trading Summary")
        print("9. View Dividend Summary")
        print("10. Back to Main Menu")
        
        choice = input("\nEnter your choice (1-10): ").strip()
        
        if choice == "1":
            view_transaction_history(user_data['user_id'])
        
        elif choice == "2":
            view_transaction_history(user_data['user_id'], limit=10)
        
        elif choice == "3":
            view_dividend_history(user_data['user_id'])
        
        elif choice == "4":
            view_dividend_history(user_data['user_id'], limit=10)
        
        elif choice == "5":
            view_activity_log(user_data['user_id'])
        
        elif choice == "6":
            view_activity_log(user_data['user_id'], limit=20)
        
        elif choice == "7":
            view_recent_activity(user_data['user_id'])
        
        elif choice == "8":
            view_trading_summary(user_data['user_id'])
        
        elif choice == "10":
            clear_activity_log(user_data['user_id'])
        
        elif choice == "11": 
            break
        
        else:
            print("Invalid choice. Please enter 1-11.")


if __name__ == "__main__":
    # Test transaction history
    print("\n" + "="*80)
    print("Testing Transaction History")
    print("="*80)
    
    print("\nTesting with john_trader (user_id = 1):")
    view_transaction_history(1, limit=5)
    
    print("\n" + "="*80)