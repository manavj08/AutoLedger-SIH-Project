import os
from datetime import timedelta
from urllib.parse import quote_plus
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-change-this-in-production'
    
    # Database Configuration
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '3306')
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'password')
    DB_NAME = os.environ.get('DB_NAME', 'autoledger_db')
    DB_CHARSET = os.environ.get('DB_CHARSET', 'utf8mb4')
    
    # Database URI
    @classmethod
    def get_database_uri(cls):
        password = quote_plus(cls.DB_PASSWORD)
        return (f"mysql+pymysql://{cls.DB_USER}:{password}@"
                f"{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"
                f"?charset={cls.DB_CHARSET}")
    
    # SQLALCHEMY_DATABASE_URI will be set dynamically
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
        'pool_timeout': 20,
        'pool_size': 10,
        'max_overflow': 0
    }
    
    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Security Headers
    SECURITY_HEADERS = {
        'X-Frame-Options': 'DENY',
        'X-Content-Type-Options': 'nosniff',
        'X-XSS-Protection': '1; mode=block',
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains'
    }
    
    # File Upload Configuration
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'csv', 'xlsx'}
    
    # Email Configuration
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', '587'))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER')
    
    # Application Settings
    APP_NAME = 'AutoLedger'
    APP_VERSION = '1.0.0'
    APP_DESCRIPTION = 'Personal Finance Management System'
    
    # Pagination
    EXPENSES_PER_PAGE = 20
    TRANSACTIONS_PER_PAGE = 50
    GOALS_PER_PAGE = 12
    
    # Financial Settings
    DEFAULT_CURRENCY = 'INR'
    DEFAULT_CURRENCY_SYMBOL = '₹'
    DECIMAL_PLACES = 2
    
    # Date and Time
    TIMEZONE = 'Asia/Kolkata'
    DATE_FORMAT = '%d-%m-%Y'
    DATETIME_FORMAT = '%d-%m-%Y %H:%M'
    
    # API Settings
    API_RATE_LIMIT = "100 per hour"
    API_RATE_LIMIT_STORAGE_URL = "redis://localhost:6379"
    
    # Cache Configuration
    CACHE_TYPE = 'simple'  # Use 'redis' for production
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'autoledger.log')
    LOG_MAX_BYTES = 10485760  # 10MB
    LOG_BACKUP_COUNT = 5
    
    # Background Tasks (Celery)
    CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379')
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379')
    
    # External API Keys (for financial data, news, etc.)
    ALPHA_VANTAGE_API_KEY = os.environ.get('ALPHA_VANTAGE_API_KEY')
    NEWS_API_KEY = os.environ.get('NEWS_API_KEY')
    
    # Budget and Financial Rules
    DEFAULT_EMERGENCY_FUND_MONTHS = 6
    HIGH_EXPENSE_THRESHOLD = 0.3  # 30% of budget
    SAVINGS_RATE_TARGET = 0.2    # 20% savings rate target
    
    # Notification Settings
    EMAIL_NOTIFICATIONS = True
    BUDGET_ALERT_THRESHOLD = 0.8  # Alert when 80% of budget is spent
    BILL_REMINDER_DAYS = 3        # Days before bill due date to send reminder
    
    # Security Settings
    PASSWORD_MIN_LENGTH = 8
    PASSWORD_REQUIRE_UPPERCASE = True
    PASSWORD_REQUIRE_LOWERCASE = True
    PASSWORD_REQUIRE_NUMBERS = True
    PASSWORD_REQUIRE_SPECIAL = True
    
    # Session timeout (in minutes)
    SESSION_TIMEOUT = 30
    
    # Maximum login attempts before lockout
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION = timedelta(minutes=30)

class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    SQLALCHEMY_ECHO = True
    
    # Less strict security for development
    SESSION_COOKIE_SECURE = False
    WTF_CSRF_ENABLED = False
    
    # Development database (can be different from production)
    DB_NAME = os.environ.get('DEV_DB_NAME', 'autoledger_dev_db')
    
    # Debugging
    EXPLAIN_TEMPLATE_LOADING = False
    
    # Development email settings (use console backend)
    MAIL_SUPPRESS_SEND = False
    TESTING = False

class TestingConfig(Config):
    """Testing environment configuration"""
    TESTING = True
    DEBUG = True
    WTF_CSRF_ENABLED = False
    
    # Use in-memory SQLite for testing
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
    # Disable email sending during tests
    MAIL_SUPPRESS_SEND = True
    
    # Fast password hashing for tests
    BCRYPT_LOG_ROUNDS = 4
    
    # Shorter session lifetime for tests
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=5)

class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    
    # Enhanced security for production
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    
    # Production database settings
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
        'pool_size': 20,
        'max_overflow': 30,
        'pool_timeout': 30
    }
    
    # Enhanced logging for production
    LOG_LEVEL = 'WARNING'
    
    # Production cache (Redis)
    CACHE_TYPE = 'redis'
    CACHE_REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379')
    
    # Production email settings
    MAIL_SUPPRESS_SEND = False
    
    # Stronger password requirements
    PASSWORD_MIN_LENGTH = 10

class StagingConfig(Config):
    """Staging environment configuration"""
    DEBUG = False
    TESTING = False
    
    # Staging database
    DB_NAME = os.environ.get('STAGING_DB_NAME', 'autoledger_staging_db')
    
    # Moderate security settings
    SESSION_COOKIE_SECURE = True
    
    # Staging-specific settings
    LOG_LEVEL = 'INFO'

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'staging': StagingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

def get_config(config_name=None):
    """Get configuration based on environment"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default'])

# Application Constants
class AppConstants:
    """Application-wide constants"""
    
    # Categories
    DEFAULT_CATEGORIES = [
        'Rent & Utilities',
        'Groceries',
        'Transport',
        'Entertainment',
        'Healthcare',
        'Education',
        'Food & Dining',
        'Shopping',
        'Travel',
        'Bills & Subscriptions',
        'Personal Care',
        'Miscellaneous'
    ]
    
    # Transaction Types
    TRANSACTION_TYPES = ['income', 'expense', 'transfer', 'savings']
    
    # Investment Types
    INVESTMENT_TYPES = ['stocks', 'mutual_funds', 'fixed_deposit', 'bonds', 'crypto', 'other']
    
    # Bill Frequencies
    BILL_FREQUENCIES = ['monthly', 'quarterly', 'yearly']
    
    # Date Ranges for Filters
    DATE_RANGES = [
        'Last 7 days',
        'Last 30 days', 
        'Last 3 months',
        'Last 6 months',
        'Last year',
        'All time'
    ]
    
    # Sort Options
    SORT_OPTIONS = [
        'Date (Newest)',
        'Date (Oldest)', 
        'Amount (Highest)',
        'Amount (Lowest)'
    ]
    
    # Budget Categories Colors
    CATEGORY_COLORS = {
        'Rent & Utilities': '#8B5CF6',
        'Groceries': '#10B981',
        'Transport': '#3B82F6',
        'Entertainment': '#F59E0B',
        'Healthcare': '#EF4444',
        'Education': '#6366F1',
        'Food & Dining': '#F97316',
        'Shopping': '#EC4899',
        'Travel': '#06B6D4',
        'Bills & Subscriptions': '#84CC16',
        'Personal Care': '#A855F7',
        'Miscellaneous': '#6B7280'
    }
    
    # Financial Health Status
    EMERGENCY_FUND_STATUS = {
        'excellent': 'You have an excellent emergency fund!',
        'good': 'Your emergency fund is in good shape.',
        'fair': 'Consider building your emergency fund.',
        'poor': 'Your emergency fund needs immediate attention.'
    }
    
    # Savings Rate Categories
    SAVINGS_RATE_CATEGORIES = {
        'excellent': 30,  # 30% and above
        'good': 20,       # 20-29%
        'fair': 10,       # 10-19%
        'poor': 0         # Below 10%
    }

# Validation Rules
class ValidationRules:
    """Validation rules for forms and API inputs"""
    
    # User Registration
    USERNAME_MIN_LENGTH = 3
    USERNAME_MAX_LENGTH = 50
    EMAIL_MAX_LENGTH = 120
    FULL_NAME_MAX_LENGTH = 200
    
    # Financial Data
    AMOUNT_MIN = 0.01
    AMOUNT_MAX = 999999999.99
    DESCRIPTION_MAX_LENGTH = 500
    
    # Goals
    GOAL_NAME_MAX_LENGTH = 200
    GOAL_DESCRIPTION_MAX_LENGTH = 1000
    
    # Categories
    CATEGORY_NAME_MAX_LENGTH = 100
    
    # Bills
    BILL_NAME_MAX_LENGTH = 200