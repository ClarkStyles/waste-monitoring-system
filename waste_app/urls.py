"""
URL configuration for the Waste Monitoring System.
Defines all application routes for authentication, dashboards, and functionality.
"""

from django.urls import path
from . import views
from . import auth_views

urlpatterns = [
    # ==================== AUTHENTICATION URLs ====================
    path('login/', auth_views.login_view, name='login'),
    path('logout/', auth_views.logout_view, name='logout'),
    
    # Registration URLs
    path('register/', auth_views.register_view, name='register'),
    path('register/select/', auth_views.register_select_view, name='register_select'),
    path('register/admin/', auth_views.admin_register_view, name='admin_register'),
    path('register/collector/', auth_views.collector_register_view, name='collector_register'),
    path('register/household/', auth_views.household_register_view, name='household_register'),
    path('register/process/', auth_views.register_process_view, name='register_process'),
    
    # AJAX authentication endpoints
    path('ajax/login/', auth_views.ajax_login, name='ajax_login'),
    path('ajax/register/', auth_views.ajax_register, name='ajax_register'),
    
    # ==================== DASHBOARD URLs ====================
    path('', views.dashboard_view, name='dashboard'),
    path('dashboard/', views.dashboard_view, name='dashboard_alt'),
    
    # Role-specific dashboards
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('collector/', views.collector_dashboard_view, name='collector_dashboard'),
    path('citizen/', views.citizen_dashboard_view, name='citizen_dashboard'),
    
    # ==================== FUNCTIONALITY URLs ====================
    path('profile/', views.profile_view, name='profile'),
    path('reports/', views.reports_view, name='reports'),
    path('report-waste/', views.report_waste_view, name='report_waste'),
]