from django.urls import path
from . import views
from . import auth_views

urlpatterns = [
    # Authentication URLs
    path('login/', auth_views.login_view, name='login'),
    path('register/', auth_views.register_view, name='register'),
    path('logout/', auth_views.logout_view, name='logout'),
    
    # AJAX authentication endpoints
    path('ajax/login/', auth_views.ajax_login, name='ajax_login'),
    path('ajax/register/', auth_views.ajax_register, name='ajax_register'),
    
    # Main application URLs
    path('', views.dashboard_view, name='dashboard'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    # Role-specific dashboards
    path('collector/', views.collector_dashboard_view, name='collector_dashboard'),
    path('admin/', views.admin_dashboard_view, name='admin_dashboard'),
    path('citizen/', views.citizen_dashboard_view, name='citizen_dashboard'),
    
    # Other views
    path('reports/', views.reports_view, name='reports'),
    path('profile/', views.profile_view, name='profile'),
    path('report-waste/', views.report_waste_view, name='report_waste'),
]
