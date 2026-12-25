#!/usr/bin/env python3
"""
XAMPP MySQL setup script for AutoLedger
This script is specifically designed for XAMPP users
"""

import os
import sys
import subprocess
from pathlib import Path

def check_xampp_status():
    """Check if XAMPP MySQL is running"""
    print("🔍 Checking XAMPP MySQL status...")
    
    try:
        # Check if MySQL service is running (XAMPP usually uses MySQL80 or MySQL57)
        services_to_check = ['MySQL80', 'MySQL57', 'MySQL', 'mysql']
        
        for service in services_to_check:
            result = subprocess.run(['sc', 'query', service], 
                                  capture_output=True, text=True, shell=True)
            
            if result.returncode == 0 and 'RUNNING' in result.stdout:
                print(f"✅ MySQL service '{service}' is running")
                return True
        
        # If no service found, check if XAMPP is installed
        xampp_paths = [
            'C:\\xampp\\mysql\\bin\\mysql.exe',
            'D:\\xampp\\mysql\\bin\\mysql.exe',
            'E:\\xampp\\mysql\\bin\\mysql.exe'
        ]
        
        for path in xampp_paths:
            if os.path.exists(path):
                print(f"✅ Found XAMPP installation at {os.path.dirname(os.path.dirname(path))}")
                print("⚠️ MySQL service not running. Please start it from XAMPP Control Panel")
                return False
        
        print("❌ XAMPP MySQL not found or not running")
        print("💡 Please:")
        print("   1. Install XAMPP from https://www.apachefriends.org/")
        print("   2. Start MySQL from XAMPP Control Panel")
        return False
        
    except Exception as e:
        print(f"❌ Error checking XAMPP status: {e}")
        return False

def test_mysql_connection():
    """Test MySQL connection with XAMPP default settings"""
    print("\n🔍 Testing MySQL connection...")
    
    try:
        import pymysql
        
        # XAMPP default MySQL settings
        connection_params = {
            'host': 'localhost',
            'port': 3306,
            'user': 'root',
            'password': '',  # XAMPP default has no password
            'charset': 'utf8mb4'
        }
        
        print(f"Connecting to MySQL at {connection_params['host']}:{connection_params['port']} as {connection_params['user']}")
        
        # Test connection
        connection = pymysql.connect(**connection_params)
        print("✅ MySQL connection successful!")
        
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"✅ MySQL Version: {version[0]}")
        
        cursor.close()
        connection.close()
        return True
        
    except ImportError:
        print("❌ PyMySQL not installed")
        print("Installing PyMySQL...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'pymysql'], check=True)
            print("✅ PyMySQL installed successfully")
            return test_mysql_connection()  # Retry after installation
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install PyMySQL: {e}")
            return False
            
    except pymysql.Error as e:
        print(f"❌ MySQL connection failed: {e}")
        print("\n💡 Troubleshooting:")
        print("   1. Make sure XAMPP is installed")
        print("   2. Start MySQL from XAMPP Control Panel")
        print("   3. Check if port 3306 is available")
        print("   4. Try accessing http://localhost/phpmyadmin/ in your browser")
        return False

def create_database():
    """Create AutoLedger database"""
    print("\n🔧 Creating AutoLedger database...")
    
    try:
        import pymysql
        
        connection = pymysql.connect(
            host='localhost',
            port=3306,
            user='root',
            password='',
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS autoledger_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("✅ Database 'autoledger_db' created successfully")
        
        # Verify database creation
        cursor.execute("SHOW DATABASES LIKE 'autoledger_db'")
        if cursor.fetchone():
            print("✅ Database verification successful")
        
        cursor.close()
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ Database creation failed: {e}")
        return False

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing required packages...")
    
    packages = [
        'Flask>=3.0.0',
        'Flask-SQLAlchemy>=3.1.1',
        'SQLAlchemy>=2.0.0',
        'PyMySQL>=1.1.0',
        'python-dotenv>=1.0.0',
        'PyJWT>=2.8.0',
        'Werkzeug>=3.0.0'
    ]
    
    for package in packages:
        print(f"Installing {package}...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', package], 
                         check=True, capture_output=True)
            print(f"✅ {package} installed")
        except subprocess.CalledProcessError as e:
            print(f"⚠️ Warning: Could not install {package}")
    
    return True

def setup_database_tables():
    """Set up database tables"""
    print("\n🏗️ Setting up database tables...")
    
    try:
        # Import after ensuring dependencies are installed
        from app import app
        from database import db
        from models import create_default_categories
        
        with app.app_context():
            # Create all tables
            db.create_all()
            print("✅ Database tables created successfully")
            
            # Create default categories
            create_default_categories()
            print("✅ Default categories created")
            
        return True
        
    except Exception as e:
        print(f"❌ Table setup failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_sample_data():
    """Create sample data"""
    print("\n📊 Creating sample data...")
    
    try:
        # Import the initialization script
        import sys
        sys.path.append(os.path.dirname(__file__))
        
        from init_db import (create_sample_user, create_sample_expenses, 
                           create_sample_savings_goals, create_sample_budgets,
                           create_sample_transactions, update_budget_spent_amounts)
        from app import app
        
        with app.app_context():
            # Create sample user
            user = create_sample_user()
            
            # Create sample data
            create_sample_expenses(user.id)
            create_sample_savings_goals(user.id)
            create_sample_budgets(user.id)
            create_sample_transactions(user.id)
            
            # Update budget amounts
            update_budget_spent_amounts(user.id)
            
            print("✅ Sample data created successfully")
            print(f"Sample user: {user.username} / Demo@123")
            
        return True
        
    except Exception as e:
        print(f"❌ Sample data creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main setup function"""
    print("🚀 AutoLedger XAMPP Setup")
    print("=" * 40)
    print("This script will set up AutoLedger with XAMPP MySQL")
    print("=" * 40)
    
    # Step 1: Check XAMPP status
    if not check_xampp_status():
        print("\n❌ XAMPP MySQL is not running")
        print("Please start MySQL from XAMPP Control Panel and try again")
        return False
    
    # Step 2: Install dependencies
    print("\n📋 Step 1: Installing dependencies...")
    install_dependencies()
    
    # Step 3: Test MySQL connection
    print("\n📋 Step 2: Testing MySQL connection...")
    if not test_mysql_connection():
        return False
    
    # Step 4: Create database
    print("\n📋 Step 3: Creating database...")
    if not create_database():
        return False
    
    # Step 5: Set up tables
    print("\n📋 Step 4: Setting up tables...")
    if not setup_database_tables():
        return False
    
    # Step 6: Create sample data (optional)
    print("\n📋 Step 5: Sample data...")
    try:
        answer = input("Create sample data for testing? [Y/n]: ").strip().lower()
        if answer in ['', 'y', 'yes']:
            create_sample_data()
    except KeyboardInterrupt:
        print("\nSkipping sample data creation")
    
    # Success message
    print("\n" + "=" * 40)
    print("🎉 AutoLedger setup completed successfully!")
    print("=" * 40)
    print("📊 Database: MySQL (XAMPP)")
    print("🗄️ Database name: autoledger_db")
    print("🌐 You can manage the database at: http://localhost/phpmyadmin/")
    
    print("\n🚀 Next steps:")
    print("1. Run: python app.py")
    print("2. Open: http://localhost:5000")
    print("3. Login: demo / Demo@123")
    
    print("\n💡 Tips:")
    print("- Keep XAMPP running while using AutoLedger")
    print("- You can backup your database from phpMyAdmin")
    print("- Check http://localhost/phpmyadmin/ to view your data")
    
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user")
    except Exception as e:
        print(f"\n❌ Setup failed with error: {e}")
        import traceback
        traceback.print_exc()