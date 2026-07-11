from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Category, Asset, Ticket, TicketResolution, SLA, SLABreachLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'department', 'is_active']
    list_filter = ['role', 'department', 'is_active']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('SmartDesk', {'fields': ('role', 'department', 'phone')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('SmartDesk', {'fields': ('role', 'department', 'phone')}),
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ['name', 'asset_type', 'status', 'assigned_to', 'serial_number']
    list_filter = ['asset_type', 'status']


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['title', 'status', 'priority', 'category', 'created_by', 'assigned_to', 'created_at']
    list_filter = ['status', 'priority', 'category']
    search_fields = ['title', 'description']


@admin.register(TicketResolution)
class TicketResolutionAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'resolved_by', 'resolved_at']


@admin.register(SLA)
class SLAAdmin(admin.ModelAdmin):
    list_display = ['priority', 'response_time_hours', 'resolution_time_hours']


@admin.register(SLABreachLog)
class SLABreachLogAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'breach_type', 'breached_at', 'expected_by']
    list_filter = ['breach_type']
