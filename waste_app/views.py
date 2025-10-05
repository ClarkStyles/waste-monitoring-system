"""
Main application views for the Waste Monitoring System.
Handles dashboard views, profile management, and reporting functionality.
"""

from django.shortcuts import render, redirect
from django.http import JsonResponse
from .auth_utils import login_required, role_required


@login_required
def dashboard_view(request):
    """Main dashboard view - redirects to role-specific dashboard"""
    user_metadata = request.session.get('supabase_user', {}).get('user_metadata', {})
    role = user_metadata.get('role', 'citizen')
    
    if role == 'collector':
        return redirect('collector_dashboard')
    elif role == 'admin':
        return redirect('admin_dashboard')
    else:
        return redirect('citizen_dashboard')


@login_required
def citizen_dashboard_view(request):
    """Citizen dashboard view with waste reporting and tracking features"""
    context = {
        'user_role': 'citizen',
        'totalReports': 12,
        'pendingReports': 3,
        'resolvedReports': 9,
    }
    return render(request, 'citizen_dashboard.html', context)


@login_required
@role_required('collector')
def collector_dashboard_view(request):
    """Collector dashboard view with route management and collection tracking"""
    context = {
        'user_role': 'collector',
        'todayCollections': 23,
        'completedCollections': 18,
        'pendingCollections': 5,
        'totalWasteCollected': 156.7,
    }
    return render(request, 'collector_dashboard.html', context)


@login_required
@role_required('admin')
def admin_dashboard_view(request):
    """Admin dashboard view with system analytics and management features"""
    context = {
        'user_role': 'admin',
        'totalHouseholds': 1245,
        'complianceRate': 73,
        'todayCollections': 892,
        'nonCompliant': 241,
        'totalCollectors': 24,
        'activeReports': 56,
    }
    return render(request, 'admin_dashboard.html', context)


@login_required
@role_required('any')
def profile_view(request):
    """User profile view and update functionality"""
    if request.method == 'POST':
        # Handle profile update
        user_id = request.session.get('supabase_user', {}).get('id')
        if user_id:
            profile_data = {
                'first_name': request.POST.get('first_name', ''),
                'last_name': request.POST.get('last_name', ''),
                'phone': request.POST.get('phone', ''),
                'address': request.POST.get('address', ''),
            }
            # TODO: Implement profile update with Supabase
            # result, error = update_user_profile(user_id, profile_data)
    
    context = {
        'user': request.session.get('supabase_user', {})
    }
    return render(request, 'profile.html', context)


@login_required
@role_required('citizen')
def report_waste_view(request):
    """Report waste issue view for citizens"""
    if request.method == 'POST':
        # Handle waste report submission
        user_id = request.session.get('supabase_user', {}).get('id')
        report_data = {
            'reporter_id': user_id,
            'location': request.POST.get('location'),
            'description': request.POST.get('description'),
            'waste_type': request.POST.get('waste_type'),
            'urgency': request.POST.get('urgency', 'medium'),
        }
        # TODO: Implement report submission with Supabase
        # result = supabase_client.insert_data('waste_reports', report_data)
    
    return render(request, 'report_waste.html')


@login_required
@role_required('admin')
def reports_view(request):
    """System reports and analytics view for administrators"""
    context = {
        'waste_reports': [],  # TODO: Fetch from Supabase
        'waste_collections': [],  # TODO: Fetch from Supabase
        'statistics': {},  # TODO: Aggregate statistics
    }
    return render(request, 'reports.html', context)