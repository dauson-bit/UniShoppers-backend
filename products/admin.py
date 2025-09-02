from django.contrib import admin
from .models import Category, Product, ProductImage, ProductVideo, ProductRating

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

class ProductVideoInline(admin.TabularInline):
    model = ProductVideo
    extra = 0

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'seller', 'price', 'condition', 'is_available', 'category', 'created_at']
    list_filter = ['condition', 'is_available', 'is_featured', 'is_best_seller', 'is_discount', 'category']
    search_fields = ['name', 'description', 'seller__username']
    inlines = [ProductImageInline, ProductVideoInline]

@admin.register(ProductRating)
class ProductRatingAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
