# frontend/backend/app.py
from flask import Flask, jsonify, request
from flask_cors import CORS
import sys
import os
import threading

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Python code')))

import db_utils
import auth
import config
import price_updater
import dividend_generator

app = Flask(__name__)

CORS(app, 
     resources={r"/api/*": {"origins": "*"}},
     supports_credentials=True,
     allow_headers=["Content-Type", "Authorization"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])

# ============================================================================
# LOGGING MIDDLEWARE
# ============================================================================
@app.before_request
def log_request():
    print("\n" + "="*80)
    print(f"📥 INCOMING REQUEST: {request.method} {request.path}")
    print(f"📍 Origin: {request.remote_addr}")
    if request.method in ['POST', 'PUT', 'PATCH']:
        try:
            data = request.get_json(silent=True)
            if data:
                print(f"📦 Data: {data}")
        except:
            pass
    print("="*80)

@app.after_request
def log_response(response):
    print(f"📤 RESPONSE: {response.status}")
    print("="*80 + "\n")
    return response

# ============================================================================
# HEALTH CHECK
# ============================================================================
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'message': 'Stock Portfolio API is running'
    }), 200

# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================
@app.route('/api/auth/register', methods=['POST', 'OPTIONS'])
def register():
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        full_name = data.get('full_name')
        
        if not all([username, password, full_name]):
            return jsonify({'success': False, 'error': 'All fields required'}), 400
        
        success, message, user_id = auth.register_user(username, password, full_name)
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'user_id': user_id
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': message
            }), 400
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/auth/login', methods=['POST', 'OPTIONS'])
def login():
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'error': 'Username and password required'}), 400
        
        success, message, user_data = auth.login_user(username, password)
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'user': user_data
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': message
            }), 401
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

# ============================================================================
# PORTFOLIO ROUTES
# ============================================================================
@app.route('/api/portfolio/<int:user_id>', methods=['GET'])
def get_portfolio(user_id):
    portfolio = db_utils.get_user_portfolio(user_id)
    for holding in portfolio:
        holding['avg_buy_price'] = float(holding['avg_buy_price'])
        holding['current_price'] = float(holding['current_price'])
        holding['current_value'] = float(holding['current_value'])
        holding['total_invested'] = float(holding['total_invested'])
        holding['unrealized_profit_loss'] = float(holding['unrealized_profit_loss'])
        holding['profit_loss_percentage'] = float(holding['profit_loss_percentage'])
    return jsonify({'success': True, 'portfolio': portfolio}), 200

@app.route('/api/portfolio/summary/<int:user_id>', methods=['GET'])
def get_portfolio_summary(user_id):
    summary = db_utils.get_portfolio_summary(user_id)
    account = db_utils.get_user_account(user_id)
    summary['total_invested'] = float(summary['total_invested'])
    summary['current_value'] = float(summary['current_value'])
    summary['total_profit_loss'] = float(summary['total_profit_loss'])
    summary['total_return_pct'] = float(summary['total_return_pct'])
    response = {'success': True, 'summary': summary}
    if account:
        response['cash_balance'] = float(account['cash_balance'])
        response['total_account_value'] = float(account['cash_balance']) + summary['current_value']
    return jsonify(response), 200

# ============================================================================
# TRADING ROUTES
# ============================================================================
@app.route('/api/stocks', methods=['GET'])
def get_all_stocks():
    companies = db_utils.get_all_companies()
    for company in companies:
        company['current_price'] = float(company['current_price'])
        if company['market_cap']:
            company['market_cap'] = float(company['market_cap'])
    return jsonify({'success': True, 'stocks': companies}), 200

@app.route('/api/stocks/search', methods=['GET'])
def search_stocks_route():
    query = request.args.get('q', '')
    if not query:
        return jsonify({'error': 'Search query required'}), 400
    
    companies = db_utils.search_companies(query)
    for company in companies:
        company['current_price'] = float(company['current_price'])
        if company['market_cap']:
            company['market_cap'] = float(company['market_cap'])
    return jsonify({'success': True, 'stocks': companies}), 200

@app.route('/api/trading/buy', methods=['POST'])
def buy_stock_route():
    data = request.get_json()
    try:
        results = db_utils.call_procedure('buy_stock', (data['user_id'], data['company_id'], data['quantity']))
        if results:
            db_utils.log_user_activity(
                data['user_id'], 
                'BUY', 
                f"Bought {data['quantity']} shares",
                float(results[0].get('amount_paid', 0))
            )
            return jsonify({
                'success': True, 
                'message': results[0].get('message'), 
                'amount_paid': float(results[0].get('amount_paid', 0))
            }), 200
        return jsonify({'error': 'Purchase failed'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/trading/sell', methods=['POST'])
def sell_stock_route():
    data = request.get_json()
    try:
        results = db_utils.call_procedure('sell_stock', (data['user_id'], data['company_id'], data['quantity']))
        if results:
            db_utils.log_user_activity(
                data['user_id'], 
                'SELL', 
                f"Sold {data['quantity']} shares",
                float(results[0].get('amount_received', 0))
            )
            return jsonify({
                'success': True, 
                'message': results[0].get('message'), 
                'amount_received': float(results[0].get('amount_received', 0))
            }), 200
        return jsonify({'error': 'Sale failed'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================================
# ACCOUNT ROUTES
# ============================================================================
@app.route('/api/account/<int:user_id>', methods=['GET'])
def get_account(user_id):
    account = db_utils.get_user_account(user_id)
    if not account:
        return jsonify({'error': 'Account not found'}), 404
    account['cash_balance'] = float(account['cash_balance'])
    return jsonify({'success': True, 'account': account}), 200

@app.route('/api/account/deposit', methods=['POST'])
def deposit_cash_route():
    data = request.get_json()
    try:
        success, message, results = db_utils.sp_deposit_cash(data['user_id'], float(data['amount']))
        if success and results:
            db_utils.log_user_activity(
                data['user_id'], 
                'DEPOSIT', 
                f"Deposited ${float(data['amount']):.2f}",
                float(data['amount'])
            )
            return jsonify({
                'success': True, 
                'message': 'Deposit successful', 
                'new_balance': float(results[0]['cash_balance'])
            }), 200
        return jsonify({'error': message}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/account/withdraw', methods=['POST'])
def withdraw_cash_route():
    data = request.get_json()
    try:
        success, message, results = db_utils.sp_withdraw_cash(data['user_id'], float(data['amount']))
        if success and results:
            db_utils.log_user_activity(
                data['user_id'], 
                'WITHDRAW', 
                f"Withdrew ${float(data['amount']):.2f}",
                float(data['amount'])
            )
            return jsonify({
                'success': True, 
                'message': 'Withdrawal successful', 
                'new_balance': float(results[0]['cash_balance'])
            }), 200
        return jsonify({'error': message}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================================
# TRANSACTION HISTORY ROUTES
# ============================================================================
@app.route('/api/transactions/<int:user_id>', methods=['GET'])
def get_transactions(user_id):
    limit = request.args.get('limit', type=int)
    transactions = db_utils.get_user_transactions(user_id, limit)
    for txn in transactions:
        txn['price_per_share'] = float(txn['price_per_share'])
        txn['total_amt'] = float(txn['total_amt'])
    return jsonify({'success': True, 'transactions': transactions}), 200

@app.route('/api/dividends/<int:user_id>', methods=['GET'])
def get_dividends(user_id):
    limit = request.args.get('limit', type=int)
    dividends = db_utils.get_user_dividends(user_id, limit)
    for div in dividends:
        div['dividend_per_share'] = float(div['dividend_per_share'])
        div['total_dividend_amt'] = float(div['total_dividend_amt'])
    return jsonify({'success': True, 'dividends': dividends}), 200

# ============================================================================
# WATCHLIST ROUTES
# ============================================================================
@app.route('/api/watchlist/<int:user_id>', methods=['GET'])
def get_watchlist(user_id):
    watchlist = db_utils.get_user_watchlist(user_id)
    return jsonify({'success': True, 'watchlist': watchlist}), 200

@app.route('/api/watchlist/add', methods=['POST'])
def add_to_watchlist_route():
    data = request.get_json()
    try:
        success = db_utils.add_to_watchlist(
            data['user_id'], 
            data['company_id'], 
            data.get('target_price'), 
            data.get('notes')
        )
        if success:
            return jsonify({'success': True, 'message': 'Added to watchlist'}), 200
        return jsonify({'error': 'Failed to add to watchlist'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/watchlist/remove', methods=['POST'])
def remove_from_watchlist_route():
    data = request.get_json()
    try:
        success = db_utils.remove_from_watchlist(data['user_id'], data['company_id'])
        if success:
            return jsonify({'success': True, 'message': 'Removed from watchlist'}), 200
        return jsonify({'error': 'Failed to remove from watchlist'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================================
# BACKGROUND SERVICES
# ============================================================================
def start_background_services():
    """Start price updater and dividend generator as background threads"""
    print("\n🔄 Starting background services...")
    
    # Price updater thread
    price_thread = threading.Thread(
        target=price_updater.auto_update_loop,
        daemon=True,
        name="PriceUpdater"
    )
    
    # Dividend generator thread
    dividend_thread = threading.Thread(
        target=dividend_generator.auto_generate_loop,
        daemon=True,
        name="DividendGenerator"
    )
    
    price_thread.start()
    dividend_thread.start()
    
    print("✅ Background services started!")
    print("   📊 Price Updater: Every 2 minutes")
    print("   💰 Dividend Generator: Every 2.5 minutes")
    print("="*80 + "\n")

# ============================================================================
# MAIN
# ============================================================================
if __name__ == '__main__':
    print("\n" + "="*80)
    print("🚀 STARTING FLASK API SERVER WITH BACKGROUND SERVICES")
    print("="*80)
    print("📍 API URL: http://localhost:5001")
    print("📚 Health Check: http://localhost:5001/api/health")
    print("📝 Logs will appear below")
    print("="*80 + "\n")
    
    # Start background services
    start_background_services()
    
    # Start Flask server
    app.run(debug=True, port=5001, host='0.0.0.0')