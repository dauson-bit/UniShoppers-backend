from django.urls import path
from . import views

urlpatterns = [
    # Product browsing
    path('', views.product_list, name='product_list'),
    path('<int:pk>/', views.product_detail, name='product_detail'),
    path('categories/', views.categories, name='categories'),
    
    # Product creation flow for sellers
    path('validate-step/', views.validate_product_step, name='validate_product_step'),
    path('create/', views.create_product, name='create_product'),
    
    # Product management for sellers
    path('my-products/', views.my_products, name='my_products'),
    path('<int:pk>/manage/', views.manage_product, name='manage_product'),
    path('<int:pk>/images/', views.add_product_images, name='add_product_images'),
    path('<int:pk>/images/<int:image_id>/', views.delete_product_image, name='delete_product_image'),
    path('<int:pk>/images/<int:image_id>/primary/', views.set_primary_image, name='set_primary_image'),
    
    # Product interaction
    path('<int:pk>/rate/', views.rate_product, name='rate_product'),
]
