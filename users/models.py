from django.contrib.auth.models import AbstractUser
from django.db import models

class Region(models.Model):
    name = models.CharField(max_length=50, unique=True)
    
    def __str__(self):
        return self.name

class University(models.Model):
    name = models.CharField(max_length=200)
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='universities')
    
    class Meta:
        verbose_name_plural = "Universities"
        unique_together = ['name', 'region']
    
    def __str__(self):
        return f"{self.name} ({self.region.name})"

class CustomUser(AbstractUser):
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='users', blank=True, null=True)
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='users', blank=True, null=True)
    USER_TYPE_CHOICES = [
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
    ]
    
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, blank=True, null=True)

    full_name = models.CharField(max_length=150, blank=True, null=True)
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    theme_mode = models.CharField(max_length=10, choices=[('light', 'Light'), ('dark', 'Dark')], default='light')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.university:
            return f"{self.username} ({self.user_type}) - {self.university}"
        return f"{self.username} ({self.user_type or 'Admin'})"
