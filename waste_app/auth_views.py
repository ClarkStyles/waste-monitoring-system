from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
from datetime import datetime, date
import json
import os

from .auth_utils import authenticate_user, register_user, logout_user


def _to_jsonable(obj):
    """Recursively convert objects (incl. datetimes) into JSON-serializable structures."""
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, dict):
        return {k: _to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_to_jsonable(v) for v in obj]
    # Fallback: try object's __dict__ or string representation
    if hasattr(obj, '__dict__'):
        return _to_jsonable(obj.__dict__)
    return str(obj)


def serialize_supabase_user(user_obj):
    """Produce a safe dict for session storage from the Supabase user object."""
    return _to_jsonable(user_obj)

def login_view(request):
    """Handle user login using static_login.html"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role', 'citizen')
        
        if not email or not password:
            messages.error(request, 'Please provide both email and password.')
            # Return to static login page with error
            return render(request, 'auth/static_login.html')
        
        auth_data, error = authenticate_user(email, password)
        
        if error:
            messages.error(request, f'Login failed: {error}')
            return render(request, 'auth/static_login.html')
        
        if auth_data:
            # Store user data in session (ensure JSON-serializable)
            request.session['supabase_user'] = serialize_supabase_user(auth_data['user'])
            request.session['supabase_token'] = auth_data['access_token']
            
            messages.success(request, 'Successfully logged in!')
            
            # Redirect based on role from form or user metadata
            user_metadata = auth_data['user'].user_metadata if hasattr(auth_data['user'], 'user_metadata') else {}
            user_role = role or user_metadata.get('role', 'citizen')
            
            if user_role == 'collector':
                return redirect('collector_dashboard')
            elif user_role == 'admin':
                return redirect('admin_dashboard')
            else:
                return redirect('citizen_dashboard')
        
        messages.error(request, 'Login failed. Please check your credentials.')
    
    # Serve the static login page
    return render(request, 'auth/static_login.html')

def register_view(request):
    """Redirect to login page (which now serves static_login.html)"""
    return redirect('login')

def register_select_view(request):
    """Serve the register selection page"""
    # Get the path to register_select.html in the project root
    register_select_path = os.path.join(settings.BASE_DIR, 'register_select.html')
    
    try:
        with open(register_select_path, 'r', encoding='utf-8') as file:
            html_content = file.read()
        
        # Fix the static file URLs to work with Django
        html_content = html_content.replace('href="static/css/style.css"', f'href="{settings.STATIC_URL}css/style.css"')
        # Fix the back to login link
        html_content = html_content.replace('href="static_login.html"', f'href="/register/"')
        
        return HttpResponse(html_content, content_type='text/html')
    except FileNotFoundError:
        return HttpResponse(f'<h1>Error: register_select.html not found at {register_select_path}</h1>', status=404)

def admin_register_view(request):
    """Serve the admin registration page"""
    admin_register_path = os.path.join(settings.BASE_DIR, 'admin_register.html')
    
    try:
        with open(admin_register_path, 'r', encoding='utf-8') as file:
            html_content = file.read()
        
        # Fix the static file URLs to work with Django
        html_content = html_content.replace('href="static/css/style.css"', f'href="{settings.STATIC_URL}css/style.css"')
        html_content = html_content.replace('src="js/app.js"', f'src="{settings.STATIC_URL}js/app.js"')
        # Fix the login link to point to the correct Django URL
        html_content = html_content.replace('href="static_login.html"', 'href="/register/"')
        
        return HttpResponse(html_content, content_type='text/html')
    except FileNotFoundError:
        return HttpResponse(f'<h1>Error: admin_register.html not found at {admin_register_path}</h1>', status=404)

def collector_register_view(request):
    """Serve the collector registration page"""
    collector_register_path = os.path.join(settings.BASE_DIR, 'collector_register.html')
    
    try:
        with open(collector_register_path, 'r', encoding='utf-8') as file:
            html_content = file.read()
        
        # Fix the static file URLs to work with Django
        html_content = html_content.replace('href="static/css/style.css"', f'href="{settings.STATIC_URL}css/style.css"')
        html_content = html_content.replace('src="js/app.js"', f'src="{settings.STATIC_URL}js/app.js"')
        # Fix the login link to point to the correct Django URL
        html_content = html_content.replace('href="static_login.html"', 'href="/register/"')
        
        return HttpResponse(html_content, content_type='text/html')
    except FileNotFoundError:
        return HttpResponse(f'<h1>Error: collector_register.html not found at {collector_register_path}</h1>', status=404)

def household_register_view(request):
    """Serve the household registration page"""
    household_register_path = os.path.join(settings.BASE_DIR, 'household_register.html')
    
    try:
        with open(household_register_path, 'r', encoding='utf-8') as file:
            html_content = file.read()
        
        # Fix the static file URLs to work with Django
        html_content = html_content.replace('href="css/style.css"', f'href="{settings.STATIC_URL}css/style.css"')
        html_content = html_content.replace('src="js/app.js"', f'src="{settings.STATIC_URL}js/app.js"')
        # Fix the login link to point to the correct Django URL
        html_content = html_content.replace('href="/register/"', 'href="/register/"')
        
        return HttpResponse(html_content, content_type='text/html')
    except FileNotFoundError:
        return HttpResponse(f'<h1>Error: household_register.html not found at {household_register_path}</h1>', status=404)

def register_process_view(request):
    """Handle user registration processing"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        role = request.POST.get('role', 'citizen')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        
        # Validation
        if not email or not password:
            messages.error(request, 'Please provide both email and password.')
            return render(request, 'auth/household_register.html')
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'auth/household_register.html')
        
        if len(password) < 8:
            messages.error(request, 'Password must be at least 8 characters long.')
            return render(request, 'auth/household_register.html')
        
        # Prepare metadata
        metadata = {
            'role': role,
            'first_name': first_name,
            'last_name': last_name,
            'phone': phone,
            'address': address
        }
        
        response, error = register_user(email, password, metadata)
        
        if error:
            messages.error(request, f'Registration failed: {error}')
            return render(request, 'auth/household_register.html')
        
        if response:
            messages.success(request, 'Registration successful! Please check your email to confirm your account.')
            return redirect('login')
        
        messages.error(request, 'Registration failed. Please try again.')
    
    return render(request, 'auth/household_register.html')

def logout_view(request):
    """Handle user logout"""
    success, error = logout_user(request)
    
    if success:
        messages.success(request, 'Successfully logged out!')
    else:
        messages.error(request, f'Logout failed: {error}')
    
    return redirect('login')

@csrf_exempt
@require_http_methods(["POST"])
def ajax_login(request):
    """AJAX login endpoint"""
    try:
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return JsonResponse({'success': False, 'error': 'Email and password required'})
        
        auth_data, error = authenticate_user(email, password)
        
        if error:
            return JsonResponse({'success': False, 'error': error})
        
        if auth_data:
            # Store user data in session (ensure JSON-serializable)
            request.session['supabase_user'] = serialize_supabase_user(auth_data['user'])
            request.session['supabase_token'] = auth_data['access_token']
            
            user_metadata = auth_data['user'].user_metadata if hasattr(auth_data['user'], 'user_metadata') else {}
            role = user_metadata.get('role', 'citizen')
            
            return JsonResponse({
                'success': True, 
                'role': role,
                'redirect_url': f'/{role}_dashboard' if role in ['collector', 'admin'] else '/citizen_dashboard'
            })
        
        return JsonResponse({'success': False, 'error': 'Invalid credentials'})
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@csrf_exempt
@require_http_methods(["POST"])
def ajax_register(request):
    """AJAX registration endpoint"""
    try:
        data = json.loads(request.body)
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'citizen')
        first_name = data.get('first_name', '')
        last_name = data.get('last_name', '')
        phone = data.get('phone', '')
        address = data.get('address', '')
        
        if not email or not password:
            return JsonResponse({'success': False, 'error': 'Email and password required'})
        
        if len(password) < 8:
            return JsonResponse({'success': False, 'error': 'Password must be at least 8 characters long'})
        
        metadata = {
            'role': role,
            'first_name': first_name,
            'last_name': last_name,
            'phone': phone,
            'address': address
        }
        
        response, error = register_user(email, password, metadata)
        
        if error:
            return JsonResponse({'success': False, 'error': error})
        
        if response:
            return JsonResponse({'success': True, 'message': 'Registration successful! Please check your email to confirm.'})
        
        return JsonResponse({'success': False, 'error': 'Registration failed'})
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})