# Django + Supabase Waste Monitoring System - Setup Guide

This guide will help you set up the Django-based waste monitoring system integrated with Supabase for authentication and database operations.

## Prerequisites

1. **Python 3.8+** installed on your system
2. **pip** package manager
3. **Supabase account** and project created
4. **Git** (optional, for version control)

## Step 1: Install Python (if not already installed)

### Windows:
1. Download Python from [python.org](https://python.org)
2. Run the installer and make sure to check "Add Python to PATH"
3. Verify installation: `python --version`

## Step 2: Set up Virtual Environment

```bash
# Navigate to project directory
cd C:\Users\namit\waste-monitoring-mvp

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

## Step 3: Install Dependencies

```bash
# Install all required packages
pip install -r requirements.txt
```

## Step 4: Supabase Configuration

### 4.1 Create Supabase Project
1. Go to [supabase.com](https://supabase.com)
2. Create a new project
3. Wait for the project to be provisioned

### 4.2 Get API Keys
1. In your Supabase dashboard, go to Settings > API
2. Copy your:
   - Project URL
   - Anon (public) key

### 4.3 Create Database Tables
Execute the following SQL in your Supabase SQL editor:

```sql
-- Enable RLS (Row Level Security)
ALTER DEFAULT PRIVILEGES GRANT ALL ON TABLES TO authenticated;
ALTER DEFAULT PRIVILEGES GRANT ALL ON SEQUENCES TO authenticated;

-- Users table (extends Supabase auth.users)
CREATE TABLE public.users (
    id UUID REFERENCES auth.users(id) PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    first_name TEXT,
    last_name TEXT,
    phone TEXT,
    address TEXT,
    role TEXT DEFAULT 'citizen' CHECK (role IN ('citizen', 'collector', 'admin')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Waste Collections table
CREATE TABLE public.waste_collections (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    collector_id UUID REFERENCES public.users(id),
    location TEXT NOT NULL,
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    waste_type TEXT NOT NULL CHECK (waste_type IN ('organic', 'plastic', 'paper', 'metal', 'glass', 'electronic', 'hazardous', 'mixed')),
    quantity DECIMAL(8,2) NOT NULL,
    unit TEXT DEFAULT 'kg' CHECK (unit IN ('kg', 'lbs', 'tons')),
    collection_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    scheduled_date TIMESTAMP WITH TIME ZONE,
    status TEXT DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'in_progress', 'completed', 'cancelled')),
    notes TEXT,
    image_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Waste Reports table
CREATE TABLE public.waste_reports (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    reporter_id UUID REFERENCES public.users(id),
    location TEXT NOT NULL,
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    description TEXT NOT NULL,
    waste_type TEXT NOT NULL CHECK (waste_type IN ('organic', 'plastic', 'paper', 'metal', 'glass', 'electronic', 'hazardous', 'mixed')),
    urgency TEXT DEFAULT 'medium' CHECK (urgency IN ('low', 'medium', 'high', 'critical')),
    image_url TEXT,
    status TEXT DEFAULT 'reported' CHECK (status IN ('reported', 'assigned', 'in_progress', 'resolved', 'dismissed')),
    assigned_collector_id UUID REFERENCES public.users(id),
    resolution_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    resolved_at TIMESTAMP WITH TIME ZONE
);

-- Waste Statistics table
CREATE TABLE public.waste_statistics (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    date DATE NOT NULL,
    waste_type TEXT NOT NULL,
    total_quantity DECIMAL(10,2) NOT NULL,
    total_collections INTEGER DEFAULT 0,
    area TEXT,
    district TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(date, waste_type, area)
);

-- Collector Performance table
CREATE TABLE public.collector_performance (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    collector_id UUID REFERENCES public.users(id),
    date DATE NOT NULL,
    collections_completed INTEGER DEFAULT 0,
    total_waste_collected DECIMAL(8,2) DEFAULT 0,
    on_time_collections INTEGER DEFAULT 0,
    efficiency_score DECIMAL(5,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(collector_id, date)
);

-- Enable RLS on all tables
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.waste_collections ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.waste_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.waste_statistics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.collector_performance ENABLE ROW LEVEL SECURITY;

-- Create RLS policies (basic examples - customize as needed)
CREATE POLICY "Users can view own profile" ON public.users
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON public.users
    FOR UPDATE USING (auth.uid() = id);

-- Add more policies as needed for your security requirements
```

## Step 5: Environment Configuration

1. Copy the example environment file:
   ```bash
   copy .env.example .env
   ```

2. Edit the `.env` file with your actual values:
   ```env
   # Supabase Configuration
   SUPABASE_URL=https://your-project-id.supabase.co
   SUPABASE_KEY=your_supabase_anon_key_here

   # Django Configuration
   SECRET_KEY=your_very_secret_django_key_here
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   ```

3. Generate a Django secret key:
   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

## Step 6: Database Migration (Django local models)

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser (optional, for Django admin)
python manage.py createsuperuser
```

## Step 7: Collect Static Files

```bash
python manage.py collectstatic
```

## Step 8: Run the Development Server

```bash
# Start the Django development server
python manage.py runserver
```

Visit `http://localhost:8000` in your browser to access the application.

## Project Structure

```
waste-monitoring-mvp/
├── waste_monitoring/          # Django project settings
│   ├── __init__.py
│   ├── settings.py           # Main settings file
│   ├── urls.py              # Main URL configuration
│   ├── wsgi.py              # WSGI configuration
│   └── supabase_client.py   # Supabase client wrapper
├── waste_app/               # Main Django application
│   ├── __init__.py
│   ├── models.py           # Django models (for local reference)
│   ├── views.py            # View functions
│   ├── auth_views.py       # Authentication views
│   ├── auth_utils.py       # Authentication utilities
│   ├── admin.py            # Django admin configuration
│   ├── apps.py             # App configuration
│   └── urls.py             # App URL configuration
├── templates/               # Django templates
│   ├── base.html           # Base template
│   ├── dashboard.html      # Dashboard template
│   └── auth/               # Authentication templates
│       ├── login.html
│       └── register.html
├── static/                  # Static files (CSS, JS, images)
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── manage.py               # Django management script
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables example
└── SETUP.md              # This setup guide
```

## Features Implemented

### Authentication
- ✅ User registration with Supabase Auth
- ✅ User login with email/password
- ✅ Session management
- ✅ Role-based access control
- ✅ Logout functionality

### Dashboard
- ✅ Main dashboard with key metrics
- ✅ Bootstrap-based responsive UI
- ✅ Chart.js integration for data visualization

### Models & Database
- ✅ User profiles
- ✅ Waste collection records
- ✅ Waste reports from citizens
- ✅ Statistics tracking
- ✅ Collector performance metrics

## Next Steps for Development

1. **Implement Role-Specific Dashboards**:
   - Collector dashboard for waste collection management
   - Admin dashboard for system oversight
   - Citizen dashboard for reporting waste issues

2. **Add CRUD Operations**:
   - Create, read, update, delete waste collections
   - Manage waste reports
   - User profile management

3. **Integrate Real-time Features**:
   - Supabase realtime subscriptions
   - Live dashboard updates
   - Notifications system

4. **Add More Views**:
   - Reports and analytics
   - Maps integration for location tracking
   - Image upload for waste documentation

5. **Security Enhancements**:
   - Implement proper RLS policies in Supabase
   - Add CSRF protection
   - Input validation and sanitization

## Troubleshooting

### Common Issues

1. **Python not found**:
   - Ensure Python is installed and added to PATH
   - Try using `python3` instead of `python`

2. **Module not found errors**:
   - Make sure virtual environment is activated
   - Run `pip install -r requirements.txt` again

3. **Supabase connection errors**:
   - Verify your SUPABASE_URL and SUPABASE_KEY in .env
   - Check if your Supabase project is active

4. **Template not found**:
   - Ensure templates directory exists
   - Check TEMPLATES setting in settings.py

5. **Static files not loading**:
   - Run `python manage.py collectstatic`
   - Check STATIC_URL and STATICFILES_DIRS settings

## Support

For additional help:
1. Check Django documentation: https://docs.djangoproject.com/
2. Check Supabase documentation: https://supabase.com/docs
3. Review the code comments for implementation details

## Security Notes

- Never commit your `.env` file to version control
- Use strong, unique passwords for all accounts
- Implement proper RLS policies in Supabase for production
- Enable HTTPS in production environments
- Regularly update dependencies for security patches