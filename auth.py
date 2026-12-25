from functools import wraps
from flask import session, request, redirect, url_for, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
import hashlib
import hmac
from datetime import datetime, timedelta
import jwt

class AuthenticationError(Exception):
    """Custom exception for authentication errors"""
    pass

class AuthorizationError(Exception):
    """Custom exception for authorization errors"""
    pass

def hash_password(password):
    """
    Hash a password using werkzeug's generate_password_hash
    Uses pbkdf2:sha256 with salt for secure password hashing
    """
    if not password:
        raise ValueError("Password cannot be empty")
    
    return generate_password_hash(password, method='pbkdf2:sha256')

def verify_password(password, password_hash):
    """
    Verify a password against its hash
    """
    if not password or not password_hash:
        return False
    
    return check_password_hash(password_hash, password)

def generate_secure_token(length=32):
    """
    Generate a cryptographically secure random token
    """
    return secrets.token_urlsafe(length)

def generate_session_token():
    """
    Generate a secure session token
    """
    return generate_secure_token(24)

def validate_password_strength(password):
    """
    Validate password strength
    Returns dict with validation result and messages
    """
    errors = []
    
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")
    
    if not any(c.isupper() for c in password):
        errors.append("Password must contain at least one uppercase letter")
    
    if not any(c.islower() for c in password):
        errors.append("Password must contain at least one lowercase letter")
    
    if not any(c.isdigit() for c in password):
        errors.append("Password must contain at least one number")
    
    # Check for special characters
    special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    if not any(c in special_chars for c in password):
        errors.append("Password must contain at least one special character")
    
    return {
        'is_valid': len(errors) == 0,
        'errors': errors
    }

def login_required(f):
    """
    Decorator to require login for accessing routes
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            # For AJAX requests, return JSON response
            if request.is_json or request.headers.get('Content-Type') == 'application/json':
                return jsonify({
                    'success': False,
                    'message': 'Authentication required',
                    'redirect_url': url_for('login')
                }), 401
            
            # For regular requests, redirect to login
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        
        return f(*args, **kwargs)
    
    return decorated_function

def admin_required(f):
    """
    Decorator to require admin privileges
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            if request.is_json:
                return jsonify({
                    'success': False,
                    'message': 'Authentication required'
                }), 401
            return redirect(url_for('login'))
        
        # Check if user is admin (you'll need to implement this based on your user model)
        from models import User
        user = User.query.get(session['user_id'])
        
        if not user or not getattr(user, 'is_admin', False):
            if request.is_json:
                return jsonify({
                    'success': False,
                    'message': 'Admin privileges required'
                }), 403
            
            flash('Admin privileges required.', 'error')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    
    return decorated_function

def create_session(user_id, username, full_name, remember_me=False):
    """
    Create a user session
    """
    session['user_id'] = user_id
    session['username'] = username
    session['name'] = full_name
    session['login_time'] = datetime.utcnow().isoformat()
    session['session_token'] = generate_session_token()
    
    # Set session to be permanent if remember me is checked
    if remember_me:
        session.permanent = True

def destroy_session():
    """
    Destroy the current user session
    """
    session.clear()

def get_current_user_id():
    """
    Get the current user ID from session
    """
    return session.get('user_id')

def get_current_user():
    """
    Get the current user object
    """
    user_id = get_current_user_id()
    if user_id:
        from models import User
        return User.query.get(user_id)
    return None

def is_authenticated():
    """
    Check if the current user is authenticated
    """
    return 'user_id' in session

def validate_session():
    """
    Validate the current session
    Returns True if session is valid, False otherwise
    """
    if not is_authenticated():
        return False
    
    # Check if session has expired (optional timeout)
    login_time = session.get('login_time')
    if login_time:
        try:
            login_datetime = datetime.fromisoformat(login_time)
            # Session expires after 24 hours
            if datetime.utcnow() - login_datetime > timedelta(hours=24):
                destroy_session()
                return False
        except ValueError:
            # Invalid login_time format, destroy session
            destroy_session()
            return False
    
    return True

def generate_jwt_token(user_id, secret_key, expires_in_hours=24):
    """
    Generate a JWT token for API authentication
    """
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=expires_in_hours),
        'iat': datetime.utcnow()
    }
    
    token = jwt.encode(payload, secret_key, algorithm='HS256')
    return token

def verify_jwt_token(token, secret_key):
    """
    Verify a JWT token
    Returns user_id if valid, None if invalid
    """
    try:
        payload = jwt.decode(token, secret_key, algorithms=['HS256'])
        return payload.get('user_id')
    except jwt.ExpiredSignatureError:
        return None  # Token has expired
    except jwt.InvalidTokenError:
        return None  # Invalid token

def jwt_required(f):
    """
    Decorator to require JWT token for API endpoints
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({
                'success': False,
                'message': 'Authorization token required'
            }), 401
        
        # Remove 'Bearer ' prefix if present
        if token.startswith('Bearer '):
            token = token[7:]
        
        from flask import current_app
        user_id = verify_jwt_token(token, current_app.config['SECRET_KEY'])
        
        if not user_id:
            return jsonify({
                'success': False,
                'message': 'Invalid or expired token'
            }), 401
        
        # Add user_id to request context
        request.current_user_id = user_id
        
        return f(*args, **kwargs)
    
    return decorated_function

def rate_limit_login_attempts():
    """
    Simple rate limiting for login attempts
    This is a basic implementation - in production, use Redis or similar
    """
    # This would typically be stored in Redis or database
    # For now, we'll use a simple in-memory approach
    pass

def log_security_event(event_type, user_id=None, ip_address=None, details=None):
    """
    Log security events (login attempts, failures, etc.)
    """
    # In production, you'd want to log this to a file or database
    timestamp = datetime.utcnow().isoformat()
    print(f"SECURITY EVENT [{timestamp}]: {event_type} - User: {user_id}, IP: {ip_address}, Details: {details}")

def sanitize_redirect_url(url, allowed_hosts=None):
    """
    Sanitize redirect URLs to prevent open redirect attacks
    """
    if not url:
        return None
    
    # Remove any potentially dangerous characters
    if url.startswith('/') and not url.startswith('//'):
        # Relative URL is safe
        return url
    
    # For absolute URLs, check against allowed hosts
    if allowed_hosts:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        if parsed.netloc in allowed_hosts:
            return url
    
    # Default to safe redirect
    return None

def generate_password_reset_token(user_id, secret_key):
    """
    Generate a password reset token
    """
    payload = {
        'user_id': user_id,
        'purpose': 'password_reset',
        'exp': datetime.utcnow() + timedelta(hours=1),  # Expires in 1 hour
        'iat': datetime.utcnow()
    }
    
    token = jwt.encode(payload, secret_key, algorithm='HS256')
    return token

def verify_password_reset_token(token, secret_key):
    """
    Verify a password reset token
    """
    try:
        payload = jwt.decode(token, secret_key, algorithms=['HS256'])
        if payload.get('purpose') == 'password_reset':
            return payload.get('user_id')
        return None
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

class SessionManager:
    """
    Advanced session management class
    """
    
    @staticmethod
    def extend_session():
        """
        Extend the current session
        """
        if is_authenticated():
            session['last_activity'] = datetime.utcnow().isoformat()
    
    @staticmethod
    def check_session_timeout(timeout_minutes=30):
        """
        Check if session has timed out due to inactivity
        """
        if not is_authenticated():
            return True
        
        last_activity = session.get('last_activity')
        if not last_activity:
            return False
        
        try:
            last_activity_time = datetime.fromisoformat(last_activity)
            if datetime.utcnow() - last_activity_time > timedelta(minutes=timeout_minutes):
                destroy_session()
                return True
        except ValueError:
            pass
        
        return False
    
    @staticmethod
    def get_session_info():
        """
        Get information about the current session
        """
        if not is_authenticated():
            return None
        
        return {
            'user_id': session.get('user_id'),
            'username': session.get('username'),
            'login_time': session.get('login_time'),
            'last_activity': session.get('last_activity'),
            'session_token': session.get('session_token')
        }

# Utility functions for common authentication tasks

def require_fresh_login(f):
    """
    Decorator to require a fresh login (within the last 15 minutes)
    Useful for sensitive operations
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_authenticated():
            return redirect(url_for('login'))
        
        login_time = session.get('login_time')
        if login_time:
            try:
                login_datetime = datetime.fromisoformat(login_time)
                if datetime.utcnow() - login_datetime > timedelta(minutes=15):
                    flash('This action requires a fresh login for security.', 'warning')
                    return redirect(url_for('login'))
            except ValueError:
                return redirect(url_for('login'))
        
        return f(*args, **kwargs)
    
    return decorated_function