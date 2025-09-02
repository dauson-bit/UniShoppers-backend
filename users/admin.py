from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Region, University

@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ['name', 'region']
    list_filter = ['region']
    search_fields = ['name']



@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    # Fields shown in the list view
    list_display = ('full_name', 'username', 'email', 'user_type', 'region', 'university', 'phone_number', 'theme_mode', 'is_staff', 'is_active', 'created_at')
    list_filter = ('full_name', 'username', 'user_type', 'region', 'university', 'theme_mode', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'phone_number')
    ordering = ('-created_at',)

    # Fieldsets for editing a user
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone_number', 'profile_picture')}),
        ('University Info', {'fields': ('region', 'university', 'user_type')}),
        ('Preferences', {'fields': ('theme_mode',)}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
    )
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')
    # Fields when creating a user in admin
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('full_name', 'username', 'email', 'phone_number', 'user_type', 'region', 'university', 'password1', 'password2'),
        }),
    )
