import threading
import time
from datetime import datetime
import sys
import config
import db_utils
import auth
import portfolio_manager
import trading
import account_manager
import watchlist_manager
import transaction_history
import price_updater
import dividend_generator

# Global flag to control background services
services_running = True


def start_background_services():
    
    # Create background threads
    # daemon=True means threads will stop when main program exits
    price_thread = threading.Thread(
        target=price_updater.auto_update_loop,
        daemon=True,
        name="PriceUpdater"
    )
    
    dividend_thread = threading.Thread(
        target=dividend_generator.auto_generate_loop,
        daemon=True,
        name="DividendGenerator"
    )
    
    # Start the threads
    price_thread.start()
    dividend_thread.start()
    
    # Give services a moment to initialize
    time.sleep(1)
    
    print("\n✓ Background services started successfully!")
    print("="*80)


def display_main_menu(user_data):
    # Refresh account balance from database
    account = db_utils.get_user_account(user_data['user_id'])
    if account:
        user_data['cash_balance'] = float(account['cash_balance'])
    
    print("\n" + "="*80)
    print(f"PORTFOLIO MANAGEMENT SYSTEM")
    print("="*80)
    print(f"Welcome, {user_data['full_name']}!")
    print(f"Account: {user_data['account_number']} | Cash Balance: ${user_data['cash_balance']:,.2f}")
    print("="*80)
    
    print("\n📊 PORTFOLIO")
    print("  1. View My Portfolio")
    print("  2. View Sector Analysis")
    print("  3. View Top/Bottom Performers")
    
    print("\n💰 TRADING")
    print("  4. Buy Stock")
    print("  5. Sell Stock")
    print("  6. Browse All Stocks")
    print("  7. Search Stocks")
    
    print("\n💳 ACCOUNT")
    print("  8. View Account Summary")
    print("  9. Deposit Cash")
    print("  10. Withdraw Cash")
    
    print("\n👁️ WATCHLIST")
    print("  11. View Watchlist")
    print("  12. Add to Watchlist")
    print("  13. Remove from Watchlist")
    
    print("\n📜 HISTORY")
    print("  14. View Transaction History")
    print("  15. View Dividend History")
    print("  16. View Trading Summary")
    print("  17. View Activity Log")
    print("  18. Clear Activity Log")
    
    print("\n⚙️ OTHER")
    print("  19. Refresh Account Info")
    print("  20. Logout")
    print("  21. Exit")


def main_application_loop(user_data):
    while True:
        display_main_menu(user_data)
        
        choice = input("\nEnter your choice (1-21): ").strip()
        
        # Portfolio Options (1-3)
        if choice == "1":
            portfolio_manager.view_portfolio(user_data['user_id'])
        
        elif choice == "2":
            portfolio_manager.view_sector_analysis(user_data['user_id'])
        
        elif choice == "3":
            print("\n1. View Top 5 Performers")
            print("2. View Bottom 5 Performers")
            sub_choice = input("Enter choice: ").strip()
            if sub_choice == "1":
                portfolio_manager.view_top_performers(user_data['user_id'])
            elif sub_choice == "2":
                portfolio_manager.view_bottom_performers(user_data['user_id'])
        
        # Trading Options (4-7)
        elif choice == "4":
            trading.buy_stock_interactive(user_data)
        
        elif choice == "5":
            trading.sell_stock_interactive(user_data)
        
        elif choice == "6":
            trading.browse_all_stocks()
        
        elif choice == "7":
            trading.search_stocks()
        
        # Account Options (8-10)
        elif choice == "8":
            account_manager.view_account_summary(user_data)
        
        elif choice == "9":
            account_manager.deposit_cash_interactive(user_data)
        
        elif choice == "10":
            account_manager.withdraw_cash_interactive(user_data)
        
        # Watchlist Options (11-13)
        elif choice == "11":
            watchlist_manager.view_watchlist(user_data['user_id'])
        
        elif choice == "12":
            watchlist_manager.add_to_watchlist_interactive(user_data['user_id'])
        
        elif choice == "13":
            watchlist_manager.remove_from_watchlist_interactive(user_data['user_id'])
        
        # History Options (14-17)
        elif choice == "14":
            print("\n1. View All Transactions")
            print("2. View Recent Transactions (Last 10)")
            sub_choice = input("Enter choice: ").strip()
            if sub_choice == "1":
                transaction_history.view_transaction_history(user_data['user_id'])
            elif sub_choice == "2":
                transaction_history.view_transaction_history(user_data['user_id'], limit=10)
        
        elif choice == "15":
            print("\n1. View All Dividends")
            print("2. View Recent Dividends (Last 10)")
            sub_choice = input("Enter choice: ").strip()
            if sub_choice == "1":
                transaction_history.view_dividend_history(user_data['user_id'])
            elif sub_choice == "2":
                transaction_history.view_dividend_history(user_data['user_id'], limit=10)
        
        elif choice == "16":
            transaction_history.view_trading_summary(user_data['user_id'])
        
        elif choice == "17":
            # View Activity Log
            activities = db_utils.get_user_activity(user_data['user_id'], limit=20)
            
            if not activities or len(activities) == 0:
                print("\nNo activity log entries found.")
            else:
                print("\n" + "="*80)
                print("USER ACTIVITY LOG")
                print("="*80)
                print(f"\n{'Timestamp':<20} {'Type':<15} {'Description':<40} {'Amount':<12}")
                print("-" * 80)
                
                for activity in activities:
                    timestamp = str(activity['activity_timestamp'])
                    activity_type = activity['activity_type']
                    description = activity['activity_description'][:38] if activity['activity_description'] else 'N/A'
                    amount = f"${float(activity['activity_amount']):.2f}" if activity['activity_amount'] else "N/A"
                    
                    print(f"{timestamp:<20} {activity_type:<15} {description:<40} {amount:<12}")
                
                print("-" * 80)
                print(f"Showing last {len(activities)} activities")
                print("="*80)

        elif choice == "18":
            transaction_history.clear_activity_log(user_data['user_id'])
        
        # Other Options (19-21)
        elif choice == "19":
            # Refresh account info from database
            account = db_utils.get_user_account(user_data['user_id'])
            if account:
                user_data['cash_balance'] = float(account['cash_balance'])
                print("\n✓ Account information refreshed!")
                print(f"Current Cash Balance: ${user_data['cash_balance']:,.2f}")
            else:
                print("\n✗ Failed to refresh account information")
        
        elif choice == "20":
            # Logout
            db_utils.log_user_activity(user_data['user_id'], 'LOGOUT', f"User {user_data['username']} logged out")
            print(f"\n✓ Logged out successfully. Goodbye, {user_data['full_name']}!")
            return "logout"
        
        elif choice == "21":
            # Exit application
            print(f"\n✓ Thank you for using Stock Portfolio Management System!")
            print(f"Goodbye, {user_data['full_name']}!")
            return "exit"
        
        else:
            print("\n✗ Invalid choice. Please enter a number between 1 and 21.")
        
        # Pause before showing menu again
        input("\nPress Enter to continue...")


def display_welcome_screen():
    """
    Display welcome screen with system information
    """
    print("\n" + "="*80)
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║             STOCK PORTFOLIO MANAGEMENT SYSTEM                                 ║")
    print("║                                                                               ║")
    print("║             CS 5200 - Database Management Systems                             ║")
    print("║             Author: Utkarsh Saraogi                                           ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    print("="*80)
    
    print("\nSYSTEM FEATURES:")
    print("  ✓ Multi-user authentication with secure password hashing")
    print("  ✓ Real-time stock prices")
    print("  ✓ Complete portfolio management with profit/loss tracking")
    print("  ✓ Stock trading (buy/sell) with balance validation")
    print("  ✓ Automatic dividend generation every 2-3 minutes")
    print("  ✓ Automatic price updates every 3 minutes")
    print("  ✓ Watchlist with target price monitoring")
    print("  ✓ Complete transaction and dividend history")
    print("  ✓ Sector analysis and portfolio diversification")
    
    print("\n" + "="*80)


def check_prerequisites():
    print("\nCHECKING PREREQUISITES...")
    print("-"*80)
    
    # Check 1: Database connection
    print("1. Testing database connection...", end=" ")
    if not db_utils.test_connection():
        print("✗ FAILED")
        print("\n   Please check:")
        print("   - MySQL is running")
        print("   - Database credentials in config.py are correct")
        print("   - Database 'stock_portfolio_db' exists")
        return False
    print("✓ PASSED")
    
    # Check 2: Check if companies exist
    print("2. Checking if companies are populated...", end=" ")
    companies = db_utils.get_all_companies()
    if not companies or len(companies) == 0:
        print("✗ FAILED")
        print("\n   No companies found in database.")
        print("   Please run: python initialize_companies.py")
        return False
    print(f"✓ PASSED ({len(companies)} companies found)")
    
    # Check 3: Check if demo users exist
    demo_user = db_utils.get_user_by_username('john_trader')
    
    print("-"*80)
    print("✓ All critical checks passed!")
    
    return True


def main():
    # Display welcome screen
    display_welcome_screen()
    
    # Check prerequisites
    if not check_prerequisites():
        print("\n✗ Prerequisites check failed. Please fix the issues above and try again.")
        sys.exit(1)
    
    # Start background services
    start_background_services()
    
    # Main application loop
    while True:
        # Show login/register menu
        user_data = auth.display_login_menu()
        
        if user_data is None:
            # User chose to exit from login menu
            print("\n" + "="*80)
            print("Thank you for using Stock Portfolio Management System!")
            print("="*80)
            break
        
        # User successfully logged in, enter main application loop
        result = main_application_loop(user_data)
        
        if result == "exit":
            # User chose to exit from main menu
            print("\n" + "="*80)
            print("Application closed successfully.")
            print("="*80)
            break
        # If result == "logout", loop continues and shows login menu again


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n" + "="*80)
        print("Application interrupted by user (Ctrl+C)")
        print("="*80)
        print("\nBackground services stopped.")
        print("Thank you for using Stock Portfolio Management System!")
        sys.exit(0)
    except Exception as e:
        print("\n\n" + "="*80)
        print("CRITICAL ERROR")
        print("="*80)
        print(f"An unexpected error occurred: {e}")
        print("\nPlease check:")
        print("  - Database connection")
        print("  - All required files are present")
        print("  - config.py is properly configured")
        print("="*80)
        sys.exit(1)