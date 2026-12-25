from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import Numeric
from werkzeug.security import generate_password_hash, check_password_hash
from database import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    full_name = db.Column(db.String(200), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Profile information
    phone = db.Column(db.String(15))
    date_of_birth = db.Column(db.Date)
    monthly_salary = db.Column(Numeric(12, 2), default=0.00)
    currency = db.Column(db.String(3), default='INR')
    
    # Relationships
    expenses = db.relationship('Expense', backref='user', lazy=True, cascade='all, delete-orphan')
    savings_goals = db.relationship('SavingsGoal', backref='user', lazy=True, cascade='all, delete-orphan')
    budgets = db.relationship('Budget', backref='user', lazy=True, cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.username}>'

class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    color = db.Column(db.String(7), default='#4F46E5')  # Hex color code
    icon = db.Column(db.String(50), default='fa-solid fa-circle')  # Font Awesome icon class
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    expenses = db.relationship('Expense', backref='category', lazy=True)
    budgets = db.relationship('Budget', backref='category', lazy=True)
    
    def __repr__(self):
        return f'<Category {self.name}>'

class Expense(db.Model):
    __tablename__ = 'expenses'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    amount = db.Column(Numeric(12, 2), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    payment_method = db.Column(db.String(50))  # Cash, Card, UPI, etc.
    location = db.Column(db.String(200))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Expense {self.amount} - {self.description}>'

class SavingsGoal(db.Model):
    __tablename__ = 'savings_goals'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    target_amount = db.Column(Numeric(12, 2), nullable=False)
    current_amount = db.Column(Numeric(12, 2), default=0.00)
    target_date = db.Column(db.Date)
    image_url = db.Column(db.String(500))  # For product images
    product_url = db.Column(db.String(500))  # Original product URL
    is_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @property
    def progress_percentage(self):
        if self.target_amount <= 0:
            return 0
        return min((float(self.current_amount) / float(self.target_amount)) * 100, 100)
    
    @property
    def remaining_amount(self):
        return max(float(self.target_amount) - float(self.current_amount), 0)
    
    def __repr__(self):
        return f'<SavingsGoal {self.name} - {self.current_amount}/{self.target_amount}>'

class Budget(db.Model):
    __tablename__ = 'budgets'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    month = db.Column(db.Integer, nullable=False)  # 1-12
    year = db.Column(db.Integer, nullable=False)
    budgeted_amount = db.Column(Numeric(12, 2), nullable=False)
    spent_amount = db.Column(Numeric(12, 2), default=0.00)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Unique constraint to prevent duplicate budget entries for same category/month/year
    __table_args__ = (db.UniqueConstraint('user_id', 'category_id', 'month', 'year'),)
    
    @property
    def remaining_amount(self):
        return max(float(self.budgeted_amount) - float(self.spent_amount), 0)
    
    @property
    def percentage_used(self):
        if self.budgeted_amount <= 0:
            return 0
        return min((float(self.spent_amount) / float(self.budgeted_amount)) * 100, 100)
    
    def __repr__(self):
        return f'<Budget {self.category.name} {self.month}/{self.year} - {self.spent_amount}/{self.budgeted_amount}>'

class Transaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    transaction_type = db.Column(db.Enum('income', 'expense', 'transfer', 'savings', name='transaction_types'), nullable=False)
    amount = db.Column(Numeric(12, 2), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    
    # For linking to specific records
    expense_id = db.Column(db.Integer, db.ForeignKey('expenses.id'), nullable=True)
    savings_goal_id = db.Column(db.Integer, db.ForeignKey('savings_goals.id'), nullable=True)
    
    # Additional metadata
    account_from = db.Column(db.String(100))  # Bank account, wallet, etc.
    account_to = db.Column(db.String(100))    # For transfers
    reference_number = db.Column(db.String(100))  # Transaction ID, UPI ref, etc.
    
    # For grouping by month/year (especially for income tracking)
    month = db.Column(db.Integer)  # 1-12
    year = db.Column(db.Integer)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Transaction {self.transaction_type} - {self.amount}>'

class Bill(db.Model):
    __tablename__ = 'bills'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)  # Electricity, Internet, Rent, etc.
    description = db.Column(db.Text)
    amount = db.Column(Numeric(12, 2), nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    
    # Recurring bill settings
    is_recurring = db.Column(db.Boolean, default=False)
    recurring_frequency = db.Column(db.Enum('monthly', 'quarterly', 'yearly', name='recurring_frequencies'), default='monthly')
    
    # Status
    is_paid = db.Column(db.Boolean, default=False)
    paid_date = db.Column(db.Date)
    paid_amount = db.Column(Numeric(12, 2))
    
    # Notifications
    reminder_days_before = db.Column(db.Integer, default=3)  # Remind X days before due date
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Bill {self.name} - {self.amount} due on {self.due_date}>'

class Investment(db.Model):
    __tablename__ = 'investments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)  # Mutual Fund, Stock, etc.
    investment_type = db.Column(db.Enum('stocks', 'mutual_funds', 'fixed_deposit', 'bonds', 'crypto', 'other', name='investment_types'), nullable=False)
    initial_amount = db.Column(Numeric(12, 2), nullable=False)
    current_value = db.Column(Numeric(12, 2), nullable=False)
    purchase_date = db.Column(db.Date, nullable=False)
    
    # Additional details
    quantity = db.Column(Numeric(10, 4))  # Number of shares/units
    purchase_price = db.Column(Numeric(10, 2))  # Price per unit
    current_price = db.Column(Numeric(10, 2))   # Current price per unit
    
    # Performance tracking
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @property
    def total_return(self):
        return float(self.current_value) - float(self.initial_amount)
    
    @property
    def return_percentage(self):
        if self.initial_amount <= 0:
            return 0
        return ((float(self.current_value) - float(self.initial_amount)) / float(self.initial_amount)) * 100
    
    def __repr__(self):
        return f'<Investment {self.name} - {self.current_value}>'

# Helper function to create default categories
def create_default_categories():
    """Create default expense categories if they don't exist"""
    default_categories = [
        {'name': 'Rent & Utilities', 'color': '#8B5CF6', 'icon': 'fa-solid fa-home'},
        {'name': 'Groceries', 'color': '#10B981', 'icon': 'fa-solid fa-shopping-cart'},
        {'name': 'Transport', 'color': '#3B82F6', 'icon': 'fa-solid fa-car'},
        {'name': 'Entertainment', 'color': '#F59E0B', 'icon': 'fa-solid fa-gamepad'},
        {'name': 'Healthcare', 'color': '#EF4444', 'icon': 'fa-solid fa-heart'},
        {'name': 'Education', 'color': '#6366F1', 'icon': 'fa-solid fa-graduation-cap'},
        {'name': 'Food & Dining', 'color': '#F97316', 'icon': 'fa-solid fa-utensils'},
        {'name': 'Shopping', 'color': '#EC4899', 'icon': 'fa-solid fa-bag-shopping'},
        {'name': 'Travel', 'color': '#06B6D4', 'icon': 'fa-solid fa-plane'},
        {'name': 'Bills & Subscriptions', 'color': '#84CC16', 'icon': 'fa-solid fa-file-invoice-dollar'},
        {'name': 'Personal Care', 'color': '#A855F7', 'icon': 'fa-solid fa-spa'},
        {'name': 'Miscellaneous', 'color': '#6B7280', 'icon': 'fa-solid fa-ellipsis'},
    ]
    
    for cat_data in default_categories:
        if not Category.query.filter_by(name=cat_data['name']).first():
            category = Category(**cat_data)
            db.session.add(category)
    
    db.session.commit()