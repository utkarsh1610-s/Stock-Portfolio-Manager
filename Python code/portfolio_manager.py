import db_utils
import config

def view_portfolio(user_id):
    """
    Display user's complete portfolio with profit/loss
    
    Args:
        user_id: User ID
    """
    print("\n" + "="*80)
    print("MY PORTFOLIO")
    print("="*80)
    
    # Get portfolio holdings
    portfolio = db_utils.get_user_portfolio(user_id)
    
    if not portfolio or len(portfolio) == 0:
        print("\nYour portfolio is empty. Buy some stocks to get started!")
        return
    
    # Display holdings
    print(f"\n{'Symbol':<8} {'Company':<25} {'Qty':<6} {'Avg Buy':<10} {'Current':<10} {'Value':<12} {'P/L':<12} {'Return %':<10}")
    print("-" * 80)
    
    for holding in portfolio:
        symbol = holding['ticker_symbol']
        company = holding['company_name'][:23]
        qty = holding['qty_stocks_owned']
        avg_price = holding['avg_buy_price']
        current = holding['current_price']
        value = holding['current_value']
        pl = holding['unrealized_profit_loss']
        pl_pct = holding['profit_loss_percentage']
        
        # Color coding for profit/loss
        pl_symbol = "+" if pl >= 0 else ""
        
        print(f"{symbol:<8} {company:<25} {qty:<6} ${avg_price:<9.2f} ${current:<9.2f} ${value:<11.2f} {pl_symbol}${pl:<10.2f} {pl_pct:>7.2f}%")
    
    # Display summary
    summary = db_utils.get_portfolio_summary(user_id)
    
    print("-" * 80)
    print(f"Total Stocks: {summary['total_stocks']}")
    print(f"Total Invested: ${summary['total_invested']:,.2f}")
    print(f"Current Value: ${summary['current_value']:,.2f}")
    print(f"Total P/L: ${summary['total_profit_loss']:+,.2f} ({summary['total_return_pct']:+.2f}%)")
    print("="*80)


def view_sector_analysis(user_id):
    """
    Display portfolio breakdown by sector
    
    Args:
        user_id: User ID
    """
    print("\n" + "="*80)
    print("SECTOR ANALYSIS")
    print("="*80)
    
    query = """
    SELECT 
        c.sector_name,
        COUNT(DISTINCT c.company_id) as num_stocks,
        SUM(ph.qty_stocks_owned * c.current_price) as sector_value,
        SUM(ph.qty_stocks_owned * ph.avg_buy_price) as sector_invested,
        (SUM(ph.qty_stocks_owned * c.current_price) - SUM(ph.qty_stocks_owned * ph.avg_buy_price)) as sector_profit_loss,
        (SUM(ph.qty_stocks_owned * c.current_price) / 
         (SELECT SUM(qty_stocks_owned * current_price) 
          FROM PORTFOLIO_HOLDINGS ph2 
          JOIN COMPANIES_STOCKS c2 ON ph2.company_id = c2.company_id 
          WHERE ph2.user_id = %s) * 100) as allocation_percentage
    FROM PORTFOLIO_HOLDINGS ph
    JOIN COMPANIES_STOCKS c ON ph.company_id = c.company_id
    WHERE ph.user_id = %s
    GROUP BY c.sector_name
    ORDER BY sector_value DESC
    """

    try:
        results = db_utils.execute_query(query, (user_id, user_id))
    except Exception as e:
        print(f"Error fetching sector analysis: {e}")
        results = []
    
    if not results or len(results) == 0:
        print("\nNo sector data available. Your portfolio is empty.")
        return
    
    print(f"\n{'Sector':<25} {'Stocks':<8} {'Value':<15} {'Invested':<15} {'P/L':<15} {'Allocation %':<12}")
    print("-" * 80)
    
    for sector in results:
        sector_name = sector['sector_name']
        num_stocks = sector['num_stocks']
        value = float(sector['sector_value'])
        invested = float(sector['sector_invested'])
        pl = float(sector['sector_profit_loss'])
        allocation = float(sector['allocation_percentage'])
        
        pl_symbol = "+" if pl >= 0 else ""
        
        print(f"{sector_name:<25} {num_stocks:<8} ${value:<14,.2f} ${invested:<14,.2f} {pl_symbol}${pl:<13,.2f} {allocation:>10.2f}%")
    
    print("="*80)


def view_top_performers(user_id, limit=5):
    """
    Display top performing stocks in portfolio
    
    Args:
        user_id: User ID
        limit: Number of top performers to show
    """
    portfolio = db_utils.get_user_portfolio(user_id)
    
    if not portfolio or len(portfolio) == 0:
        print("\nNo holdings to analyze.")
        return
    
    # Sort by profit/loss percentage
    sorted_portfolio = sorted(portfolio, key=lambda x: x['profit_loss_percentage'], reverse=True)
    
    print("\n" + "="*80)
    print(f"TOP {limit} PERFORMERS")
    print("="*80)
    
    print(f"\n{'Rank':<6} {'Symbol':<8} {'Company':<30} {'Return %':<12} {'P/L Amount':<15}")
    print("-" * 80)
    
    for i, holding in enumerate(sorted_portfolio[:limit], 1):
        symbol = holding['ticker_symbol']
        company = holding['company_name'][:28]
        pl_pct = holding['profit_loss_percentage']
        pl_amt = holding['unrealized_profit_loss']
        
        pl_symbol = "+" if pl_amt >= 0 else ""
        
        print(f"{i:<6} {symbol:<8} {company:<30} {pl_pct:>9.2f}% {pl_symbol}${pl_amt:>12.2f}")
    
    print("="*80)


def view_bottom_performers(user_id, limit=5):
    """
    Display worst performing stocks in portfolio
    
    Args:
        user_id: User ID
        limit: Number of bottom performers to show
    """
    portfolio = db_utils.get_user_portfolio(user_id)
    
    if not portfolio or len(portfolio) == 0:
        print("\nNo holdings to analyze.")
        return
    
    # Sort by profit/loss percentage (ascending)
    sorted_portfolio = sorted(portfolio, key=lambda x: x['profit_loss_percentage'])
    
    print("\n" + "="*80)
    print(f"BOTTOM {limit} PERFORMERS")
    print("="*80)
    
    print(f"\n{'Rank':<6} {'Symbol':<8} {'Company':<30} {'Return %':<12} {'P/L Amount':<15}")
    print("-" * 80)
    
    for i, holding in enumerate(sorted_portfolio[:limit], 1):
        symbol = holding['ticker_symbol']
        company = holding['company_name'][:28]
        pl_pct = holding['profit_loss_percentage']
        pl_amt = holding['unrealized_profit_loss']
        
        print(f"{i:<6} {symbol:<8} {company:<30} {pl_pct:>9.2f}% ${pl_amt:>12.2f}")
    
    print("="*80)


def view_portfolio_menu(user_data):
    """
    Display portfolio management menu
    
    Args:
        user_data: Dictionary containing user information
    """
    while True:
        print("\n" + "="*80)
        print("PORTFOLIO MENU")
        print("="*80)
        print("\n1. View Complete Portfolio")
        print("2. View Sector Analysis")
        print("3. View Top 5 Performers")
        print("4. View Bottom 5 Performers")
        print("5. Portfolio Summary")
        print("6. Back to Main Menu")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == "1":
            view_portfolio(user_data['user_id'])
        
        elif choice == "2":
            view_sector_analysis(user_data['user_id'])
        
        elif choice == "3":
            view_top_performers(user_data['user_id'])
        
        elif choice == "4":
            view_bottom_performers(user_data['user_id'])
        
        elif choice == "5":
            display_portfolio_summary(user_data['user_id'])
        
        elif choice == "6":
            break
        
        else:
            print("Invalid choice. Please enter 1-6.")


def display_portfolio_summary(user_id):
    """
    Display quick portfolio summary
    
    Args:
        user_id: User ID
    """
    summary = db_utils.get_portfolio_summary(user_id)
    account = db_utils.get_user_account(user_id)
    
    print("\n" + "="*80)
    print("PORTFOLIO SUMMARY")
    print("="*80)
    
    if summary['total_stocks'] == 0:
        print("\nYour portfolio is empty.")
    else:
        print(f"\nTotal Stocks Owned:    {summary['total_stocks']}")
        print(f"Total Amount Invested: ${summary['total_invested']:,.2f}")
        print(f"Current Portfolio Value: ${summary['current_value']:,.2f}")
        print(f"Unrealized Profit/Loss: ${summary['total_profit_loss']:+,.2f}")
        print(f"Overall Return:        {summary['total_return_pct']:+.2f}%")
    
    if account:
        cash_balance = float(account['cash_balance'])
        total_account_value = summary['current_value'] + cash_balance
        
        print(f"\nCash Balance:          ${cash_balance:,.2f}")
        print(f"Total Account Value:   ${total_account_value:,.2f}")
    
    print("="*80)


def search_stocks_for_viewing():
    """
    Search and display stock information
    """
    print("\n" + "="*80)
    print("SEARCH STOCKS")
    print("="*80)
    
    search_term = input("\nEnter stock symbol or company name (or 'back' to return): ").strip()
    
    if search_term.lower() == 'back':
        return
    
    companies = db_utils.search_companies(search_term)
    
    if not companies or len(companies) == 0:
        print(f"\nNo stocks found matching '{search_term}'")
        return
    
    print(f"\n{'Symbol':<8} {'Company':<40} {'Sector':<20} {'Price':<12}")
    print("-" * 80)
    
    for company in companies:
        symbol = company['ticker_symbol']
        name = company['company_name'][:38]
        sector = company['sector_name'][:18]
        price = company['current_price']
        
        print(f"{symbol:<8} {name:<40} {sector:<20} ${price:>10.2f}")
    
    print("-" * 80)
    print(f"Found {len(companies)} stock(s)")


if __name__ == "__main__":
    # Test portfolio manager
    print("\n" + "="*80)
    print("Testing Portfolio Manager")
    print("="*80)
    
    # Test with demo user (user_id = 1 is john_trader)
    print("\nTesting with john_trader (user_id = 1):")
    
    view_portfolio(1)
    
    print("\n" + "="*80)