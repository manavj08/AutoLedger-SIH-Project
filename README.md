# AutoLedger - Personal Finance Management System

AutoLedger is a comprehensive personal finance management system built with Python Flask and MySQL. It helps users track expenses, manage budgets, set savings goals, and gain insights into their financial health.

## Features

### Core Features
- **User Authentication**: Secure login/registration with password hashing
- **Expense Tracking**: Record and categorize expenses with detailed information
- **Budget Management**: Set monthly budgets and track spending by category
- **Savings Goals**: Create and track progress toward financial goals
- **Financial Dashboard**: Visual overview of financial health and metrics
- **Transaction History**: Complete record of income, expenses, and transfers
- **Bill Management**: Track recurring bills and payment reminders
- **Investment Tracking**: Monitor investment portfolios and performance

### Advanced Features
- **Financial Analytics**: Spending trends, category breakdowns, and insights
- **Budget Variance Analysis**: Compare actual spending vs budgeted amounts
- **Emergency Fund Calculator**: Assess financial preparedness
- **Automated Calculations**: Real-time financial metrics and ratios
- **RESTful API**: Complete API for mobile apps and integrations
- **Responsive Design**: Works on desktop, tablet, and mobile devices

## Technology Stack

### Backend
- **Python 3.8+**
- **Flask** - Web framework
- **SQLAlchemy** - ORM for database operations
- **MySQL** - Primary database
- **PyMySQL** - MySQL database driver

### Frontend
- **HTML5/CSS3**
- **Tailwind CSS** - Utility-first CSS framework
- **JavaScript (ES6+)**
- **Chart.js** - Data visualization
- **Font Awesome** - Icons

### Security
- **Werkzeug** - Password hashing and security utilities
- **PyJWT** - JSON Web Token authentication
- **Flask-Session** - Secure session management

## Prerequisites

Before setting up AutoLedger, ensure you have:

1. **Python 3.8 or higher** installed
2. **MySQL Server** (5.7+ or 8.0+) installed and running
3. **pip** package manager
4. **Git** (optional, for version control)

## Installation & Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd AutoLedger-SIH-Project
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\\Scripts\\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. XAMPP Database Setup

#### Option A: Automated Setup (Recommended)
1. **Start XAMPP MySQL**:
   - Open XAMPP Control Panel
   - Click "Start" next to MySQL
   - Wait for MySQL to show "Running" status

2. **Run AutoLedger Setup**:
   ```bash
   python setup_xampp.py
   ```
   This will automatically:
   - Install required packages
   - Create the database
   - Set up all tables
   - Add sample data

#### Option B: Manual Setup
1. **Create Database Manually**:
   - Go to http://localhost/phpmyadmin/
   - Click "New" to create database
   - Name: `autoledger_db`
   - Collation: `utf8mb4_unicode_ci`

2. **Initialize Tables**:
   ```bash
   python init_db.py
   ```

### 5. Configuration

The `.env` file is already configured for XAMPP defaults:
```env
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=          # Empty (XAMPP default)
DB_NAME=autoledger_db
```

### 6. Start the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

### 8. Login with Demo Account

- **Username**: `demo`
- **Password**: `Demo@123`

##  Usage Guide

### Dashboard
The dashboard provides an overview of your financial health including:
- Monthly income vs expenses
- Budget progress by category
- Savings goals progress
- Recent transactions
- Financial insights

### Adding Expenses
1. Navigate to the Expenses page
2. Click "Add Expense"
3. Fill in the expense details:
   - Amount
   - Description
   - Category
   - Date
   - Payment method (optional)

### Setting Up Budgets
1. Go to the Budget section
2. Set monthly budget amounts for each category
3. Track your spending against budgeted amounts
4. Receive alerts when approaching budget limits

### Creating Savings Goals
1. Navigate to Savings Goals
2. Click "Add New Goal"
3. Set target amount and deadline
4. Track progress and add contributions

### Viewing Analytics
Access detailed analytics including:
- Spending trends over time
- Category-wise expense breakdown
- Budget variance analysis
- Financial health scores

##  API Documentation

AutoLedger provides a comprehensive REST API for all operations:

### Authentication Endpoints
- `POST /login_user` - User login
- `POST /register` - User registration
- `GET /logout` - User logout

### Expense Management
- `GET /api/expenses` - List expenses with filtering
- `POST /api/expenses` - Create new expense
- `PUT /api/expenses` - Update expense
- `DELETE /api/expenses` - Delete expense

### Savings Goals
- `GET /api/savings-goals` - List savings goals
- `POST /api/savings-goals` - Create new goal
- `PUT /api/savings-goals` - Update goal progress

### Budget Management
- `GET /api/budgets` - Get budget data
- `POST /api/budgets` - Create/update budgets

### Analytics
- `GET /api/analytics/spending-trends` - Get spending trends
- `GET /api/analytics/category-breakdown` - Category analysis
- `GET /api/dashboard` - Dashboard summary data

##  Project Structure

```
AutoLedger-SIH-Project/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── database.py            # Database connection and setup
├── models.py              # SQLAlchemy database models
├── calculations.py        # Financial calculation utilities
├── auth.py               # Authentication utilities
├── api_routes.py         # REST API endpoints
├── init_db.py            # Database initialization script
├── setup_xampp.py        # XAMPP setup script
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables
├── .gitignore           # Git ignore file
├── README.md            # Documentation
└── templates/           # HTML templates
    └── Employee/        # User interface templates
        ├── employee.html     # Dashboard
        ├── expenses.html     # Expense management
        ├── savings.html      # Savings goals
        ├── login.html        # Login page
        └── ...
```

##  Security Features

- **Password Hashing**: Uses Werkzeug's secure password hashing
- **Session Management**: Secure session handling with timeouts
- **SQL Injection Prevention**: SQLAlchemy ORM prevents SQL injection
- **CSRF Protection**: Built-in CSRF protection for forms
- **Input Validation**: Server-side validation for all inputs
- **Authentication Required**: Protected routes require authentication

##  Testing

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-flask

# Run tests
pytest tests/
```

### Sample Data
The `init_db.py` script creates comprehensive sample data including:
- Sample user account
- Realistic expense transactions
- Budget allocations
- Savings goals with progress
- Bill reminders
- Investment portfolio data

##  Deployment

### Production Configuration
1. Update `.env` for production:
   ```env
   FLASK_ENV=production
   FLASK_DEBUG=False
   SECRET_KEY=your-production-secret-key
   ```

2. Use a production WSGI server:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

### Database Backup
```bash
# Backup database
mysqldump -u username -p autoledger_db > backup.sql

# Restore database
mysql -u username -p autoledger_db < backup.sql
```

##  Performance Optimization

- **Database Indexing**: Optimized queries with proper indexes
- **Connection Pooling**: Efficient database connection management
- **Caching**: Session-based caching for improved performance
- **Pagination**: Large datasets are paginated for better UX
- **Lazy Loading**: Optimized SQLAlchemy relationships

##  Troubleshooting

### Common Issues

**Database Connection Error**
- Verify MySQL is running
- Check database credentials in `.env`
- Ensure database exists

**Import Errors**
- Activate virtual environment
- Install all dependencies: `pip install -r requirements.txt`

**Permission Errors**
- Check file permissions
- Run with appropriate user privileges

**Port Already in Use**
- Change port in `app.py`: `app.run(port=5001)`
- Kill process using port 5000

##  Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Create Pull Request

##  License

This project is licensed under the MIT License - see the LICENSE file for details.

##  Support

For support and questions:
- Create an issue on the repository
- Email: support@autoledger.com
- Documentation: [Wiki](link-to-wiki)

##  Future Enhancements

- **Mobile App**: React Native mobile application
- **Bank Integration**: Automatic transaction import from banks
- **Investment Analysis**: Advanced portfolio analytics
- **Multi-Currency**: Support for multiple currencies
- **Notifications**: Email/SMS notifications for bills and budgets
- **Data Export**: CSV/PDF export functionality
- **Advanced Reporting**: Comprehensive financial reports
- **Goal Automation**: Automatic savings transfers

---

**AutoLedger** - Take control of your finances! 