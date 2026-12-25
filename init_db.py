#!/usr/bin/env python3
"""
Database initialization script for AutoLedger application.
This script creates the database, tables, and populates them with sample data.
"""

import os
import sys
from datetime import datetime, date, timedelta
from decimal import Decimal

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
from database import db, create_tables
from models import (
    User, Category, Expense, SavingsGoal, Budget, 
    Transaction, Bill, Investment, create_default_categories
)
from auth import hash_password

def create_sample_user():
    """Create a sample user for testing"""
    print("Creating sample user...")
    
    # Check if user already exists
    existing_user = User.query.filter_by(username='demo').first()
    if existing_user:
        print("Sample user already exists!")
        return existing_user
    
    user = User(
        username='demo',
        email='demo@autoledger.com',
        full_name='Demo User',
        password_hash=hash_password('Demo@123'),
        phone='9876543210',
        monthly_salary=Decimal('85000.00'),
        currency='INR'
    )
    
    db.session.add(user)
    db.session.commit()
    print(f"Created sample user: {user.username}")
    return user

def create_sample_expenses(user_id):
    """Create sample expense data"""
    print("Creating sample expenses...")
    
    # Get categories
    categories = {cat.name: cat.id for cat in Category.query.all()}
    
    sample_expenses = [
        # Recent expenses (September 2025)
        {
            'amount': Decimal('25000.00'),
            'description': 'Monthly rent payment',
            'category': 'Rent & Utilities',
            'date': date(2025, 9, 1),
            'payment_method': 'UPI'
        },
        {
            'amount': Decimal('5800.00'),
            'description': 'Monthly grocery shopping - DMart',
            'category': 'Groceries',
            'date': date(2025, 9, 12),
            'payment_method': 'Card'
        },
        {
            'amount': Decimal('2400.00'),
            'description': 'Dinner with friends - BBQ Nation',
            'category': 'Entertainment',
            'date': date(2025, 9, 14),
            'payment_method': 'Card'
        },
        {
            'amount': Decimal('350.00'),
            'description': 'Ola ride to office',
            'category': 'Transport',
            'date': date(2025, 9, 10),
            'payment_method': 'Digital Wallet'
        },
        {
            'amount': Decimal('1200.00'),
            'description': 'Medical checkup',
            'category': 'Healthcare',
            'date': date(2025, 9, 8),
            'payment_method': 'Cash'
        },
        {
            'amount': Decimal('3500.00'),
            'description': 'Shopping at mall',
            'category': 'Shopping',
            'date': date(2025, 9, 15),
            'payment_method': 'Card'
        },
        {
            'amount': Decimal('800.00'),
            'description': 'Movie tickets',
            'category': 'Entertainment',
            'date': date(2025, 9, 16),
            'payment_method': 'UPI'
        },
        {
            'amount': Decimal('450.00'),
            'description': 'Breakfast at cafe',
            'category': 'Food & Dining',
            'date': date(2025, 9, 17),
            'payment_method': 'Card'
        },
        
        # August 2025 expenses
        {
            'amount': Decimal('25000.00'),
            'description': 'Monthly rent payment',
            'category': 'Rent & Utilities',
            'date': date(2025, 8, 1),
            'payment_method': 'UPI'
        },
        {
            'amount': Decimal('6200.00'),
            'description': 'Monthly groceries',
            'category': 'Groceries',
            'date': date(2025, 8, 10),
            'payment_method': 'Card'
        },
        {
            'amount': Decimal('15000.00'),
            'description': 'Weekend trip to Goa',
            'category': 'Travel',
            'date': date(2025, 8, 20),
            'payment_method': 'Card'
        },
        {
            'amount': Decimal('2800.00'),
            'description': 'Electricity and water bills',
            'category': 'Bills & Subscriptions',
            'date': date(2025, 8, 5),
            'payment_method': 'UPI'
        },
        
        # July 2025 expenses
        {
            'amount': Decimal('25000.00'),
            'description': 'Monthly rent payment',
            'category': 'Rent & Utilities',
            'date': date(2025, 7, 1),
            'payment_method': 'UPI'
        },
        {
            'amount': Decimal('5500.00'),
            'description': 'Monthly groceries',
            'category': 'Groceries',
            'date': date(2025, 7, 8),
            'payment_method': 'Card'
        },
        {
            'amount': Decimal('4500.00'),
            'description': 'Gym membership annual',
            'category': 'Healthcare',
            'date': date(2025, 7, 15),
            'payment_method': 'Card'
        }
    ]
    
    for expense_data in sample_expenses:
        category_id = categories.get(expense_data['category'])
        if not category_id:
            continue
            
        expense = Expense(
            user_id=user_id,
            category_id=category_id,
            amount=expense_data['amount'],
            description=expense_data['description'],
            date=expense_data['date'],
            payment_method=expense_data['payment_method']
        )
        
        db.session.add(expense)
    
    db.session.commit()
    print(f"Created {len(sample_expenses)} sample expenses")

def create_sample_savings_goals(user_id):
    """Create sample savings goals"""
    print("Creating sample savings goals...")
    
    goals_data = [
        {
            'name': 'Car Down Payment',
            'description': 'Save for new car down payment',
            'target_amount': Decimal('200000.00'),
            'current_amount': Decimal('80000.00'),
            'target_date': date(2026, 6, 1),
            'image_url': 'https://placehold.co/600x400/ef4444/ffffff?text=New+Car'
        },
        {
            'name': 'Europe Trip',
            'description': 'Dream vacation to Europe',
            'target_amount': Decimal('300000.00'),
            'current_amount': Decimal('195000.00'),
            'target_date': date(2025, 12, 15),
            'image_url': 'https://placehold.co/600x400/22c55e/ffffff?text=Vacation'
        },
        {
            'name': 'New MacBook Pro',
            'description': 'Upgrade laptop for work',
            'target_amount': Decimal('150000.00'),
            'current_amount': Decimal('135000.00'),
            'target_date': date(2025, 11, 1),
            'image_url': 'https://placehold.co/600x400/3b82f6/ffffff?text=MacBook'
        },
        {
            'name': 'Emergency Fund',
            'description': '6 months of expenses',
            'target_amount': Decimal('300000.00'),
            'current_amount': Decimal('125000.00'),
            'target_date': date(2026, 3, 1)
        }
    ]
    
    for goal_data in goals_data:
        goal = SavingsGoal(
            user_id=user_id,
            name=goal_data['name'],
            description=goal_data['description'],
            target_amount=goal_data['target_amount'],
            current_amount=goal_data['current_amount'],
            target_date=goal_data['target_date'],
            image_url=goal_data.get('image_url')
        )
        
        db.session.add(goal)
    
    db.session.commit()
    print(f"Created {len(goals_data)} sample savings goals")

def create_sample_budgets(user_id):
    """Create sample budget data"""
    print("Creating sample budgets...")
    
    categories = {cat.name: cat.id for cat in Category.query.all()}
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    budget_data = [
        {'category': 'Rent & Utilities', 'amount': Decimal('28000.00')},
        {'category': 'Groceries', 'amount': Decimal('8000.00')},
        {'category': 'Transport', 'amount': Decimal('5000.00')},
        {'category': 'Entertainment', 'amount': Decimal('4000.00')},
        {'category': 'Food & Dining', 'amount': Decimal('6000.00')},
        {'category': 'Shopping', 'amount': Decimal('5000.00')},
        {'category': 'Healthcare', 'amount': Decimal('3000.00')},
        {'category': 'Bills & Subscriptions', 'amount': Decimal('3500.00')},
        {'category': 'Personal Care', 'amount': Decimal('2000.00')},
        {'category': 'Miscellaneous', 'amount': Decimal('3000.00')}
    ]
    
    for budget_item in budget_data:
        category_id = categories.get(budget_item['category'])
        if not category_id:
            continue
            
        budget = Budget(
            user_id=user_id,
            category_id=category_id,
            month=current_month,
            year=current_year,
            budgeted_amount=budget_item['amount'],
            spent_amount=Decimal('0.00')
        )
        
        db.session.add(budget)
    
    db.session.commit()
    print(f"Created {len(budget_data)} sample budget entries")

def create_sample_transactions(user_id):
    """Create sample transaction data"""
    print("Creating sample transactions...")
    
    transactions_data = [
        {
            'type': 'income',
            'amount': Decimal('85000.00'),
            'description': 'Salary - September 2025',
            'date': date(2025, 9, 1),
            'account_from': 'Company Bank Account',
            'reference_number': 'SAL2025090001'
        },
        {
            'type': 'income',
            'amount': Decimal('85000.00'),
            'description': 'Salary - August 2025',
            'date': date(2025, 8, 1),
            'account_from': 'Company Bank Account',
            'reference_number': 'SAL2025080001'
        },
        {
            'type': 'income',
            'amount': Decimal('5000.00'),
            'description': 'Freelance project payment',
            'date': date(2025, 9, 10),
            'account_from': 'Client Transfer',
            'reference_number': 'FRLN2025091001'
        },
        {
            'type': 'income',
            'amount': Decimal('2000.00'),
            'description': 'Interest from FD',
            'date': date(2025, 9, 15),
            'account_from': 'Bank FD',
            'reference_number': 'INT2025091501'
        },
        {
            'type': 'savings',
            'amount': Decimal('15000.00'),
            'description': 'Monthly SIP - Mutual Fund',
            'date': date(2025, 9, 5),
            'account_to': 'Mutual Fund Account',
            'reference_number': 'SIP2025090501'
        },
        {
            'type': 'transfer',
            'amount': Decimal('10000.00'),
            'description': 'Transfer to savings account',
            'date': date(2025, 9, 2),
            'account_from': 'Current Account',
            'account_to': 'Savings Account',
            'reference_number': 'TRF2025090201'
        }
    ]
    
    for trans_data in transactions_data:
        transaction = Transaction(
            user_id=user_id,
            transaction_type=trans_data['type'],
            amount=trans_data['amount'],
            description=trans_data['description'],
            date=trans_data['date'],
            account_from=trans_data.get('account_from'),
            account_to=trans_data.get('account_to'),
            reference_number=trans_data.get('reference_number')
        )
        
        db.session.add(transaction)
    
    db.session.commit()
    print(f"Created {len(transactions_data)} sample transactions")

def create_sample_bills(user_id):
    """Create sample bill data"""
    print("Creating sample bills...")
    
    bills_data = [
        {
            'name': 'Electricity Bill',
            'description': 'Monthly electricity bill',
            'amount': Decimal('2500.00'),
            'due_date': date(2025, 10, 5),
            'is_recurring': True,
            'recurring_frequency': 'monthly',
            'is_paid': False,
            'reminder_days_before': 3
        },
        {
            'name': 'Internet Bill',
            'description': 'Broadband internet connection',
            'amount': Decimal('1200.00'),
            'due_date': date(2025, 10, 10),
            'is_recurring': True,
            'recurring_frequency': 'monthly',
            'is_paid': True,
            'paid_date': date(2025, 9, 28),
            'paid_amount': Decimal('1200.00'),
            'reminder_days_before': 5
        },
        {
            'name': 'Mobile Bill',
            'description': 'Postpaid mobile bill',
            'amount': Decimal('800.00'),
            'due_date': date(2025, 10, 15),
            'is_recurring': True,
            'recurring_frequency': 'monthly',
            'is_paid': False,
            'reminder_days_before': 3
        },
        {
            'name': 'Insurance Premium',
            'description': 'Life insurance premium',
            'amount': Decimal('15000.00'),
            'due_date': date(2025, 12, 1),
            'is_recurring': True,
            'recurring_frequency': 'yearly',
            'is_paid': False,
            'reminder_days_before': 7
        },
        {
            'name': 'Credit Card Bill',
            'description': 'Monthly credit card payment',
            'amount': Decimal('8500.00'),
            'due_date': date(2025, 10, 20),
            'is_recurring': True,
            'recurring_frequency': 'monthly',
            'is_paid': True,
            'paid_date': date(2025, 9, 30),
            'paid_amount': Decimal('8500.00'),
            'reminder_days_before': 3
        }
    ]
    
    for bill_data in bills_data:
        bill = Bill(
            user_id=user_id,
            name=bill_data['name'],
            description=bill_data['description'],
            amount=bill_data['amount'],
            due_date=bill_data['due_date'],
            is_recurring=bill_data['is_recurring'],
            recurring_frequency=bill_data['recurring_frequency'],
            is_paid=bill_data['is_paid'],
            paid_date=bill_data.get('paid_date'),
            paid_amount=bill_data.get('paid_amount'),
            reminder_days_before=bill_data['reminder_days_before']
        )
        
        db.session.add(bill)
    
    db.session.commit()
    print(f"Created {len(bills_data)} sample bills")

def create_sample_investments(user_id):
    """Create sample investment data"""
    print("Creating sample investments...")
    
    investments_data = [
        {
            'name': 'Reliance Industries Ltd.',
            'investment_type': 'stocks',
            'initial_amount': Decimal('50000.00'),
            'current_value': Decimal('65000.00'),
            'purchase_date': date(2025, 1, 15),
            'quantity': Decimal('20.0000'),
            'purchase_price': Decimal('2500.00'),
            'current_price': Decimal('3250.00')
        },
        {
            'name': 'SBI Bluechip Fund',
            'investment_type': 'mutual_funds',
            'initial_amount': Decimal('100000.00'),
            'current_value': Decimal('118000.00'),
            'purchase_date': date(2024, 6, 1),
            'quantity': Decimal('1500.0000'),
            'purchase_price': Decimal('66.67'),
            'current_price': Decimal('78.67')
        },
        {
            'name': 'Fixed Deposit - SBI',
            'investment_type': 'fixed_deposit',
            'initial_amount': Decimal('200000.00'),
            'current_value': Decimal('216000.00'),
            'purchase_date': date(2024, 3, 1),
            'quantity': Decimal('1.0000'),
            'purchase_price': Decimal('200000.00'),
            'current_price': Decimal('216000.00')
        },
        {
            'name': 'HDFC Corporate Bond Fund',
            'investment_type': 'bonds',
            'initial_amount': Decimal('75000.00'),
            'current_value': Decimal('79500.00'),
            'purchase_date': date(2024, 8, 15),
            'quantity': Decimal('750.0000'),
            'purchase_price': Decimal('100.00'),
            'current_price': Decimal('106.00')
        }
    ]
    
    for inv_data in investments_data:
        investment = Investment(
            user_id=user_id,
            name=inv_data['name'],
            investment_type=inv_data['investment_type'],
            initial_amount=inv_data['initial_amount'],
            current_value=inv_data['current_value'],
            purchase_date=inv_data['purchase_date'],
            quantity=inv_data['quantity'],
            purchase_price=inv_data['purchase_price'],
            current_price=inv_data['current_price']
        )
        
        db.session.add(investment)
    
    db.session.commit()
    print(f"Created {len(investments_data)} sample investments")

def update_budget_spent_amounts(user_id):
    """Update budget spent amounts based on actual expenses"""
    print("Updating budget spent amounts...")
    
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    # Get all budgets for current month
    budgets = Budget.query.filter_by(
        user_id=user_id, 
        month=current_month, 
        year=current_year
    ).all()
    
    for budget in budgets:
        # Calculate actual spent amount for this category
        total_spent = db.session.query(
            db.func.coalesce(db.func.sum(Expense.amount), 0)
        ).filter(
            Expense.user_id == user_id,
            Expense.category_id == budget.category_id,
            db.extract('month', Expense.date) == current_month,
            db.extract('year', Expense.date) == current_year
        ).scalar()
        
        budget.spent_amount = Decimal(str(total_spent))
    
    db.session.commit()
    print("Updated budget spent amounts")

def main():
    """Main initialization function"""
    print("Starting AutoLedger database initialization...")
    
    with app.app_context():
        try:
            # Create all tables
            print("Creating database tables...")
            create_tables(app)
            
            # Create sample user
            user = create_sample_user()
            
            # Create sample data
            create_sample_expenses(user.id)
            create_sample_savings_goals(user.id)
            create_sample_budgets(user.id)
            create_sample_transactions(user.id)
            create_sample_bills(user.id)
            create_sample_investments(user.id)
            
            # Update budget amounts
            update_budget_spent_amounts(user.id)
            
            print("\n" + "="*50)
            print("DATABASE INITIALIZATION COMPLETED SUCCESSFULLY!")
            print("="*50)
            print(f"Sample user created:")
            print(f"  Username: {user.username}")
            print(f"  Email: {user.email}")
            print(f"  Password: Demo@123")
            print("\nYou can now:")
            print("1. Run 'python app.py' to start the application")
            print("2. Visit http://localhost:5000 to access AutoLedger")
            print("3. Login with the credentials above")
            print("="*50)
            
        except Exception as e:
            print(f"Error during initialization: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)

if __name__ == '__main__':
    main()