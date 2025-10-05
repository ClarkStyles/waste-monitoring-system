"""
Authentication utilities for the Waste Monitoring System.
Handles user authentication, authorization, and session management.
"""

import logging
from django.shortcuts import redirect
from django.http import HttpResponseForbidden
from waste_monitoring.supabase_client import supabase_client

logger = logging.getLogger(__name__)

# Test user credentials for development
TEST_USERS = {
    'admin@login.com': {
        'password': 'Admin@2025', 
        'role': 'admin', 
        'id': 'test-admin-001'
    },
    'collector@login.com': {
        'password': 'Collector@2025', 
        'role': 'collector', 
        'id': 'test-collector-001'
    },
    'citizen@login.com': {
        'password': 'Citizen@2025', 
        'role': 'citizen', 
        'id': 'test-citizen-001'
    },
}


class MockUser:
    """Mock user object for test authentication"""
    def __init__(self, email, role, user_id):
        self.id = user_id
        self.email = email
        self.user_metadata = {'role': role}


class MockSession:
    """Mock session object for test authentication"""
    def __init__(self, token):
        self.access_token = token


class SupabaseAuthMiddleware:
    """Middleware to handle Supabase authentication and test users"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        supabase_user = request.session.get('supabase_user')
        supabase_token = request.session.get('supabase_token')
        
        if supabase_user and supabase_token:
            # Check if it's a test user
            if (supabase_token.startswith('test-token-') and 
                supabase_user.get('id', '').startswith('test-')):
                request.user_id = supabase_user.get('id')
                request.user_email = supabase_user.get('email')
                request.is_authenticated = True
            else:
                # Verify token for real Supabase users
                try:
                    user_response = supabase_client.get_user(supabase_token)
                    if 'error' not in user_response:
                        request.user_id = supabase_user.get('id')
                        request.user_email = supabase_user.get('email')
                        request.is_authenticated = True
                    else:
                        request.session.flush()
                        request.is_authenticated = False
                except Exception:
                    request.session.flush()
                    request.is_authenticated = False
        else:
            request.is_authenticated = False
        
        return self.get_response(request)


def login_required(view_func):
    """Decorator to require authentication"""
    def wrapper(request, *args, **kwargs):
        if not getattr(request, 'is_authenticated', False):
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


def role_required(required_role):
    """Decorator to require specific user role"""
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not getattr(request, 'is_authenticated', False):
                return redirect('login')
            
            # Get user data from session
            user_data = request.session.get('supabase_user', {})
            user_metadata = user_data.get('user_metadata', {})
            user_role = user_metadata.get('role', 'citizen')
            
            # Temporary debug output
            print(f"ROLE CHECK - Required: {required_role}, User role: {user_role}")
            print(f"ROLE CHECK - User data: {user_data}")
            print(f"ROLE CHECK - User metadata: {user_metadata}")
            
            if user_role != required_role and required_role != 'any':
                return HttpResponseForbidden("You don't have permission to access this page.")
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def authenticate_user(email, password):
    """Authenticate user with test credentials or Supabase"""
    
    # Check test credentials first
    if email in TEST_USERS and password == TEST_USERS[email]['password']:
        user_data = TEST_USERS[email]
        token = f"test-token-{user_data['id']}"
        
        return {
            'user': MockUser(email, user_data['role'], user_data['id']),
            'session': MockSession(token),
            'access_token': token
        }, None
    
    # Try Supabase authentication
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
        request.session.flush()
        supabase_client.sign_out_user()
        return True, None
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        return False, str(e)