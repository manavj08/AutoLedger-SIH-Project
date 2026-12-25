from flask import Blueprint, request, jsonify, session
from datetime import datetime, date, timedelta
from decimal import Decimal
from sqlalchemy import func, and_, extract, desc
from database import db
from models import User, Expense, SavingsGoal, Budget, Category, Transaction, Bill, Investment
from calculations import FinancialCalculator
from auth import login_required
import json

# Create blueprint for API routes
api = Blueprint('api', __name__, url_prefix='/api')
calc = FinancialCalculator()
calc.set_db(db)

# Expense Management APIs
@api.route('/expenses', methods=['GET', 'POST', 'PUT', 'DELETE'])
@login_required
def expenses():
    user_id = session['user_id']
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            
            expense = Expense(
                user_id=user_id,
                category_id=int(data['category_id']),
                amount=Decimal(str(data['amount'])),
                description=data['description'],
                date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
                payment_method=data.get('payment_method', ''),
                location=data.get('location', ''),
                notes=data.get('notes', '')
            )
            
            db.session.add(expense)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Expense added successfully',
                'expense_id': expense.id
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 400
    
    elif request.method == 'GET':
        # Get filters from query parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        category_id = request.args.get('category_id', type=int)
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        sort_by = request.args.get('sort_by', 'date_desc')
        
        # Build query
        query = Expense.query.filter_by(user_id=user_id)
        
        if category_id:
            query = query.filter(Expense.category_id == category_id)
        
        if date_from:
            query = query.filter(Expense.date >= datetime.strptime(date_from, '%Y-%m-%d').date())
        
        if date_to:
            query = query.filter(Expense.date <= datetime.strptime(date_to, '%Y-%m-%d').date())
        
        # Apply sorting
        if sort_by == 'date_desc':
            query = query.order_by(desc(Expense.date))
        elif sort_by == 'date_asc':
            query = query.order_by(Expense.date)
        elif sort_by == 'amount_desc':
            query = query.order_by(desc(Expense.amount))
        elif sort_by == 'amount_asc':
            query = query.order_by(Expense.amount)
        
        # Paginate
        expenses = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        expenses_data = []
        for expense in expenses.items:
            expenses_data.append({
                'id': expense.id,
                'amount': float(expense.amount),
                'description': expense.description,
                'category': {
                    'id': expense.category.id,
                    'name': expense.category.name,
                    'color': expense.category.color,
                    'icon': expense.category.icon
                },
                'date': expense.date.strftime('%Y-%m-%d'),
                'formatted_date': expense.date.strftime('%d %b %Y'),
                'payment_method': expense.payment_method,
                'location': expense.location,
                'notes': expense.notes,
                'created_at': expense.created_at.isoformat()
            })
        
        return jsonify({
            'success': True,
            'expenses': expenses_data,
            'pagination': {
                'page': expenses.page,
                'pages': expenses.pages,
                'per_page': expenses.per_page,
                'total': expenses.total,
                'has_next': expenses.has_next,
                'has_prev': expenses.has_prev
            }
        })
    
    elif request.method == 'PUT':
        try:
            data = request.get_json()
            expense_id = data.get('id')
            
            expense = Expense.query.filter_by(id=expense_id, user_id=user_id).first()
            if not expense:
                return jsonify({'success': False, 'message': 'Expense not found'}), 404
            
            expense.amount = Decimal(str(data['amount']))
            expense.description = data['description']
            expense.category_id = int(data['category_id'])
            expense.date = datetime.strptime(data['date'], '%Y-%m-%d').date()
            expense.payment_method = data.get('payment_method', '')
            expense.location = data.get('location', '')
            expense.notes = data.get('notes', '')
            
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Expense updated successfully'})
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 400
    
    elif request.method == 'DELETE':
        try:
            expense_id = request.args.get('id', type=int)
            
            expense = Expense.query.filter_by(id=expense_id, user_id=user_id).first()
            if not expense:
                return jsonify({'success': False, 'message': 'Expense not found'}), 404
            
            db.session.delete(expense)
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Expense deleted successfully'})
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 400

# Categories API
@api.route('/categories', methods=['GET', 'POST'])
@login_required
def categories():
    if request.method == 'GET':
        categories = Category.query.all()
        categories_data = []
        
        for category in categories:
            categories_data.append({
                'id': category.id,
                'name': category.name,
                'description': category.description,
                'color': category.color,
                'icon': category.icon
            })
        
        return jsonify({'success': True, 'categories': categories_data})
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            category = Category(
                name=data['name'],
                description=data.get('description', ''),
                color=data.get('color', '#4F46E5'),
                icon=data.get('icon', 'fa-solid fa-circle')
            )
            
            db.session.add(category)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Category created successfully',
                'category_id': category.id
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 400

# Savings Goals API
@api.route('/savings-goals', methods=['GET', 'POST', 'PUT', 'DELETE'])
@login_required
def savings_goals():
    user_id = session['user_id']
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            
            goal = SavingsGoal(
                user_id=user_id,
                name=data['name'],
                description=data.get('description', ''),
                target_amount=Decimal(str(data['target_amount'])),
                current_amount=Decimal(str(data.get('current_amount', '0'))),
                target_date=datetime.strptime(data['target_date'], '%Y-%m-%d').date() if data.get('target_date') else None,
                image_url=data.get('image_url', ''),
                product_url=data.get('product_url', '')
            )
            
            db.session.add(goal)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Savings goal created successfully',
                'goal_id': goal.id
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 400
    
    elif request.method == 'GET':
        goals = SavingsGoal.query.filter_by(user_id=user_id).all()
        goals_data = []
        
        for goal in goals:
            goals_data.append({
                'id': goal.id,
                'name': goal.name,
                'description': goal.description,
                'target_amount': float(goal.target_amount),
                'current_amount': float(goal.current_amount),
                'progress_percentage': goal.progress_percentage,
                'remaining_amount': goal.remaining_amount,
                'target_date': goal.target_date.strftime('%Y-%m-%d') if goal.target_date else None,
                'formatted_target_date': goal.target_date.strftime('%d %b %Y') if goal.target_date else None,
                'image_url': goal.image_url,
                'product_url': goal.product_url,
                'is_completed': goal.is_completed,
                'created_at': goal.created_at.isoformat()
            })
        
        return jsonify({'success': True, 'goals': goals_data})
    
    elif request.method == 'PUT':
        try:
            data = request.get_json()
            goal_id = data.get('id')
            
            goal = SavingsGoal.query.filter_by(id=goal_id, user_id=user_id).first()
            if not goal:
                return jsonify({'success': False, 'message': 'Savings goal not found'}), 404
            
            if 'current_amount' in data:
                goal.current_amount = Decimal(str(data['current_amount']))
            
            if 'name' in data:
                goal.name = data['name']
            
            if 'description' in data:
                goal.description = data['description']
            
            if 'target_amount' in data:
                goal.target_amount = Decimal(str(data['target_amount']))
            
            if 'target_date' in data:
                goal.target_date = datetime.strptime(data['target_date'], '%Y-%m-%d').date() if data['target_date'] else None
            
            if 'is_completed' in data:
                goal.is_completed = data['is_completed']
            
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Savings goal updated successfully'})
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 400

# Budget API
@api.route('/budgets', methods=['GET', 'POST', 'PUT'])
@login_required
def budgets():
    user_id = session['user_id']
    
    if request.method == 'GET':
        month = request.args.get('month', datetime.now().month, type=int)
        year = request.args.get('year', datetime.now().year, type=int)
        
        budgets = Budget.query.filter_by(
            user_id=user_id,
            month=month,
            year=year
        ).all()
        
        budgets_data = []
        for budget in budgets:
            budgets_data.append({
                'id': budget.id,
                'category': {
                    'id': budget.category.id,
                    'name': budget.category.name,
                    'color': budget.category.color,
                    'icon': budget.category.icon
                },
                'month': budget.month,
                'year': budget.year,
                'budgeted_amount': float(budget.budgeted_amount),
                'spent_amount': float(budget.spent_amount),
                'remaining_amount': budget.remaining_amount,
                'percentage_used': budget.percentage_used
            })
        
        return jsonify({'success': True, 'budgets': budgets_data})
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            # Check if budget already exists
            existing_budget = Budget.query.filter_by(
                user_id=user_id,
                category_id=data['category_id'],
                month=data['month'],
                year=data['year']
            ).first()
            
            if existing_budget:
                return jsonify({
                    'success': False,
                    'message': 'Budget for this category and month already exists'
                }), 400
            
            budget = Budget(
                user_id=user_id,
                category_id=int(data['category_id']),
                month=int(data['month']),
                year=int(data['year']),
                budgeted_amount=Decimal(str(data['budgeted_amount']))
            )
            
            db.session.add(budget)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Budget created successfully',
                'budget_id': budget.id
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 400

# Monthly Income API
@api.route('/monthly-income', methods=['GET', 'POST'])
@login_required
def monthly_income():
    user_id = session['user_id']
    
    if request.method == 'GET':
        month = request.args.get('month', datetime.now().month, type=int)
        year = request.args.get('year', datetime.now().year, type=int)
        
        monthly_income = calc.get_monthly_income(user_id, month, year)
        
        return jsonify({
            'success': True,
            'monthly_income': float(monthly_income),
            'formatted_income': f"₹{monthly_income:,.0f}",
            'month': month,
            'year': year
        })
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            month = data.get('month', datetime.now().month)
            year = data.get('year', datetime.now().year)
            amount = Decimal(str(data['amount']))
            
            # Check if income transaction already exists for this month/year
            existing_transaction = Transaction.query.filter_by(
                user_id=user_id,
                transaction_type='income',
                month=month,
                year=year
            ).first()
            
            if existing_transaction:
                existing_transaction.amount = amount
                existing_transaction.description = f"Monthly Income - {datetime(year, month, 1).strftime('%B %Y')}"
                existing_transaction.updated_at = datetime.utcnow()
            else:
                # Create new income transaction
                transaction = Transaction(
                    user_id=user_id,
                    amount=amount,
                    transaction_type='income',
                    description=f"Monthly Income - {datetime(year, month, 1).strftime('%B %Y')}",
                    date=date.today(),
                    month=month,
                    year=year
                )
                db.session.add(transaction)
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Monthly income updated successfully',
                'new_income': float(amount),
                'formatted_income': f"₹{amount:,.0f}"
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 400

# Dashboard Data API
@api.route('/dashboard', methods=['GET'])
@login_required
def dashboard_data():
    user_id = session['user_id']
    month = request.args.get('month', datetime.now().month, type=int)
    year = request.args.get('year', datetime.now().year, type=int)
    
    try:
        # Calculate financial metrics
        monthly_income = calc.get_monthly_income(user_id, month, year)
        total_expenses = calc.get_monthly_expenses(user_id, month, year)
        total_savings = calc.get_total_savings(user_id)
        savings_rate = calc.calculate_savings_rate(monthly_income, total_expenses)
        
        # Get budget breakdown
        budget_data = calc.get_budget_breakdown(user_id, month, year)
        
        # Get category breakdown
        category_breakdown = calc.get_category_breakdown(user_id, month, year)
        
        # Get recent expenses
        recent_expenses = Expense.query.filter_by(user_id=user_id)\
            .order_by(desc(Expense.date))\
            .limit(5)\
            .all()
        
        recent_expenses_data = []
        for expense in recent_expenses:
            recent_expenses_data.append({
                'amount': float(expense.amount),
                'description': expense.description,
                'category': expense.category.name,
                'date': expense.date.strftime('%d %b %Y')
            })
        
        # Get savings goals progress
        goals = SavingsGoal.query.filter_by(user_id=user_id)\
            .filter(SavingsGoal.is_completed == False)\
            .order_by(desc(SavingsGoal.progress_percentage))\
            .limit(3)\
            .all()
        
        goals_data = []
        for goal in goals:
            goals_data.append({
                'name': goal.name,
                'progress_percentage': goal.progress_percentage,
                'current_amount': float(goal.current_amount),
                'target_amount': float(goal.target_amount)
            })
        
        return jsonify({
            'success': True,
            'data': {
                'monthly_income': monthly_income,
                'total_expenses': total_expenses,
                'total_savings': total_savings,
                'savings_rate': savings_rate,
                'budget_breakdown': budget_data,
                'category_breakdown': category_breakdown,
                'recent_expenses': recent_expenses_data,
                'savings_goals': goals_data,
                'month': month,
                'year': year
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# Analytics API
@api.route('/analytics/spending-trends', methods=['GET'])
@login_required
def spending_trends():
    user_id = session['user_id']
    months = request.args.get('months', 6, type=int)
    
    try:
        trends = calc.get_expense_trends(user_id, months)
        return jsonify({'success': True, 'trends': trends})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@api.route('/analytics/category-breakdown', methods=['GET'])
@login_required
def category_breakdown():
    user_id = session['user_id']
    month = request.args.get('month', datetime.now().month, type=int)
    year = request.args.get('year', datetime.now().year, type=int)
    
    try:
        breakdown = calc.get_category_breakdown(user_id, month, year)
        return jsonify({'success': True, 'breakdown': breakdown})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@api.route('/analytics/budget-variance', methods=['GET'])
@login_required
def budget_variance():
    user_id = session['user_id']
    month = request.args.get('month', datetime.now().month, type=int)
    year = request.args.get('year', datetime.now().year, type=int)
    
    try:
        variance = calc.calculate_budget_variance(user_id, month, year)
        return jsonify({'success': True, 'variance': variance})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# Bills API
@api.route('/bills', methods=['GET', 'POST', 'PUT'])
@login_required
def bills():
    user_id = session['user_id']
    
    if request.method == 'GET':
        bills = Bill.query.filter_by(user_id=user_id).all()
        bills_data = []
        
        for bill in bills:
            bills_data.append({
                'id': bill.id,
                'name': bill.name,
                'description': bill.description,
                'amount': float(bill.amount),
                'due_date': bill.due_date.strftime('%Y-%m-%d'),
                'formatted_due_date': bill.due_date.strftime('%d %b %Y'),
                'is_recurring': bill.is_recurring,
                'recurring_frequency': bill.recurring_frequency,
                'is_paid': bill.is_paid,
                'paid_date': bill.paid_date.strftime('%Y-%m-%d') if bill.paid_date else None,
                'paid_amount': float(bill.paid_amount) if bill.paid_amount else None,
                'reminder_days_before': bill.reminder_days_before
            })
        
        return jsonify({'success': True, 'bills': bills_data})

# User Profile API
@api.route('/profile', methods=['GET', 'PUT'])
@login_required
def profile():
    user_id = session['user_id']
    user = User.query.get(user_id)
    
    if request.method == 'GET':
        return jsonify({
            'success': True,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'full_name': user.full_name,
                'phone': user.phone,
                'monthly_salary': float(user.monthly_salary) if user.monthly_salary else 0,
                'currency': user.currency,
                'date_of_birth': user.date_of_birth.strftime('%Y-%m-%d') if user.date_of_birth else None,
                'created_at': user.created_at.isoformat()
            }
        })
    
    elif request.method == 'PUT':
        try:
            data = request.get_json()
            
            if 'full_name' in data:
                user.full_name = data['full_name']
            
            if 'phone' in data:
                user.phone = data['phone']
            
            if 'monthly_salary' in data:
                user.monthly_salary = Decimal(str(data['monthly_salary']))
            
            if 'date_of_birth' in data and data['date_of_birth']:
                user.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
            
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Profile updated successfully'})
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 400

def register_api_routes(app):
    """Register API routes with the Flask app"""
    app.register_blueprint(api)