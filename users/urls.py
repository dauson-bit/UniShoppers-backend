from django.urls import path
from . import views

urlpatterns = [
    # Registration flow endpoints
    path('regions/', views.get_regions, name='get_regions'),
    path('regions/<int:region_id>/universities/', views.get_universities_by_region, name='get_universities_by_region'),
    path('validate-step/', views.validate_registration_step, name='validate_registration_step'),
    path('register/', views.register, name='register'),
    
    # Authentication endpoints
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    
    # Profile management endpoints
    path('profile/picture/', views.upload_profile_picture, name='upload_profile_picture'),
    path('profile/theme/', views.update_theme_mode, name='update_theme_mode'),
]
