from sqlalchemy import func, and_, extract, desc
from sqlalchemy.orm import sessionmaker
from datetime import datetime, date, timedelta
from decimal import Decimal
import calendar

class FinancialCalculator:
    """
    A comprehensive financial calculator for the AutoLedger application.
    Provides calculations for budgets, savings, expenses, and financial metrics.
    """
    
    def __init__(self):
        self.db = None
        
    def set_db(self, db):
        """Set database instance"""
        self.db = db
    
    def get_monthly_income(self, user_id, month=None, year=None):
        """Calculate total monthly income for a user"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
            
        try:
            from models import Transaction, User
            
            # Get salary from user profile
            user = User.query.get(user_id)
            monthly_salary = float(user.monthly_salary or 0)
            
            # Get additional income from transactions
            additional_income = self.db.session.query(
                func.coalesce(func.sum(Transaction.amount), 0)
            ).filter(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.transaction_type == 'income',
                    extract('month', Transaction.date) == month,
                    extract('year', Transaction.date) == year
                )
            ).scalar()
            
            return monthly_salary + float(additional_income or 0)
            
        except Exception as e:
            print(f"Error calculating monthly income: {e}")
            return 0.0
    
    def get_monthly_expenses(self, user_id, month=None, year=None):
        """Calculate total monthly expenses for a user"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
            
        try:
            from models import Expense
            
            total_expenses = self.db.session.query(
                func.coalesce(func.sum(Expense.amount), 0)
            ).filter(
                and_(
                    Expense.user_id == user_id,
                    extract('month', Expense.date) == month,
                    extract('year', Expense.date) == year
                )
            ).scalar()
            
            return float(total_expenses or 0)
            
        except Exception as e:
            print(f"Error calculating monthly expenses: {e}")
            return 0.0
    
    def get_total_savings(self, user_id):
        """Calculate total savings across all goals"""
        try:
            from models import SavingsGoal
            
            total_savings = self.db.session.query(
                func.coalesce(func.sum(SavingsGoal.current_amount), 0)
            ).filter(SavingsGoal.user_id == user_id).scalar()
            
            return float(total_savings or 0)
            
        except Exception as e:
            print(f"Error calculating total savings: {e}")
            return 0.0
    
    def calculate_savings_rate(self, monthly_income, monthly_expenses):
        """Calculate savings rate as a percentage"""
        if monthly_income <= 0:
            return 0.0
        
        savings = monthly_income - monthly_expenses
        savings_rate = (savings / monthly_income) * 100
        
        return max(savings_rate, 0.0)  # Don't return negative savings rates
    
    def get_budget_breakdown(self, user_id, month=None, year=None):
        """Get detailed budget breakdown by category"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        try:
            from models import Category, Expense, Budget
            
            # Get all categories
            categories = Category.query.all()
            budget_data = {}
            
            for category in categories:
                # Get budgeted amount for this category
                budget = Budget.query.filter_by(
                    user_id=user_id,
                    category_id=category.id,
                    month=month,
                    year=year
                ).first()
                
                budgeted_amount = float(budget.budgeted_amount) if budget else 0.0
                
                # Get actual expenses for this category
                actual_expenses = self.db.session.query(
                    func.coalesce(func.sum(Expense.amount), 0)
                ).filter(
                    and_(
                        Expense.user_id == user_id,
                        Expense.category_id == category.id,
                        extract('month', Expense.date) == month,
                        extract('year', Expense.date) == year
                    )
                ).scalar()
                
                actual_amount = float(actual_expenses or 0)
                
                # Map category names to expected keys
                category_key = self._map_category_name(category.name)
                
                budget_data[f"{category_key}_budget"] = budgeted_amount
                budget_data[f"{category_key}_spent"] = actual_amount
                budget_data[category_key] = actual_amount
            
            return budget_data
            
        except Exception as e:
            print(f"Error getting budget breakdown: {e}")
            return {}
    
    def _map_category_name(self, category_name):
        """Map category names to template variables"""
        mapping = {
            'Rent & Utilities': 'rent',
            'Groceries': 'groceries',
            'Transport': 'transport',
            'Entertainment': 'entertainment',
            'Food & Dining': 'dining',
            'Shopping': 'shopping',
            'Healthcare': 'healthcare',
            'Bills & Subscriptions': 'bills'
        }
        
        return mapping.get(category_name, category_name.lower().replace(' ', '_').replace('&', 'and'))
    
    def get_expense_trends(self, user_id, months=6):
        """Get expense trends over the last N months"""
        try:
            from models import Expense
            
            end_date = date.today()
            start_date = end_date.replace(month=end_date.month - months + 1) if end_date.month > months else \
                       date(end_date.year - 1, 12 - (months - end_date.month) + 1, 1)
            
            # Get monthly expense totals
            monthly_expenses = self.db.session.query(
                extract('year', Expense.date).label('year'),
                extract('month', Expense.date).label('month'),
                func.sum(Expense.amount).label('total_amount')
            ).filter(
                and_(
                    Expense.user_id == user_id,
                    Expense.date >= start_date,
                    Expense.date <= end_date
                )
            ).group_by(
                extract('year', Expense.date),
                extract('month', Expense.date)
            ).order_by(
                extract('year', Expense.date),
                extract('month', Expense.date)
            ).all()
            
            trends = []
            for expense in monthly_expenses:
                month_name = calendar.month_name[int(expense.month)]
                trends.append({
                    'month': month_name,
                    'year': int(expense.year),
                    'amount': float(expense.total_amount)
                })
            
            return trends
            
        except Exception as e:
            print(f"Error getting expense trends: {e}")
            return []
    
    def get_category_breakdown(self, user_id, month=None, year=None):
        """Get expense breakdown by category"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        try:
            from models import Category, Expense
            
            category_expenses = self.db.session.query(
                Category.name,
                Category.color,
                Category.icon,
                func.sum(Expense.amount).label('total_amount'),
                func.count(Expense.id).label('transaction_count')
            ).join(
                Expense, Category.id == Expense.category_id
            ).filter(
                and_(
                    Expense.user_id == user_id,
                    extract('month', Expense.date) == month,
                    extract('year', Expense.date) == year
                )
            ).group_by(
                Category.id, Category.name, Category.color, Category.icon
            ).order_by(desc(func.sum(Expense.amount))).all()
            
            breakdown = []
            total_expenses = sum(float(exp.total_amount) for exp in category_expenses)
            
            for expense in category_expenses:
                percentage = (float(expense.total_amount) / total_expenses * 100) if total_expenses > 0 else 0
                breakdown.append({
                    'category': expense.name,
                    'amount': float(expense.total_amount),
                    'percentage': round(percentage, 1),
                    'transaction_count': expense.transaction_count,
                    'color': expense.color,
                    'icon': expense.icon
                })
            
            return breakdown
            
        except Exception as e:
            print(f"Error getting category breakdown: {e}")
            return []
    
    def calculate_budget_variance(self, user_id, month=None, year=None):
        """Calculate variance between budgeted and actual expenses"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        try:
            from models import Budget, Category
            
            budgets = Budget.query.filter_by(
                user_id=user_id,
                month=month,
                year=year
            ).all()
            
            variances = []
            total_budgeted = 0
            total_spent = 0
            
            for budget in budgets:
                actual_spent = self.get_category_expenses(
                    user_id, budget.category_id, month, year
                )
                
                variance_amount = float(budget.budgeted_amount) - actual_spent
                variance_percentage = (variance_amount / float(budget.budgeted_amount) * 100) \
                                    if budget.budgeted_amount > 0 else 0
                
                variances.append({
                    'category': budget.category.name,
                    'budgeted': float(budget.budgeted_amount),
                    'actual': actual_spent,
                    'variance_amount': variance_amount,
                    'variance_percentage': round(variance_percentage, 1),
                    'status': 'under' if variance_amount >= 0 else 'over'
                })
                
                total_budgeted += float(budget.budgeted_amount)
                total_spent += actual_spent
            
            overall_variance = {
                'total_budgeted': total_budgeted,
                'total_spent': total_spent,
                'total_variance': total_budgeted - total_spent,
                'variance_percentage': ((total_budgeted - total_spent) / total_budgeted * 100) 
                                     if total_budgeted > 0 else 0
            }
            
            return {
                'categories': variances,
                'overall': overall_variance
            }
            
        except Exception as e:
            print(f"Error calculating budget variance: {e}")
            return {'categories': [], 'overall': {}}
    
    def get_category_expenses(self, user_id, category_id, month, year):
        """Get total expenses for a specific category in a month"""
        try:
            from models import Expense
            
            total = self.db.session.query(
                func.coalesce(func.sum(Expense.amount), 0)
            ).filter(
                and_(
                    Expense.user_id == user_id,
                    Expense.category_id == category_id,
                    extract('month', Expense.date) == month,
                    extract('year', Expense.date) == year
                )
            ).scalar()
            
            return float(total or 0)
            
        except Exception as e:
            print(f"Error getting category expenses: {e}")
            return 0.0
    
    def predict_monthly_expenses(self, user_id, months_history=6):
        """Predict next month's expenses based on historical data"""
        try:
            from models import Expense
            
            # Get historical monthly averages
            end_date = date.today()
            start_date = end_date - timedelta(days=months_history * 30)
            
            avg_expenses = self.db.session.query(
                func.avg(func.sum(Expense.amount))
            ).filter(
                and_(
                    Expense.user_id == user_id,
                    Expense.date >= start_date,
                    Expense.date <= end_date
                )
            ).group_by(
                extract('year', Expense.date),
                extract('month', Expense.date)
            ).scalar()
            
            return float(avg_expenses or 0)
            
        except Exception as e:
            print(f"Error predicting monthly expenses: {e}")
            return 0.0
    
    def calculate_emergency_fund_status(self, user_id):
        """Calculate emergency fund status (recommended 3-6 months of expenses)"""
        try:
            monthly_expenses = self.get_monthly_expenses(user_id)
            total_savings = self.get_total_savings(user_id)
            
            if monthly_expenses <= 0:
                return {
                    'months_covered': 0,
                    'recommended_min': 0,
                    'recommended_max': 0,
                    'current_amount': total_savings,
                    'shortfall': 0,
                    'status': 'unknown'
                }
            
            months_covered = total_savings / monthly_expenses
            recommended_min = monthly_expenses * 3
            recommended_max = monthly_expenses * 6
            
            if total_savings >= recommended_max:
                status = 'excellent'
            elif total_savings >= recommended_min:
                status = 'good'
            elif total_savings >= monthly_expenses:
                status = 'fair'
            else:
                status = 'poor'
            
            return {
                'months_covered': round(months_covered, 1),
                'recommended_min': recommended_min,
                'recommended_max': recommended_max,
                'current_amount': total_savings,
                'shortfall': max(recommended_min - total_savings, 0),
                'status': status
            }
            
        except Exception as e:
            print(f"Error calculating emergency fund status: {e}")
            return {}
    
    def get_spending_insights(self, user_id, month=None, year=None):
        """Generate spending insights and recommendations"""
        try:
            budget_breakdown = self.get_budget_breakdown(user_id, month, year)
            category_breakdown = self.get_category_breakdown(user_id, month, year)
            trends = self.get_expense_trends(user_id, 3)
            
            insights = []
            
            # Check for overspending in categories
            for category in category_breakdown:
                if category['percentage'] > 30:
                    insights.append({
                        'type': 'warning',
                        'title': f'High spending in {category["category"]}',
                        'description': f'You\'re spending {category["percentage"]:.1f}% of your budget on {category["category"]}. Consider reviewing these expenses.',
                        'category': category['category']
                    })
            
            # Check spending trends
            if len(trends) >= 2:
                recent_spending = trends[-1]['amount']
                previous_spending = trends[-2]['amount']
                change_percentage = ((recent_spending - previous_spending) / previous_spending * 100) if previous_spending > 0 else 0
                
                if change_percentage > 20:
                    insights.append({
                        'type': 'alert',
                        'title': 'Spending increased significantly',
                        'description': f'Your spending increased by {change_percentage:.1f}% compared to last month.',
                        'category': 'overall'
                    })
                elif change_percentage < -10:
                    insights.append({
                        'type': 'positive',
                        'title': 'Great job reducing expenses!',
                        'description': f'You reduced your spending by {abs(change_percentage):.1f}% compared to last month.',
                        'category': 'overall'
                    })
            
            return insights
            
        except Exception as e:
            print(f"Error generating spending insights: {e}")
            return []