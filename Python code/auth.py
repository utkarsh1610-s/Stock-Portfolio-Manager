import bcrypt
import db_utils
import config

def hash_password(password):
    """
    Hash a password using bcrypt
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password (bytes)
    """
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())


def check_password(password, hashed):
    """
    Verify a password against its hash
    
    Args:
        password: Plain text password to check
        hashed: Stored password hash
        
    Returns:
        True if password matches, False otherwise
    """
    if isinstance(hashed, str):
        hashed = hashed.encode('utf-8')
    return bcrypt.checkpw(password.encode('utf-8'), hashed)


def validate_username(username):
    """
    Validate username format
    
    Args:
        username: Username to validate
        
    Returns:
        (is_valid, error_message)
    """
    if len(username) < config.MIN_USERNAME_LENGTH:
        return False, f"Username must be at least {config.MIN_USERNAME_LENGTH} characters"
    
    if len(username) > config.MAX_USERNAME_LENGTH:
        return False, f"Username must be at most {config.MAX_USERNAME_LENGTH} characters"
    
    if not username.replace('_', '').isalnum():
        return False, "Username can only contain letters, numbers, and underscores"
    
    return True, ""


def validate_password(password):
    """
    Validate password format
    
    Args:
        password: Password to validate
        
    Returns:
        (is_valid, error_message)
    """
    if len(password) < config.MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {config.MIN_PASSWORD_LENGTH} characters"
    
    if len(password) > config.MAX_PASSWORD_LENGTH:
        return False, f"Password must be at most {config.MAX_PASSWORD_LENGTH} characters"
    
    return True, ""


def register_user(username, password, full_name):
    """
    Register a new user
    
    Args:
        username: Desired username
        password: Plain text password
        full_name: User's full name
        
    Returns:
        (success, message, user_id)
    """
    # Validate username
    is_valid, error_msg = validate_username(username)
    if not is_valid:
        return False, error_msg, None
    
    # Validate password
    is_valid, error_msg = validate_password(password)
    if not is_valid:
        return False, error_msg, None
    
    # Check if username already exists
    existing_user = db_utils.get_user_by_username(username)
    if existing_user:
        return False, "Username already exists. Please choose another.", None
    
    # Hash the password
    password_hash = hash_password(password).decode('utf-8')
    
    # Call stored procedure to register user (creates USER and ACCOUNT)
    try:
        with db_utils.get_db_cursor(commit=True) as cursor:
            if not cursor:
                return False, "Database connection failed", None
            
            # Insert user
            cursor.execute("""
                INSERT INTO USER (username, password, full_name)
                VALUES (%s, %s, %s)
            """, (username, password_hash, full_name))
            
            # Get the new user_id
            user_id = cursor.lastrowid
            
            # Generate account number
            account_number = f"ACC{user_id:010d}"
            
            # Create account with $100 initial balance
            cursor.execute("""
                INSERT INTO ACCOUNT (user_id, account_number, cash_balance)
                VALUES (%s, %s, %s)
            """, (user_id, account_number, config.INITIAL_BALANCE))
            
            # Log registration activity
            cursor.execute("""
                INSERT INTO USER_ACTIVITY_LOG (user_id, activity_type, activity_description, activity_amount)
                VALUES (%s, 'REGISTER', %s, %s)
            """, (user_id, f'New user registered: {username}', config.INITIAL_BALANCE))
            
            return True, f"Registration successful! Account: {account_number} | Initial Balance: ${config.INITIAL_BALANCE:.2f}", user_id
            
    except Exception as e:
        return False, f"Registration error: {str(e)}", None


def login_user(username, password):
    """
    Authenticate a user
    
    Args:
        username: Username
        password: Plain text password
        
    Returns:
        (success, message, user_data)
    """
    # Get user from database
    user = db_utils.get_user_by_username(username)
    
    if not user:
        return False, "Invalid username or password", None
    
    # Check password
    if not check_password(password, user['password']):
        return False, "Invalid username or password", None
    
    # Get account information
    account = db_utils.get_user_account(user['user_id'])
    
    # Log login activity
    db_utils.log_user_activity(user['user_id'], 'LOGIN', f"User {username} logged in")
    
    # Prepare user data (don't include password hash)
    user_data = {
        'user_id': user['user_id'],
        'username': user['username'],
        'full_name': user['full_name'],
        'account_number': account['account_number'] if account else None,
        'cash_balance': float(account['cash_balance']) if account else 0.0
    }
    
    return True, "Login successful!", user_data


def display_login_menu():
    """Display login/register menu and handle user choice"""
    print("\n" + "="*60)
    print("STOCK PORTFOLIO MANAGEMENT SYSTEM")
    print("="*60)
    print("\n1. Login")
    print("2. Register New Account")
    print("3. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            return handle_login()
        elif choice == "2":
            return handle_registration()
        elif choice == "3":
            print("\nThank you for using Stock Portfolio Management System!")
            return None
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


def handle_login():
    """Handle the login process"""
    print("\n" + "-"*60)
    print("LOGIN")
    print("-"*60)
    
    max_attempts = 3
    attempts = 0
    
    while attempts < max_attempts:
        username = input("\nUsername (or 'back' to return): ").strip()
        
        if username.lower() == 'back':
            return None
        
        password = input("Password: ").strip()
        
        success, message, user_data = login_user(username, password)
        
        if success:
            print(f"\n✓ {message}")
            print(f"Welcome back, {user_data['full_name']}!")
            return user_data
        else:
            attempts += 1
            remaining = max_attempts - attempts
            print(f"\n✗ {message}")
            if remaining > 0:
                print(f"Attempts remaining: {remaining}")
            else:
                print("Maximum login attempts reached. Returning to main menu.")
                return None
    
    return None


def handle_registration():
    """Handle the registration process"""
    print("\n" + "-"*60)
    print("REGISTER NEW ACCOUNT")
    print("-"*60)
    print(f"\nNew accounts start with ${config.INITIAL_BALANCE:.2f} bonus!")
    
    while True:
        username = input("\nUsername (or 'back' to return): ").strip()
        
        if username.lower() == 'back':
            return None
        
        full_name = input("Full Name: ").strip()
        
        if not full_name:
            print("✗ Full name cannot be empty")
            continue
        
        password = input("Password: ").strip()
        password_confirm = input("Confirm Password: ").strip()
        
        if password != password_confirm:
            print("✗ Passwords do not match. Please try again.")
            continue
        
        success, message, user_id = register_user(username, password, full_name)
        
        if success:
            print(f"\n✓ {message}")
            print("\nYou can now login with your credentials.")
            
            # Ask if they want to login immediately
            login_now = input("\nLogin now? (yes/no): ").strip().lower()
            if login_now in ['yes', 'y']:
                return handle_login()
            else:
                return None
        else:
            print(f"\n✗ {message}")
            retry = input("\nTry again? (yes/no): ").strip().lower()
            if retry not in ['yes', 'y']:
                return None


def display_user_info(user_data):
    """
    Display current user information
    
    Args:
        user_data: Dictionary containing user information
    """
    print("\n" + "-"*60)
    print("ACCOUNT INFORMATION")
    print("-"*60)
    print(f"Name:           {user_data['full_name']}")
    print(f"Username:       {user_data['username']}")
    print(f"Account Number: {user_data['account_number']}")
    print(f"Cash Balance:   ${user_data['cash_balance']:,.2f}")
    print("-"*60)


if __name__ == "__main__":
    
    success, message, user_data = login_user('john_trader', 'password123')
    
    if success:
        print(f"✓ {message}")
        display_user_info(user_data)
    else:
        print(f"✗ {message}")
        print("\nMake sure you've run sample_data.sql to create demo users!")
    
    print("\n" + "="*60)