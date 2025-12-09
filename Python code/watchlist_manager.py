import db_utils
import config

def view_watchlist(user_id):
    """
    Display user's watchlist with current prices and target status
    
    Args:
        user_id: User ID
    """
    print("\n" + "="*80)
    print("MY WATCHLIST")
    print("="*80)
    
    # Get watchlist
    watchlist = db_utils.get_user_watchlist(user_id)
    
    if not watchlist or len(watchlist) == 0:
        print("\nYour watchlist is empty. Add stocks to monitor!")
        return
    
    print(f"\n{'Symbol':<8} {'Company':<30} {'Target':<12} {'Current':<12} {'Diff':<12} {'Status':<15}")
    print("-" * 80)
    
    for item in watchlist:
        symbol = item['ticker_symbol']
        company = item['company_name'][:28]
        
        # Convert to float for safe operations
        target = float(item['target_price']) if item['target_price'] else None
        current = float(item['current_price'])
        diff = float(item['price_difference']) if item['price_difference'] else None
        status = item['status']
        
        # Format target price (might be NULL)
        target_str = f"${target:.2f}" if target else "N/A"
        diff_str = f"${diff:+.2f}" if diff is not None else "N/A"
        
        print(f"{symbol:<8} {company:<30} {target_str:<12} ${current:<11.2f} {diff_str:<12} {status:<15}")
    
    print("-" * 80)
    print(f"Total watched stocks: {len(watchlist)}")
    print("="*80)


def add_to_watchlist_interactive(user_id):
    """
    Interactive interface for adding stocks to watchlist
    Uses transactional insert for ACID compliance
    
    Args:
        user_id: User ID
    """
    print("\n" + "="*80)
    print("ADD TO WATCHLIST")
    print("="*80)
    
    # Get stock symbol
    symbol = input("\nEnter stock symbol to watch (or 'back' to cancel): ").strip().upper()
    
    if symbol.lower() == 'back':
        return
    
    # Get company information
    company = db_utils.get_company_by_symbol(symbol)
    
    if not company:
        print(f"\n✗ Stock symbol '{symbol}' not found.")
        return
    
    # Convert current_price to float immediately to avoid Decimal issues
    current_price = float(company['current_price'])
    
    # Check if already in watchlist
    watchlist = db_utils.get_user_watchlist(user_id)
    for item in watchlist:
        if item['ticker_symbol'] == symbol:
            print(f"\n✗ {symbol} is already in your watchlist.")
            return
    
    # Display stock information
    print(f"\n{'Company:':<20} {company['company_name']}")
    print(f"{'Sector:':<20} {company['sector_name']}")
    print(f"{'Current Price:':<20} ${current_price:.2f}")
    
    # Get target price (optional)
    target_price_input = input("\nEnter target price (or press Enter to skip): $").strip()
    
    target_price = None
    if target_price_input:
        try:
            target_price = float(target_price_input)
            if target_price <= 0:
                print("\n✗ Target price must be positive")
                return
        except ValueError:
            print("\n✗ Invalid price. Please enter a valid number.")
            return
    
    # Get notes (optional)
    notes = input("Enter notes (optional): ").strip()
    if not notes:
        notes = None
    
    # Confirm
    print("\n" + "-"*80)
    print("WATCHLIST SUMMARY")
    print("-"*80)
    print(f"Stock:         {symbol} - {company['company_name']}")
    print(f"Current Price: ${current_price:.2f}")
    print(f"Target Price:  ${target_price:.2f}" if target_price else "Target Price:  Not set")
    print(f"Notes:         {notes if notes else 'None'}")
    print("-"*80)
    
    confirm = input("\nAdd to watchlist? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("\n✗ Cancelled")
        return
    
    # Add to watchlist with transaction safety
    try:
        success = db_utils.add_to_watchlist(user_id, company['company_id'], target_price, notes)
        
        if success:
            print(f"\n✓ {symbol} added to your watchlist!")
            
            if target_price:
                if current_price <= target_price:
                    print(f"✓ Target price reached! Current price ${current_price:.2f} is at or below target ${target_price:.2f}")
                else:
                    diff = target_price - current_price
                    print(f"  Waiting for ${abs(diff):.2f} drop to reach target")
        else:
            print("\n✗ Failed to add to watchlist. Please try again.")
    
    except Exception as e:
        print(f"\n✗ Error adding to watchlist: {e}")


def remove_from_watchlist_interactive(user_id):
    """
    Interactive interface for removing stocks from watchlist
    Uses transactional delete for ACID compliance
    
    Args:
        user_id: User ID
    """
    print("\n" + "="*80)
    print("REMOVE FROM WATCHLIST")
    print("="*80)
    
    # Get watchlist
    watchlist = db_utils.get_user_watchlist(user_id)
    
    if not watchlist or len(watchlist) == 0:
        print("\nYour watchlist is empty.")
        return
    
    # Display watchlist
    print("\nYour Watchlist:")
    print(f"\n{'#':<4} {'Symbol':<8} {'Company':<35} {'Current Price':<15}")
    print("-" * 80)
    
    for i, item in enumerate(watchlist, 1):
        current_price = float(item['current_price'])
        print(f"{i:<4} {item['ticker_symbol']:<8} {item['company_name'][:33]:<35} ${current_price:>12.2f}")
    
    print("-" * 80)
    
    # Get stock to remove
    symbol = input("\nEnter stock symbol to remove (or 'back' to cancel): ").strip().upper()
    
    if symbol.lower() == 'back':
        return
    
    # Find stock in watchlist
    company_id = None
    company_name = None
    
    for item in watchlist:
        if item['ticker_symbol'] == symbol:
            company_id = item['company_id']
            company_name = item['company_name']
            break
    
    if not company_id:
        print(f"\n✗ {symbol} is not in your watchlist.")
        return
    
    # Confirm removal
    confirm = input(f"\nRemove {symbol} - {company_name} from watchlist? (yes/no): ").strip().lower()
    
    if confirm not in ['yes', 'y']:
        print("\n✗ Cancelled")
        return
    
    # Remove from watchlist with transaction safety
    try:
        success = db_utils.remove_from_watchlist(user_id, company_id)

        if success:
            print(f"\n✓ {symbol} removed from your watchlist")
        else:
            print("\n✗ Failed to remove from watchlist. Please try again.")
    
    except Exception as e:
        print(f"\n✗ Error removing from watchlist: {e}")


def update_watchlist_target_interactive(user_id):
    """
    Interactive interface for updating target price in watchlist
    Uses explicit transaction (DELETE + INSERT) for ACID compliance
    
    Args:
        user_id: User ID
    """
    print("\n" + "="*80)
    print("UPDATE TARGET PRICE")
    print("="*80)
    
    # Get watchlist
    watchlist = db_utils.get_user_watchlist(user_id)
    
    if not watchlist or len(watchlist) == 0:
        print("\nYour watchlist is empty.")
        return
    
    # Display watchlist
    print("\nYour Watchlist:")
    print(f"\n{'#':<4} {'Symbol':<8} {'Company':<30} {'Target':<12} {'Current':<12}")
    print("-" * 80)
    
    for i, item in enumerate(watchlist, 1):
        target = float(item['target_price']) if item['target_price'] else None
        current = float(item['current_price'])
        target_str = f"${target:.2f}" if target else "Not set"
        print(f"{i:<4} {item['ticker_symbol']:<8} {item['company_name'][:28]:<30} {target_str:<12} ${current:>10.2f}")
    
    print("-" * 80)
    
    # Get stock symbol
    symbol = input("\nEnter stock symbol to update (or 'back' to cancel): ").strip().upper()
    
    if symbol.lower() == 'back':
        return
    
    # Find stock in watchlist
    company_id = None
    company_name = None
    current_price = None
    old_target = None
    old_notes = None
    
    for item in watchlist:
        if item['ticker_symbol'] == symbol:
            company_id = item['company_id']
            company_name = item['company_name']
            current_price = float(item['current_price'])
            old_target = float(item['target_price']) if item['target_price'] else None
            old_notes = item['notes']
            break
    
    if not company_id:
        print(f"\n✗ {symbol} is not in your watchlist.")
        return
    
    # Display current info
    print(f"\nCurrent Settings for {symbol}:")
    print(f"Target Price: ${old_target:.2f}" if old_target else "Target Price: Not set")
    print(f"Notes: {old_notes if old_notes else 'None'}")
    print(f"Current Market Price: ${current_price:.2f}")
    
    # Get new target price
    new_target_input = input("\nEnter new target price (or press Enter to keep current): $").strip()
    
    new_target = old_target
    if new_target_input:
        try:
            new_target = float(new_target_input)
            if new_target <= 0:
                print("\n✗ Target price must be positive")
                return
        except ValueError:
            print("\n✗ Invalid price. Please enter a valid number.")
            return
    
    # Get new notes
    new_notes_input = input("Enter new notes (or press Enter to keep current): ").strip()
    new_notes = new_notes_input if new_notes_input else old_notes
    
    # Check if anything changed
    if new_target == old_target and new_notes == old_notes:
        print("\n✗ No changes made.")
        return
    
    # Update watchlist entry using explicit transaction
    try:
        with db_utils.get_db_cursor(commit=False) as cursor:
            if not cursor:
                print("\n✗ Database connection failed")
                return
            
            # Start explicit transaction
            cursor.connection.begin()
            
            try:
                # Delete old entry
                cursor.execute(
                    "DELETE FROM WATCHLIST WHERE user_id = %s AND company_id = %s", 
                    (user_id, company_id)
                )
                
                # Insert updated entry
                cursor.execute("""
                    INSERT INTO WATCHLIST (user_id, company_id, target_price, notes)
                    VALUES (%s, %s, %s, %s)
                """, (user_id, company_id, new_target, new_notes))
                
                # Commit transaction
                cursor.connection.commit()
                
                print(f"\n✓ Watchlist updated for {symbol}")
                
                if new_target:
                    if current_price <= new_target:
                        print(f"✓ Target price reached! Current ${current_price:.2f} is at or below target ${new_target:.2f}")
                    else:
                        diff = new_target - current_price
                        print(f"  Waiting for ${abs(diff):.2f} drop to reach target")
            
            except Exception as e:
                # Rollback on error
                cursor.connection.rollback()
                print(f"\n✗ Failed to update: {e}")
    
    except Exception as e:
        print(f"\n✗ Database error: {e}")


def watchlist_menu(user_data):
    """
    Display watchlist menu
    
    Args:
        user_data: Dictionary containing user information
    """
    while True:
        print("\n" + "="*80)
        print("WATCHLIST MENU")
        print("="*80)
        print("\n1. View Watchlist")
        print("2. Add Stock to Watchlist")
        print("3. Remove Stock from Watchlist")
        print("4. Update Target Price")
        print("5. Back to Main Menu")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            view_watchlist(user_data['user_id'])
        
        elif choice == "2":
            add_to_watchlist_interactive(user_data['user_id'])
        
        elif choice == "3":
            remove_from_watchlist_interactive(user_data['user_id'])
        
        elif choice == "4":
            update_watchlist_target_interactive(user_data['user_id'])
        
        elif choice == "5":
            break
        
        else:
            print("Invalid choice. Please enter 1-5.")


if __name__ == "__main__":
    # Test watchlist manager
    print("\n" + "="*80)
    print("Testing Watchlist Manager")
    print("="*80)
    
    print("\nThis module requires a logged-in user.")
    print("Run main.py to test watchlist functionality.")
    
    print("\n" + "="*80)