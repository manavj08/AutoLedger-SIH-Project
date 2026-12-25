from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
from functools import wraps
import os
from database import init_app, db
from models import User, Expense, SavingsGoal, Budget, Category, Transaction
from calculations import FinancialCalculator
from auth import login_required, hash_password, verify_password
from config import get_config
import json

app = Flask(__name__)

# Configuration
config = get_config()
app.config.from_object(config)

# Set database URI dynamically
from database import DatabaseConfig
app.config['SQLALCHEMY_DATABASE_URI'] = DatabaseConfig.get_database_uri()

# Initialize database
init_app(app)

# Initialize calculator
calc = FinancialCalculator()
calc.set_db(db)

# Register API routes
from api_routes import register_api_routes
register_api_routes(app)

# Routes
@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('Employee/login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and verify_password(password, user.password_hash):
            session['user_id'] = user.id
            session['username'] = user.username
            session['name'] = user.full_name
            return jsonify({
                'success': True, 
                'message': 'Login successful!',
                'redirect_url': url_for('dashboard')
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Invalid username or password'
            })
    
    return render_template('Employee/login.html')

@app.route('/login_user', methods=['POST'])
def login_user():
    username = request.form.get('username')
    password = request.form.get('password')
    
    user = User.query.filter_by(username=username).first()
    
    if user and verify_password(password, user.password_hash):
        session['user_id'] = user.id
        session['username'] = user.username
        session['name'] = user.full_name
        return jsonify({
            'success': True,
            'message': 'Login successful!',
            'redirect_url': url_for('dashboard')
        })
    else:
        return jsonify({
            'success': False,
            'message': 'Invalid username or password'
        })

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json()
        
        # Check if user already exists
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'success': False, 'message': 'Username already exists'})
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'success': False, 'message': 'Email already registered'})
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email'],
            full_name=data['full_name'],
            password_hash=hash_password(data['password'])
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Registration successful! Please login.'})
    
    return render_template('Register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    # Get financial data
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    # Calculate financial metrics
    monthly_income = calc.get_monthly_income(user_id, current_month, current_year)
    total_expenses = calc.get_monthly_expenses(user_id, current_month, current_year)
    total_savings = calc.get_total_savings(user_id)
    savings_rate = calc.calculate_savings_rate(monthly_income, total_expenses)
    
    # Get budget breakdown
    budget_data = calc.get_budget_breakdown(user_id, current_month, current_year)
    
    # Get savings goals
    goals = SavingsGoal.query.filter_by(user_id=user_id).limit(2).all()
    goal1 = goals[0] if len(goals) > 0 else {'name': 'No goals set', 'saved': 0, 'target': 1}
    goal2 = goals[1] if len(goals) > 1 else {'name': 'No goals set', 'saved': 0, 'target': 1}
    
    # Bill statistics (placeholder for now)
    bills_paid = 8
    total_bills = 10
    
    return render_template('Employee/employee.html',
                         app_name="AutoLedger",
                         user=user,
                         monthly_income=f"₹{monthly_income:,.0f}",
                         monthly_income_value=monthly_income,
                         total_expenses_value=total_expenses,
                         total_savings=f"₹{total_savings:,.0f}",
                         bills_paid=bills_paid,
                         total_bills=total_bills,
                         discretionary_spending=f"₹{budget_data.get('entertainment', 0) + budget_data.get('miscellaneous', 0):,.0f}",
                         savings_rate=f"{savings_rate:.1f}%",
                         rent_spent=budget_data.get('rent_spent', 0),
                         rent_budget=budget_data.get('rent_budget', 1),
                         groceries_spent=budget_data.get('groceries_spent', 0),
                         groceries_budget=budget_data.get('groceries_budget', 1),
                         transport_spent=budget_data.get('transport_spent', 0),
                         transport_budget=budget_data.get('transport_budget', 1),
                         entertainment_spent=budget_data.get('entertainment_spent', 0),
                         entertainment_budget=budget_data.get('entertainment_budget', 1),
                         goal1=goal1,
                         goal2=goal2)

@app.route('/expenses')
@login_required
def expenses():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    # Get categories for dropdown
    categories = Category.query.all()
    
    # Filter options
    date_ranges = ['Last 7 days', 'Last 30 days', 'Last 3 months', 'Last year', 'All time']
    sort_options = ['Date (Newest)', 'Date (Oldest)', 'Amount (Highest)', 'Amount (Lowest)']
    
    return render_template('Employee/expenses.html',
                         app_name="AutoLedger",
                         user=user,
                         categories=categories,
                         date_ranges=date_ranges,
                         sort_options=sort_options,
                         active_page='expenses')

@app.route('/savings')
@login_required
def savings():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    return render_template('Employee/savings.html',
                         app_name="AutoLedger",
                         user=user,
                         active_page='savings')

@app.route('/settings')
@login_required
def settings():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    return render_template('Employee/setting.html',
                         app_name="AutoLedger",
                         user=user,
                         active_page='settings')

@app.route('/profile')
@login_required
def profile():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    return render_template('Employee/view profile.html',
                         app_name="AutoLedger",
                         user=user)

@app.route('/news')
@login_required
def news():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    return render_template('Employee/news .html',
                         app_name="AutoLedger",
                         user=user,
                         active_page='news')

# API Routes
@app.route('/api/expenses', methods=['GET', 'POST'])
@login_required
def api_expenses():
    user_id = session['user_id']
    
    if request.method == 'POST':
        data = request.get_json()
        
        expense = Expense(
            user_id=user_id,
            amount=float(data['amount']),
            description=data['description'],
            category_id=int(data['category_id']),
            date=datetime.strptime(data['date'], '%Y-%m-%d').date()
        )
        
        db.session.add(expense)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Expense added successfully'})
    
    # GET request - return expenses
    expenses = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).all()
    expenses_data = []
    
    for expense in expenses:
        expenses_data.append({
            'id': expense.id,
            'amount': expense.amount,
            'description': expense.description,
            'category': expense.category.name if expense.category else 'Uncategorized',
            'date': expense.date.strftime('%Y-%m-%d'),
            'formatted_date': expense.date.strftime('%d %b %Y')
        })
    
    return jsonify(expenses_data)

@app.route('/api/savings-goals', methods=['GET', 'POST'])
@login_required
def api_savings_goals():
    user_id = session['user_id']
    
    if request.method == 'POST':
        data = request.get_json()
        
        goal = SavingsGoal(
            user_id=user_id,
            name=data['name'],
            target_amount=float(data['target_amount']),
            current_amount=0,
            target_date=datetime.strptime(data['target_date'], '%Y-%m-%d').date() if data.get('target_date') else None,
            description=data.get('description', '')
        )
        
        db.session.add(goal)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Savings goal added successfully'})
    
    # GET request - return savings goals
    goals = SavingsGoal.query.filter_by(user_id=user_id).all()
    goals_data = []
    
    for goal in goals:
        progress_percentage = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
        goals_data.append({
            'id': goal.id,
            'name': goal.name,
            'target_amount': goal.target_amount,
            'current_amount': goal.current_amount,
            'progress_percentage': min(progress_percentage, 100),
            'target_date': goal.target_date.strftime('%Y-%m-%d') if goal.target_date else None,
            'description': goal.description
        })
    
    return jsonify(goals_data)

@app.route('/api/dashboard-data')
@login_required
def api_dashboard_data():
    user_id = session['user_id']
    
    # Get current month data
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    # Calculate metrics
    monthly_income = calc.get_monthly_income(user_id, current_month, current_year)
    total_expenses = calc.get_monthly_expenses(user_id, current_month, current_year)
    total_savings = calc.get_total_savings(user_id)
    savings_rate = calc.calculate_savings_rate(monthly_income, total_expenses)
    
    # Get budget breakdown
    budget_data = calc.get_budget_breakdown(user_id, current_month, current_year)
    
    return jsonify({
        'monthly_income': monthly_income,
        'total_expenses': total_expenses,
        'total_savings': total_savings,
        'savings_rate': savings_rate,
        'budget_breakdown': budget_data
    })

@app.route('/api/update-savings-goal/<int:goal_id>', methods=['PUT'])
@login_required
def api_update_savings_goal(goal_id):
    user_id = session['user_id']
    data = request.get_json()
    
    goal = SavingsGoal.query.filter_by(id=goal_id, user_id=user_id).first()
    if not goal:
        return jsonify({'success': False, 'message': 'Goal not found'})
    
    goal.current_amount = float(data['current_amount'])
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Savings goal updated successfully'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)