from django.contrib import admin
from .models import User, WasteCollection, WasteReport, WasteStatistics, CollectorPerformance

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'first_name', 'last_name', 'role', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('email', 'first_name', 'last_name')
    readonly_fields = ('id', 'created_at', 'updated_at')

@admin.register(WasteCollection)
class WasteCollectionAdmin(admin.ModelAdmin):
    list_display = ('location', 'waste_type', 'quantity', 'unit', 'status', 'collection_date')
    list_filter = ('waste_type', 'status', 'unit', 'collection_date')
    search_fields = ('location', 'notes')
    readonly_fields = ('id', 'created_at', 'updated_at')
    date_hierarchy = 'collection_date'

@admin.register(WasteReport)
class WasteReportAdmin(admin.ModelAdmin):
    list_display = ('location', 'waste_type', 'urgency', 'status', 'created_at')
    list_filter = ('waste_type', 'urgency', 'status', 'created_at')
    search_fields = ('location', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'

@admin.register(WasteStatistics)
class WasteStatisticsAdmin(admin.ModelAdmin):
    list_display = ('date', 'waste_type', 'total_quantity', 'total_collections', 'area')
    list_filter = ('waste_type', 'date', 'area', 'district')
    search_fields = ('area', 'district')
    readonly_fields = ('id', 'created_at', 'updated_at')
    date_hierarchy = 'date'

@admin.register(CollectorPerformance)
class CollectorPerformanceAdmin(admin.ModelAdmin):
    list_display = ('collector_id', 'date', 'collections_completed', 'total_waste_collected', 'efficiency_score')
    list_filter = ('date', 'efficiency_score')
    search_fields = ('collector_id',)
    readonly_fields = ('id', 'created_at', 'updated_at')
    date_hierarchy = 'date'