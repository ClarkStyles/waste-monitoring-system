# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is a **Waste Segregation Monitoring System** built for the Smart India Hackathon 2025 (Problem Statement ID: 25014). It's a Django-based web application with Supabase integration for tracking household waste segregation compliance in urban areas.

### Key Technologies
- **Django 4.2.16** - Main web framework
- **Supabase** - Backend-as-a-Service for authentication and database
- **Bootstrap 5** - Frontend UI framework
- **Chart.js** - Data visualization
- **SQLite** - Local development database
- **PostgreSQL** - Supabase production database

## Architecture

### High-Level Structure
The application follows a hybrid architecture combining Django's MVC pattern with Supabase's cloud services:

1. **Django Backend** (`waste_monitoring/`) - Main application server, session management, view rendering
2. **Supabase Integration** - User authentication, real-time database, cloud storage
3. **Frontend Assets** - Bootstrap-based responsive UI with Chart.js visualizations
4. **Role-Based Access** - Three user types: Citizens, Collectors, Administrators

### Core Components

#### Authentication Flow
- **Supabase Auth** handles user registration/login
- **Django Sessions** maintain user state across requests  
- **Role-based routing** redirects users to appropriate dashboards
- **Custom decorators** `@login_required` and `@role_required` protect views

#### Data Models (Django + Supabase)
- **Users** - Extended profiles with roles (citizen/collector/admin)
- **WasteCollections** - Field collection records with GPS coordinates
- **WasteReports** - Citizen-reported waste issues  
- **WasteStatistics** - Aggregated analytics data
- **CollectorPerformance** - Performance tracking metrics

#### Key Applications
- **`waste_app/`** - Main Django application with models, views, auth utilities
- **`waste_monitoring/`** - Django project configuration and Supabase client wrapper
- **`templates/`** - Role-specific dashboard templates
- **`static/`** - CSS, JavaScript, and asset files

### Supabase Integration Pattern
The system uses a **dual-database approach**:
- **Supabase (PostgreSQL)** - Production data, real-time subscriptions, user auth
- **Django Models** - Local reference, data validation, development ease
- **`supabase_client.py`** - Centralized wrapper for all Supabase operations

## Development Commands

### Environment Setup
```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

### Configuration
```bash
# Copy environment template
copy .env.example .env  # Windows
cp .env.example .env    # macOS/Linux

# Edit .env file with your Supabase credentials
# SUPABASE_URL=https://your-project.supabase.co
# SUPABASE_KEY=your_anon_key_here
# SECRET_KEY=your_django_secret_key
```

### Database Management
```bash
# Create Django migrations
python manage.py makemigrations

# Apply migrations to local SQLite
python manage.py migrate

# Create Django superuser (optional)
python manage.py createsuperuser

# Collect static files for production
python manage.py collectstatic
```

### Development Server
```bash
# Run Django development server
python manage.py runserver

# Run on specific port
python manage.py runserver 8080

# Run with debug info
python manage.py runserver --verbosity=2
```

### Testing & Debugging
```bash
# Run Django shell for debugging
python manage.py shell

# Check Django configuration
python manage.py check

# Show Django URLs
python manage.py show_urls  # If django-extensions installed
```

## Supabase Database Setup

The system requires specific Supabase tables. Execute this SQL in your Supabase SQL editor:

```sql
-- Core tables for the waste monitoring system
CREATE TABLE public.users (
    id UUID REFERENCES auth.users(id) PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    first_name TEXT,
    last_name TEXT,
    phone TEXT,
    address TEXT,
    role TEXT DEFAULT 'citizen' CHECK (role IN ('citizen', 'collector', 'admin')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE public.waste_collections (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    collector_id UUID REFERENCES public.users(id),
    location TEXT NOT NULL,
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    waste_type TEXT CHECK (waste_type IN ('organic', 'plastic', 'paper', 'metal', 'glass', 'electronic', 'hazardous', 'mixed')),
    quantity DECIMAL(8,2) NOT NULL,
    status TEXT DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'in_progress', 'completed', 'cancelled')),
    collection_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    notes TEXT
);

-- Enable Row Level Security
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.waste_collections ENABLE ROW LEVEL SECURITY;
```

## Key Features & Business Logic

### Aadhaar Integration
The system includes government-compliant Aadhaar card validation:
- **Verhoeff checksum algorithm** for mathematical validation
- **Real-time formatting** (XXXX-XXXX-XXXX pattern)
- **Duplicate prevention** - one registration per Aadhaar number
- **Frontend validation** with visual feedback indicators

### Role-Based Dashboard System
- **Citizens** - Report waste issues, view personal compliance
- **Collectors** - Mobile-optimized collection logging interface  
- **Administrators** - System-wide analytics, reports, user management

### Data Export & Reporting
- **CSV export functionality** for all data tables
- **Chart.js visualizations** for compliance trends
- **Print-ready reports** for municipal authorities
- **Real-time statistics** with automatic updates

## File Structure Understanding

```
waste_monitoring/          # Django project root
├── settings.py            # Main configuration with Supabase settings
├── urls.py               # Root URL configuration
├── supabase_client.py    # Centralized Supabase wrapper class
└── wsgi.py              # WSGI configuration for deployment

waste_app/                # Main Django application
├── models.py            # Django models (mirror Supabase structure)
├── views.py             # Main view functions with role-based routing
├── auth_views.py        # Authentication views (login/register/logout)
├── auth_utils.py        # Authentication utilities and decorators
├── urls.py              # App-specific URL patterns
└── admin.py             # Django admin configuration

templates/               # Django templates
├── base.html           # Base template with Bootstrap layout
├── dashboard.html      # Main dashboard template
└── auth/              # Authentication templates
    ├── login.html
    └── register.html

static/                  # Static assets
├── css/style.css       # Custom styles with Aadhaar validation styling
└── js/app.js          # Frontend JavaScript with validation logic
```

## Environment Variables

Required environment variables in `.env`:
- `SUPABASE_URL` - Your Supabase project URL
- `SUPABASE_KEY` - Supabase anonymous key
- `SECRET_KEY` - Django secret key (generate with Django utils)
- `DEBUG` - Set to False in production
- `ALLOWED_HOSTS` - Comma-separated list of allowed hostnames

## Production Deployment Notes

- **Static Files**: Configure proper static file serving (WhiteNoise or CDN)
- **Database**: Ensure Supabase RLS policies are properly configured
- **Security**: Set `DEBUG=False` and configure `ALLOWED_HOSTS`
- **Environment**: Use environment-specific `.env` files
- **Monitoring**: Consider adding error tracking (Sentry) for production

## Integration Points

- **Supabase Real-time** - Ready for live dashboard updates
- **Government APIs** - Aadhaar validation system prepared for API integration
- **Mobile Apps** - API endpoints structured for mobile app consumption
- **IoT Devices** - Data models support sensor integration for smart bins

## Development Patterns

### Authentication Pattern
```python
from .auth_utils import login_required, role_required

@login_required
@role_required('admin')  # or 'collector', 'citizen', 'any'
def admin_view(request):
    # View logic here
```

### Supabase Data Operations
```python
from waste_monitoring.supabase_client import supabase_client

# Insert data
result = supabase_client.insert_data('waste_collections', data_dict)

# Query data with filters
result = supabase_client.select_data('users', {'role': 'collector'})
```

### Frontend Validation Pattern
The JavaScript includes comprehensive form validation, especially for Aadhaar numbers using the Verhoeff algorithm. Key validation functions are in `static/js/app.js`.

This architecture supports both rapid development and production scaling while maintaining government compliance standards required for urban waste management systems.