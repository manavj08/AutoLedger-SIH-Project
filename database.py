from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
import logging
import os
from urllib.parse import quote_plus

# Initialize SQLAlchemy
db = SQLAlchemy()

class DatabaseConfig:
    """Database configuration class"""
    
    # Database connection parameters
    DB_TYPE = os.getenv('DB_TYPE', 'sqlite')  # sqlite or mysql
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '3306')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'password')
    DB_NAME = os.getenv('DB_NAME', 'autoledger_db')
    DB_CHARSET = os.getenv('DB_CHARSET', 'utf8mb4')
    
    @classmethod
    def get_database_uri(cls):
        """Generate database URI for SQLAlchemy"""
        if cls.DB_TYPE.lower() == 'mysql':
            # MySQL configuration
            password = quote_plus(cls.DB_PASSWORD)
            return (f"mysql+pymysql://{cls.DB_USER}:{password}@"
                    f"{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"
                    f"?charset={cls.DB_CHARSET}")
        else:
            # SQLite fallback (default)
            db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'autoledger.db')
            return f"sqlite:///{db_path}"
    
    @classmethod
    def get_engine_uri(cls):
        """Generate database URI for creating database"""
        password = quote_plus(cls.DB_PASSWORD)
        
        return (f"mysql+pymysql://{cls.DB_USER}:{password}@"
                f"{cls.DB_HOST}:{cls.DB_PORT}"
                f"?charset={cls.DB_CHARSET}")

def create_database_if_not_exists():
    """Create the database if it doesn't exist"""
    if DatabaseConfig.DB_TYPE.lower() == 'mysql':
        return _create_mysql_database()
    else:
        return _create_sqlite_database()

def _create_mysql_database():
    """Create MySQL database if it doesn't exist"""
    try:
        # Connect without specifying database name
        engine = create_engine(DatabaseConfig.get_engine_uri())
        
        with engine.connect() as conn:
            # Check if database exists
            result = conn.execute(text(f"SHOW DATABASES LIKE '{DatabaseConfig.DB_NAME}'"))
            database_exists = result.fetchone() is not None
            
            if not database_exists:
                # Create database
                conn.execute(text(f"CREATE DATABASE {DatabaseConfig.DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
                print(f"MySQL database '{DatabaseConfig.DB_NAME}' created successfully!")
                logging.info(f"MySQL database '{DatabaseConfig.DB_NAME}' created successfully!")
            else:
                print(f"MySQL database '{DatabaseConfig.DB_NAME}' already exists.")
                logging.info(f"MySQL database '{DatabaseConfig.DB_NAME}' already exists.")
        
        engine.dispose()
        return True
        
    except OperationalError as e:
        print(f"Error connecting to MySQL server: {e}")
        print("💡 Tip: Make sure MySQL is installed and running, or use SQLite by setting DB_TYPE=sqlite in .env")
        logging.error(f"Error connecting to MySQL server: {e}")
        return False
    except Exception as e:
        print(f"Unexpected error creating MySQL database: {e}")
        logging.error(f"Unexpected error creating MySQL database: {e}")
        return False

def _create_sqlite_database():
    """Create SQLite database (file will be created automatically)"""
    try:
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'autoledger.db')
        print(f"Using SQLite database at: {db_path}")
        logging.info(f"Using SQLite database at: {db_path}")
        return True
    except Exception as e:
        print(f"Error setting up SQLite database: {e}")
        logging.error(f"Error setting up SQLite database: {e}")
        return False

def test_database_connection():
    """Test database connection"""
    try:
        engine = create_engine(DatabaseConfig.get_database_uri())
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            if result.fetchone():
                print("Database connection successful!")
                logging.info("Database connection successful!")
                return True
        
        engine.dispose()
        
    except Exception as e:
        print(f"Database connection failed: {e}")
        logging.error(f"Database connection failed: {e}")
        return False

def init_app(app):
    """Initialize database with Flask app"""
    # Set database URI
    app.config['SQLALCHEMY_DATABASE_URI'] = DatabaseConfig.get_database_uri()
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Set engine options based on database type
    if DatabaseConfig.DB_TYPE.lower() == 'mysql':
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'pool_pre_ping': True,
            'pool_recycle': 300,
            'connect_args': {
                'connect_timeout': 20,
                'read_timeout': 20,
                'write_timeout': 20
            }
        }
    else:
        # SQLite engine options
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'pool_pre_ping': True,
            'pool_timeout': 20
        }
    
    # Initialize database with app
    db.init_app(app)
    
    # Create database if it doesn't exist
    if not create_database_if_not_exists():
        raise Exception("Failed to create or connect to database")
    
    # Test connection
    if not test_database_connection():
        raise Exception("Failed to connect to database")
    
    print("Database initialized successfully!")

def create_tables(app):
    """Create all database tables"""
    with app.app_context():
        try:
            # Import models to ensure they are registered
            from models import User, Category, Expense, SavingsGoal, Budget, Transaction, Bill, Investment, create_default_categories
            
            # Create all tables
            db.create_all()
            print("All database tables created successfully!")
            
            # Create default categories
            create_default_categories()
            print("Default categories created!")
            
            return True
            
        except Exception as e:
            print(f"Error creating tables: {e}")
            logging.error(f"Error creating tables: {e}")
            return False

def drop_tables(app):
    """Drop all database tables (use with caution!)"""
    with app.app_context():
        try:
            db.drop_all()
            print("All database tables dropped successfully!")
            return True
            
        except Exception as e:
            print(f"Error dropping tables: {e}")
            logging.error(f"Error dropping tables: {e}")
            return False

def get_db_stats():
    """Get database statistics"""
    try:
        engine = create_engine(DatabaseConfig.get_database_uri())
        
        with engine.connect() as conn:
            # Get table information
            tables_result = conn.execute(text("""
                SELECT TABLE_NAME, TABLE_ROWS, DATA_LENGTH, INDEX_LENGTH 
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = :db_name
            """), {'db_name': DatabaseConfig.DB_NAME})
            
            tables_info = []
            for row in tables_result:
                tables_info.append({
                    'name': row[0],
                    'rows': row[1] or 0,
                    'data_size': row[2] or 0,
                    'index_size': row[3] or 0
                })
            
            # Get database size
            size_result = conn.execute(text("""
                SELECT ROUND(SUM(DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) AS size_mb
                FROM information_schema.TABLES 
                WHERE TABLE_SCHEMA = :db_name
            """), {'db_name': DatabaseConfig.DB_NAME})
            
            db_size = size_result.fetchone()[0] or 0
            
        engine.dispose()
        
        return {
            'database_name': DatabaseConfig.DB_NAME,
            'size_mb': db_size,
            'tables': tables_info,
            'total_tables': len(tables_info)
        }
        
    except Exception as e:
        print(f"Error getting database stats: {e}")
        logging.error(f"Error getting database stats: {e}")
        return None

# Configuration for different environments
class DevelopmentConfig:
    """Development database configuration"""
    SQLALCHEMY_DATABASE_URI = DatabaseConfig.get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True  # Log all SQL statements

class ProductionConfig:
    """Production database configuration"""
    SQLALCHEMY_DATABASE_URI = DatabaseConfig.get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
        'pool_size': 10,
        'max_overflow': 20
    }

class TestingConfig:
    """Testing database configuration"""
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    TESTING = True

# Environment configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}