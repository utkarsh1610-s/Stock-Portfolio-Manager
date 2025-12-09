import db_utils
import config

def buy_stock_interactive(user_data):
    """
    Interactive interface for buying stocks
    Uses stored procedure for ACID compliance
    
    Args:
        user_data: Dictionary containing user information
    """
    print("\n" + "="*80)
    print("BUY STOCK")
    print("="*80)
    
    # Display current cash balance
    account = db_utils.get_user_account(user_data['user_id'])
    if not account:
        print("Error: Could not retrieve account information")
        return
    
    cash_balance = float(account['cash_balance'])
    print(f"\nAvailable Cash: ${cash_balance:,.2f}")
    
    # Get stock symbol
    symbol = input("\nEnter stock symbol (or 'back' to cancel): ").strip().upper()
    
    if symbol.lower() == 'back':
        return
    
    # Get company information
    company = db_utils.get_company_by_symbol(symbol)
    
    if not company:
        print(f"\n✗ Stock symbol '{symbol}' not found.")
        print("Tip: Search for stocks in the Browse Stocks menu")
        return
    
    # Convert Decimal to float to avoid type errors
    current_price = float(company['current_price'])
    market_cap = float(company['market_cap']) if company['market_cap'] else 0
    
    # Display stock information
    print(f"\n{'Company:':<20} {company['company_name']}")
    print(f"{'Sector:':<20} {company['sector_name']}")
    print(f"{'Current Price:':<20} ${current_price:.2f}")
    print(f"{'Market Cap:':<20} ${market_cap:,.0f}")
    
    # Calculate maximum affordable shares
    max_shares = int(cash_balance / current_price)
    print(f"\nYou can afford up to {max_shares} shares")
    
    if max_shares == 0:
        print("\n✗ Insufficient funds to buy even 1 share.")
        print(f"Deposit at least ${current_price - cash_balance:.2f} more to buy this stock.")
        return
    
    # Get quantity
    try:
        quantity_input = input(f"\nEnter quantity to buy (1-{max_shares}): ").strip()
        
        if quantity_input.lower() == 'back':
            return
        
        quantity = int(quantity_input)
        
        if quantity <= 0:
            print("\n✗ Quantity must be positive")
            return
        
        if quantity > max_shares:
            print(f"\n✗ You can only afford {max_shares} shares with your current balance")
            return
        
        if quantity > config.MAX_SHARES_PER_TRANSACTION:
            print(f"\n✗ Maximum {config.MAX_SHARES_PER_TRANSACTION} shares per transaction")
            return
        
    except ValueError:
        print("\n✗ Invalid quantity. Please enter a number.")
        return
    
    # Calculate total cost
    total_cost = quantity * current_price
    
    # Confirm purchase
    print("\n" + "-"*80)
    print("PURCHASE SUMMARY")
    print("-"*80)
    print(f"Stock:           {symbol} - {company['company_name']}")
    print(f"Quantity:        {quantity} shares")
    print(f"Price per share: ${current_price:.2f}")
    print(f"Total Cost:      ${total_cost:.2f}")
    print(f"Remaining Balance: ${cash_balance - total_cost:.2f}")
    print("-"*80)
    
    confirm = input("\nConfirm purchase? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("\n✗ Purchase cancelled")
        return
    
    # Execute purchase using STORED PROCEDURE (ACID-compliant)
    try:
        # Call the buy_stock stored procedure
        results = db_utils.call_procedure('buy_stock', 
                                         (user_data['user_id'], 
                                          company['company_id'], 
                                          quantity))
        
        if results:
            # Procedure executed successfully
            message = results[0].get('message', 'Stock purchased successfully')
            amount_paid = float(results[0].get('amount_paid', total_cost))
            
            print(f"\n✓ {message}")
            print(f"✓ Amount paid: ${amount_paid:,.2f}")
            
            # Log buy activity
            db_utils.log_user_activity(
                user_data['user_id'], 
                'BUY', 
                f"Bought {quantity} shares of {symbol} @ ${current_price:.2f}",
                amount_paid
            )
            
            # Update user's cash balance in memory
            updated_account = db_utils.get_user_account(user_data['user_id'])
            if updated_account:
                user_data['cash_balance'] = float(updated_account['cash_balance'])
            
            # Check if it's a new position or addition
            portfolio = db_utils.get_user_portfolio(user_data['user_id'])
            for holding in portfolio:
                if holding['ticker_symbol'] == symbol:
                    total_shares = holding['qty_stocks_owned']
                    print(f"✓ Current position: {total_shares} shares of {symbol}")
                    break
        else:
            print("\n✗ Purchase failed. Please try again.")
    
    except Exception as e:
        print(f"\n✗ Purchase failed: {e}")
        # Transaction automatically rolled back by stored procedure


def sell_stock_interactive(user_data):
    """
    Interactive interface for selling stocks
    Uses stored procedure for ACID compliance
    
    Args:
        user_data: Dictionary containing user information
    """
    print("\n" + "="*80)
    print("SELL STOCK")
    print("="*80)
    
    # Get user's portfolio
    portfolio = db_utils.get_user_portfolio(user_data['user_id'])
    
    if not portfolio or len(portfolio) == 0:
        print("\nYou don't own any stocks to sell.")
        return
    
    # Display current holdings
    print("\nYour Current Holdings:")
    print(f"\n{'#':<4} {'Symbol':<8} {'Company':<30} {'Qty':<8} {'Current Price':<15}")
    print("-" * 80)
    
    for i, holding in enumerate(portfolio, 1):
        current = float(holding['current_price'])
        print(f"{i:<4} {holding['ticker_symbol']:<8} {holding['company_name'][:28]:<30} {holding['qty_stocks_owned']:<8} ${current:>12.2f}")
    
    print("-" * 80)
    
    # Get stock to sell
    symbol = input("\nEnter stock symbol to sell (or 'back' to cancel): ").strip().upper()
    
    if symbol.lower() == 'back':
        return
    
    # Find the stock in portfolio
    holding = None
    for h in portfolio:
        if h['ticker_symbol'] == symbol:
            holding = h
            break
    
    if not holding:
        print(f"\n✗ You don't own any shares of {symbol}")
        return
    
    # Convert Decimal to float
    current_price = float(holding['current_price'])
    avg_buy_price = float(holding['avg_buy_price'])
    current_value = float(holding['current_value'])
    unrealized_pl = float(holding['unrealized_profit_loss'])
    pl_pct = float(holding['profit_loss_percentage'])
    
    # Display holding details
    print(f"\n{'Company:':<20} {holding['company_name']}")
    print(f"{'Shares Owned:':<20} {holding['qty_stocks_owned']}")
    print(f"{'Average Buy Price:':<20} ${avg_buy_price:.2f}")
    print(f"{'Current Price:':<20} ${current_price:.2f}")
    print(f"{'Current Value:':<20} ${current_value:.2f}")
    print(f"{'Profit/Loss:':<20} ${unrealized_pl:+.2f} ({pl_pct:+.2f}%)")
    
    # Get quantity to sell
    try:
        quantity_input = input(f"\nEnter quantity to sell (1-{holding['qty_stocks_owned']}): ").strip()
        
        if quantity_input.lower() == 'back':
            return
        
        quantity = int(quantity_input)
        
        if quantity <= 0:
            print("\n✗ Quantity must be positive")
            return
        
        if quantity > holding['qty_stocks_owned']:
            print(f"\n✗ You only own {holding['qty_stocks_owned']} shares")
            return
        
    except ValueError:
        print("\n✗ Invalid quantity. Please enter a number.")
        return
    
    # Calculate sale proceeds
    proceeds = quantity * current_price
    cost_basis = quantity * avg_buy_price
    profit_loss = proceeds - cost_basis
    
    # Confirm sale
    print("\n" + "-"*80)
    print("SALE SUMMARY")
    print("-"*80)
    print(f"Stock:          {symbol} - {holding['company_name']}")
    print(f"Quantity:       {quantity} shares")
    print(f"Price per share: ${current_price:.2f}")
    print(f"Total Proceeds: ${proceeds:.2f}")
    print(f"Cost Basis:     ${cost_basis:.2f}")
    print(f"Profit/Loss:    ${profit_loss:+.2f}")
    
    account = db_utils.get_user_account(user_data['user_id'])
    new_balance = float(account['cash_balance']) + proceeds
    print(f"New Balance:    ${new_balance:.2f}")
    print("-"*80)
    
    confirm = input("\nConfirm sale? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("\n✗ Sale cancelled")
        return
    
    # Execute sale using STORED PROCEDURE (ACID-compliant)
    try:
        # Get company info for the procedure call
        company = db_utils.get_company_by_symbol(symbol)
        
        # Call the sell_stock stored procedure
        results = db_utils.call_procedure('sell_stock', 
                                         (user_data['user_id'], 
                                          company['company_id'], 
                                          quantity))
        
        if results:
            # Procedure executed successfully
            message = results[0].get('message', 'Stock sold successfully')
            amount_received = float(results[0].get('amount_received', proceeds))
            
            print(f"\n✓ {message}")
            print(f"✓ Amount received: ${amount_received:,.2f}")
            
            # Log sell activity
            db_utils.log_user_activity(
                user_data['user_id'], 
                'SELL', 
                f"Sold {quantity} shares of {symbol} @ ${current_price:.2f}",
                amount_received
            )
            
            # Update user's cash balance in memory
            updated_account = db_utils.get_user_account(user_data['user_id'])
            if updated_account:
                user_data['cash_balance'] = float(updated_account['cash_balance'])
            
            # Check if position was fully closed or partial
            if quantity == holding['qty_stocks_owned']:
                print(f"✓ All shares of {symbol} sold. Position closed.")
            else:
                remaining = holding['qty_stocks_owned'] - quantity
                print(f"✓ Partial sale completed. {remaining} shares of {symbol} remaining.")
        else:
            print("\n✗ Sale failed. Please try again.")
    
    except Exception as e:
        print(f"\n✗ Sale failed: {e}")
        # Transaction automatically rolled back by stored procedure


def browse_all_stocks():
    """
    Browse all available stocks
    """
    print("\n" + "="*80)
    print("BROWSE ALL STOCKS")
    print("="*80)
    
    companies = db_utils.get_all_companies()
    
    if not companies or len(companies) == 0:
        print("\nNo stocks available. Please run initialize_companies.py first.")
        return
    
    print(f"\nTotal stocks available: {len(companies)}")
    print(f"\n{'Symbol':<8} {'Company':<40} {'Sector':<20} {'Price':<12}")
    print("-" * 80)
    
    # Display in pages
    page_size = 20
    start = 0
    
    while start < len(companies):
        end = min(start + page_size, len(companies))
        
        for company in companies[start:end]:
            symbol = company['ticker_symbol']
            name = company['company_name'][:38]
            sector = company['sector_name'][:18]
            price = float(company['current_price'])
            
            print(f"{symbol:<8} {name:<40} {sector:<20} ${price:>10.2f}")
        
        start = end
        
        if start < len(companies):
            more = input(f"\nShowing {start}/{len(companies)}. Press Enter for more or 'q' to quit: ").strip().lower()
            if more == 'q':
                break
            print()
    
    print("-" * 80)


def search_stocks():
    """
    Search for stocks by symbol or name
    """
    print("\n" + "="*80)
    print("SEARCH STOCKS")
    print("="*80)
    
    search_term = input("\nEnter stock symbol or company name: ").strip()
    
    if not search_term:
        print("✗ Please enter a search term")
        return
    
    companies = db_utils.search_companies(search_term)
    
    if not companies or len(companies) == 0:
        print(f"\n✗ No stocks found matching '{search_term}'")
        return
    
    print(f"\nFound {len(companies)} result(s):")
    print(f"\n{'Symbol':<8} {'Company':<40} {'Sector':<20} {'Price':<12}")
    print("-" * 80)
    
    for company in companies:
        symbol = company['ticker_symbol']
        name = company['company_name'][:38]
        sector = company['sector_name'][:18]
        price = float(company['current_price'])
        
        print(f"{symbol:<8} {name:<40} {sector:<20} ${price:>10.2f}")
    
    print("-" * 80)


def trading_menu(user_data):
    """
    Display trading menu
    
    Args:
        user_data: Dictionary containing user information
    """
    while True:
        print("\n" + "="*80)
        print("TRADING MENU")
        print("="*80)
        print("\n1. Buy Stock")
        print("2. Sell Stock")
        print("3. Browse All Stocks")
        print("4. Search Stocks")
        print("5. Back to Main Menu")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            buy_stock_interactive(user_data)
        
        elif choice == "2":
            sell_stock_interactive(user_data)
        
        elif choice == "3":
            browse_all_stocks()
        
        elif choice == "4":
            search_stocks()
        
        elif choice == "5":
            break
        
        else:
            print("Invalid choice. Please enter 1-5.")


if __name__ == "__main__":
    # Test trading module
    print("\n" + "="*80)
    print("Testing Trading Module")
    print("="*80)
    
    print("\nThis module requires a logged-in user.")
    print("Run main.py to test trading functionality.")
    
    print("\n" + "="*80)