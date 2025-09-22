from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import EmailValidator
import uuid

class User(models.Model):
    """
    User model that mirrors Supabase auth.users table
    This is mainly for local reference and data integrity
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, validators=[EmailValidator()])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Additional profile fields
    first_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    
    # User role for access control
    ROLE_CHOICES = [
        ('collector', 'Waste Collector'),
        ('admin', 'Administrator'),
        ('citizen', 'Citizen'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='citizen')
    
    def __str__(self):
        return f"{self.email} ({self.role})"

class WasteCollection(models.Model):
    """Model for waste collection records"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    collector_id = models.UUIDField()  # Reference to Supabase user
    location = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    WASTE_TYPES = [
        ('organic', 'Organic Waste'),
        ('plastic', 'Plastic'),
        ('paper', 'Paper'),
        ('metal', 'Metal'),
        ('glass', 'Glass'),
        ('electronic', 'Electronic Waste'),
        ('hazardous', 'Hazardous Waste'),
        ('mixed', 'Mixed Waste'),
    ]
    waste_type = models.CharField(max_length=20, choices=WASTE_TYPES)
    
    quantity = models.DecimalField(max_digits=8, decimal_places=2)  # in kg
    
    UNIT_CHOICES = [
        ('kg', 'Kilograms'),
        ('lbs', 'Pounds'),
        ('tons', 'Tons'),
    ]
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default='kg')
    
    collection_date = models.DateTimeField(auto_now_add=True)
    scheduled_date = models.DateTimeField(null=True, blank=True)
    
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    
    notes = models.TextField(blank=True)
    image_url = models.URLField(blank=True)  # For photos of waste collection
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-collection_date']
    
    def __str__(self):
        return f"{self.waste_type} - {self.location} ({self.collection_date.date()})"

class WasteReport(models.Model):
    """Model for citizen waste reports"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reporter_id = models.UUIDField(null=True, blank=True)  # Reference to Supabase user
    
    location = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    description = models.TextField()
    waste_type = models.CharField(max_length=20, choices=WasteCollection.WASTE_TYPES)
    
    URGENCY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    urgency = models.CharField(max_length=20, choices=URGENCY_CHOICES, default='medium')
    
    image_url = models.URLField(blank=True)
    
    STATUS_CHOICES = [
        ('reported', 'Reported'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('dismissed', 'Dismissed'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='reported')
    
    assigned_collector_id = models.UUIDField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Report: {self.location} - {self.waste_type} ({self.status})"

class WasteStatistics(models.Model):
    """Model for waste collection statistics"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    date = models.DateField()
    waste_type = models.CharField(max_length=20, choices=WasteCollection.WASTE_TYPES)
    total_quantity = models.DecimalField(max_digits=10, decimal_places=2)
    total_collections = models.IntegerField(default=0)
    
    # Geographic data
    area = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('date', 'waste_type', 'area')
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.date} - {self.waste_type}: {self.total_quantity}kg"

class CollectorPerformance(models.Model):
    """Model for tracking collector performance"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    collector_id = models.UUIDField()
    
    date = models.DateField()
    collections_completed = models.IntegerField(default=0)
    total_waste_collected = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    # Performance metrics
    on_time_collections = models.IntegerField(default=0)
    efficiency_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('collector_id', 'date')
        ordering = ['-date']
    
    def __str__(self):
        return f"Performance: {self.collector_id} - {self.date}"