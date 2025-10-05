from django.contrib.sessions.backends.base import SessionBase
from django.http import HttpRequest
from waste_monitoring.supabase_client import supabase_client
import logging

logger = logging.getLogger(__name__)

class SupabaseAuthMiddleware:
    """Middleware to handle Supabase authentication"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check for Supabase session in Django session
        supabase_user = request.session.get('supabase_user')
        supabase_token = request.session.get('supabase_token')
        
        if supabase_user and supabase_token:
            # Check if it's a test user
            if supabase_token.startswith('test-token-') and supabase_user.get('id', '').startswith('test-'):
                request.user_id = supabase_user.get('id')
                request.user_email = supabase_user.get('email')
                request.is_authenticated = True
            else:
                # Verify token is still valid for real Supabase users
                user_response = supabase_client.get_user(supabase_token)
                if 'error' not in user_response:
                    request.user_id = supabase_user.get('id')
                    request.user_email = supabase_user.get('email')
                    request.is_authenticated = True
                else:
                    # Token expired or invalid, clear session
                    request.session.flush()
                    request.is_authenticated = False
        else:
            request.is_authenticated = False
        
        response = self.get_response(request)
        return response

def login_required(view_func):
    """Decorator to require Supabase authentication"""
    def wrapper(request, *args, **kwargs):
        if not getattr(request, 'is_authenticated', False):
            from django.shortcuts import redirect
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper

def role_required(required_role):
    """Decorator to require specific user role"""
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not getattr(request, 'is_authenticated', False):
                from django.shortcuts import redirect
                return redirect('login')
            
            # Check user role from session
            user_metadata = request.session.get('supabase_user', {}).get('user_metadata', {})
            user_role = user_metadata.get('role', 'citizen')
            
            if user_role != required_role and required_role != 'any':
                from django.http import HttpResponseForbidden
                return HttpResponseForbidden("You don't have permission to access this page.")
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

def authenticate_user(email, password):
    """Authenticate user with Supabase or test credentials"""
    
    # Test credentials for development
    test_users = {
        'admin@login.com': {'password': 'Admin@2025', 'role': 'admin', 'id': 'test-admin-001'},
        'collector@login.com': {'password': 'Collector@2025', 'role': 'collector', 'id': 'test-collector-001'},
        'citizen@login.com': {'password': 'Citizen@2025', 'role': 'citizen', 'id': 'test-citizen-001'},
    }
    
    if email in test_users and password == test_users[email]['password']:
        # Create a mock user object for testing
        class MockUser:
            def __init__(self, email, role, user_id):
                self.id = user_id
                self.email = email
                self.user_metadata = {'role': role}
        
        class MockSession:
            def __init__(self, token):
                self.access_token = token
        
        user_data = test_users[email]
        token = f"test-token-{user_data['id']}"
        
        return {
            'user': MockUser(email, user_data['role'], user_data['id']),
            'session': MockSession(token),
            'access_token': token
        }, None
    
    try:
        response = supabase_client.authenticate_user(email, password)
        
        if 'error' in response:
            return None, response['error']
        
        user_data = response.user
        session_data = response.session
        
        return {
            'user': user_data,
            'session': session_data,
            'access_token': session_data.access_token if session_data else None
        }, None
        
    except Exception as e:
        logger.error(f"Authentication error: {str(e)}")
        return None, str(e)

def register_user(email, password, metadata=None):
    """Register new user with Supabase"""
    try:
        response = supabase_client.register_user(email, password, metadata)
        
        if 'error' in response:
            return None, response['error']
        
        return response, None
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return None, str(e)

def logout_user(request):
    """Logout user and clear session"""
    try:
        # Clear Django session
        request.session.flush()
        
        # Optional: Call Supabase sign out (if you want to invalidate the token)
        supabase_client.sign_out_user()
        
        return True, None
        
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        return False, str(e)

def get_user_profile(user_id):
    """Get user profile data from Supabase"""
    try:
        response = supabase_client.select_data('users', {'id': user_id})
        
        if 'error' in response:
            return None, response['error']
        
        if response.data:
            return response.data[0], None
        else:
            return None, "User not found"
            
    except Exception as e:
        logger.error(f"Get user profile error: {str(e)}")
        return None, str(e)

def update_user_profile(user_id, profile_data):
    """Update user profile data in Supabase"""
    try:
        response = supabase_client.update_data('users', profile_data, {'id': user_id})
        
        if 'error' in response:
            return None, response['error']
        
        return response.data, None
        
    except Exception as e:
        logger.error(f"Update user profile error: {str(e)}")
        return None, str(e)