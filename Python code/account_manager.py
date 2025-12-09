import db_utils
import config

def view_account_summary(user_data):
    """
    Display account summary with balance and portfolio value
    
    Args:
        user_data: Dictionary containing user information
    """
    print("\n" + "="*80)
    print("ACCOUNT SUMMARY")
    print("="*80)
    
    # Get current account information
    account = db_utils.get_user_account(user_data['user_id'])
    
    if not account:
        print("Error: Could not retrieve account information")
        return
    
    # Get portfolio summary
    portfolio_summary = db_utils.get_portfolio_summary(user_data['user_id'])
    
    # Calculate total account value - CONVERT ALL TO FLOAT
    cash_balance = float(account['cash_balance'])
    portfolio_value = float(portfolio_summary['current_value'])
    total_value = cash_balance + portfolio_value
    
    print(f"\n{'Account Holder:':<25} {user_data['full_name']}")
    print(f"{'Username:':<25} {user_data['username']}")
    print(f"{'Account Number:':<25} {account['account_number']}")
    print(f"{'Account Type:':<25} {account['account_type']}")
    
    print("\n" + "-"*80)
    print("BALANCES")
    print("-"*80)
    print(f"{'Cash Balance:':<25} ${cash_balance:>15,.2f}")
    print(f"{'Portfolio Value:':<25} ${portfolio_value:>15,.2f}")
    print(f"{'Total Account Value:':<25} ${total_value:>15,.2f}")
    
    if portfolio_summary['total_stocks'] > 0:
        print("\n" + "-"*80)
        print("PORTFOLIO PERFORMANCE")
        print("-"*80)
        print(f"{'Total Stocks:':<25} {portfolio_summary['total_stocks']:>15}")
        print(f"{'Amount Invested:':<25} ${float(portfolio_summary['total_invested']):>15,.2f}")
        print(f"{'Unrealized P/L:':<25} ${float(portfolio_summary['total_profit_loss']):>15,.2f}")
        print(f"{'Overall Return:':<25} {float(portfolio_summary['total_return_pct']):>14.2f}%")
    
    print("="*80)
    
    # Update user_data with current balance
    user_data['cash_balance'] = cash_balance


def deposit_cash_interactive(user_data):
    """
    Interactive interface for depositing cash
    
    Args:
        user_data: Dictionary containing user information
    """
    print("\n" + "="*80)
    print("DEPOSIT CASH")
    print("="*80)
    
    # Get current balance
    account = db_utils.get_user_account(user_data['user_id'])
    if not account:
        print("Error: Could not retrieve account information")
        return
    
    current_balance = float(account['cash_balance'])
    print(f"\nCurrent Balance: ${current_balance:,.2f}")
    
    # Get deposit amount
    try:
        amount_input = input("\nEnter amount to deposit (or 'back' to cancel): $").strip()
        
        if amount_input.lower() == 'back':
            return
        
        amount = float(amount_input)
        
        if amount < config.MIN_TRANSACTION_AMOUNT:
            print(f"\n✗ Minimum deposit amount is ${config.MIN_TRANSACTION_AMOUNT:.2f}")
            return
        
        if amount <= 0:
            print("\n✗ Deposit amount must be positive")
            return
        
    except ValueError:
        print("\n✗ Invalid amount. Please enter a valid number.")
        return
    
    # Confirm deposit
    new_balance = current_balance + amount
    
    print("\n" + "-"*80)
    print("DEPOSIT SUMMARY")
    print("-"*80)
    print(f"Deposit Amount:  ${amount:,.2f}")
    print(f"Current Balance: ${current_balance:,.2f}")
    print(f"New Balance:     ${new_balance:,.2f}")
    print("-"*80)
    
    confirm = input("\nConfirm deposit? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("\n✗ Deposit cancelled")
        return
    
    try:
        success, message, results = db_utils.sp_deposit_cash(user_data['user_id'], amount)
        
        if success and results:
            updated_balance = float(results[0]['cash_balance'])
            
            print(f"\n✓ Deposit successful!")
            print(f"✓ New Balance: ${updated_balance:,.2f}")
            
            # Log deposit activity
            db_utils.log_user_activity(
                user_data['user_id'], 
                'DEPOSIT', 
                f"Deposited ${amount:,.2f}",
                amount
            )
            
            # Update user_data
            user_data['cash_balance'] = updated_balance
        else:
            print(f"\n✗ Deposit failed: {message}")
    
    except Exception as e:
        print(f"\n✗ Deposit failed: {e}")


def withdraw_cash_interactive(user_data):
    """
    Interactive interface for withdrawing cash
    
    Args:
        user_data: Dictionary containing user information
    """
    print("\n" + "="*80)
    print("WITHDRAW CASH")
    print("="*80)
    
    # Get current balance
    account = db_utils.get_user_account(user_data['user_id'])
    if not account:
        print("Error: Could not retrieve account information")
        return
    
    current_balance = float(account['cash_balance'])
    print(f"\nCurrent Balance: ${current_balance:,.2f}")
    
    if current_balance <= 0:
        print("\n✗ Insufficient funds. Your balance is $0.00")
        return
    
    # Get withdrawal amount
    try:
        amount_input = input("\nEnter amount to withdraw (or 'back' to cancel): $").strip()
        
        if amount_input.lower() == 'back':
            return
        
        amount = float(amount_input)
        
        if amount < config.MIN_TRANSACTION_AMOUNT:
            print(f"\n✗ Minimum withdrawal amount is ${config.MIN_TRANSACTION_AMOUNT:.2f}")
            return
        
        if amount <= 0:
            print("\n✗ Withdrawal amount must be positive")
            return
        
        if amount > current_balance:
            print(f"\n✗ Insufficient funds. You can withdraw up to ${current_balance:,.2f}")
            return
        
    except ValueError:
        print("\n✗ Invalid amount. Please enter a valid number.")
        return
    
    # Confirm withdrawal
    new_balance = current_balance - amount
    
    print("\n" + "-"*80)
    print("WITHDRAWAL SUMMARY")
    print("-"*80)
    print(f"Withdrawal Amount: ${amount:,.2f}")
    print(f"Current Balance:   ${current_balance:,.2f}")
    print(f"New Balance:       ${new_balance:,.2f}")
    print("-"*80)
    
    confirm = input("\nConfirm withdrawal? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("\n✗ Withdrawal cancelled")
        return
    
    # Execute withdrawal using STORED PROCEDURE
    try:
        success, message, results = db_utils.sp_withdraw_cash(user_data['user_id'], amount)
        
        if success and results:
            updated_balance = float(results[0]['cash_balance'])
            
            print(f"\n✓ Withdrawal successful!")
            print(f"✓ New Balance: ${updated_balance:,.2f}")
            
            # Log withdrawal activity
            db_utils.log_user_activity(
                user_data['user_id'], 
                'WITHDRAW', 
                f"Withdrew ${amount:,.2f}",
                amount
            )
            
            # Update user_data
            user_data['cash_balance'] = updated_balance
        else:
            print(f"\n✗ Withdrawal failed: {message}")
    
    except Exception as e:
        print(f"\n✗ Withdrawal failed: {e}")   


def view_account_details(user_data):
    """
    Display detailed account information
    
    Args:
        user_data: Dictionary containing user information
    """
    print("\n" + "="*80)
    print("ACCOUNT DETAILS")
    print("="*80)
    
    account = db_utils.get_user_account(user_data['user_id'])
    
    if not account:
        print("Error: Could not retrieve account information")
        return
    
    print(f"\n{'Field':<25} {'Value':<50}")
    print("-" * 80)
    print(f"{'User ID:':<25} {user_data['user_id']}")
    print(f"{'Username:':<25} {user_data['username']}")
    print(f"{'Full Name:':<25} {user_data['full_name']}")
    print(f"{'Account Number:':<25} {account['account_number']}")
    print(f"{'Account Type:':<25} {account['account_type']}")
    print(f"{'Cash Balance:':<25} ${float(account['cash_balance']):,.2f}")
    print(f"{'Account Created:':<25} {account['created_at']}")
    print(f"{'Last Updated:':<25} {account['last_updated']}")
    print("="*80)


def account_menu(user_data):
    """
    Display account management menu
    
    Args:
        user_data: Dictionary containing user information
    """
    while True:
        print("\n" + "="*80)
        print("ACCOUNT MENU")
        print("="*80)
        print("\n1. View Account Summary")
        print("2. View Account Details")
        print("3. Deposit Cash")
        print("4. Withdraw Cash")
        print("5. Back to Main Menu")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            view_account_summary(user_data)
        
        elif choice == "2":
            view_account_details(user_data)
        
        elif choice == "3":
            deposit_cash_interactive(user_data)
        
        elif choice == "4":
            withdraw_cash_interactive(user_data)
        
        elif choice == "5":
            break
        
        else:
            print("Invalid choice. Please enter 1-5.")


if __name__ == "__main__":
    # Test account manager
    print("\n" + "="*80)
    print("Testing Account Manager")
    print("="*80)
    
    print("\nThis module requires a logged-in user.")
    print("Run main.py to test account management functionality.")
    
    print("\n" + "="*80)