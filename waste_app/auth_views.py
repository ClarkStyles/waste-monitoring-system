from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json

from .auth_utils import authenticate_user, register_user, logout_user

def login_view(request):
    """Handle user login"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if not email or not password:
            messages.error(request, 'Please provide both email and password.')
            return render(request, 'auth/login.html')
        
        auth_data, error = authenticate_user(email, password)
        
        if error:
            messages.error(request, f'Login failed: {error}')
            return render(request, 'auth/login.html')
        
        if auth_data:
            # Store user data in session
            request.session['supabase_user'] = auth_data['user'].__dict__ if hasattr(auth_data['user'], '__dict__') else auth_data['user']
            request.session['supabase_token'] = auth_data['access_token']
            
            messages.success(request, 'Successfully logged in!')
            
            # Redirect based on user role
            user_metadata = auth_data['user'].user_metadata if hasattr(auth_data['user'], 'user_metadata') else {}
            role = user_metadata.get('role', 'citizen')
            
            if role == 'collector':
                return redirect('collector_dashboard')
            elif role == 'admin':
                return redirect('admin_dashboard')
            else:
                return redirect('citizen_dashboard')
        
        messages.error(request, 'Login failed. Please check your credentials.')
    
    return render(request, 'auth/login.html')

def register_view(request):
    """Handle user registration"""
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
            return render(request, 'auth/register.html')
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'auth/register.html')
        
        if len(password) < 8:
            messages.error(request, 'Password must be at least 8 characters long.')
            return render(request, 'auth/register.html')
        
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
            return render(request, 'auth/register.html')
        
        if response:
            messages.success(request, 'Registration successful! Please check your email to confirm your account.')
            return redirect('login')
        
        messages.error(request, 'Registration failed. Please try again.')
    
    return render(request, 'auth/register.html')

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
            # Store user data in session
            request.session['supabase_user'] = auth_data['user'].__dict__ if hasattr(auth_data['user'], '__dict__') else auth_data['user']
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