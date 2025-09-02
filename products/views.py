from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from .models import Category, Product, ProductRating, ProductImage
from .serializers import (CategorySerializer, ProductListSerializer, 
                         ProductDetailSerializer, ProductCreateSerializer, 
                         ProductUpdateSerializer, ProductRatingSerializer,
                         ProductImageSerializer)

class ProductPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 50

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_list(request):
    """Get products with region-based filtering"""
    products = Product.objects.filter(is_available=True).select_related('seller', 'category')
    
    # Filter by user's region if authenticated
    if request.user.is_authenticated:
        user_university = request.user.university
        user_region = user_university.region
        
        # Prioritize same university, then same region
        products = products.filter(seller__university__region=user_region).order_by(
            '-seller__university' if user_university else '-created_at',
            '-created_at'
        )
    
    # Additional filters
    category = request.GET.get('category')
    if category:
        products = products.filter(category__id=category)
    
    search = request.GET.get('search')
    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(description__icontains=search)
        )
    
    condition = request.GET.get('condition')
    if condition:
        products = products.filter(condition=condition)
    
    # Special filters
    featured = request.GET.get('featured')
    if featured == 'true':
        products = products.filter(is_featured=True)
    
    best_sellers = request.GET.get('best_sellers')
    if best_sellers == 'true':
        products = products.filter(is_best_seller=True)
    
    discounts = request.GET.get('discounts')
    if discounts == 'true':
        products = products.filter(is_discount=True)
    
    paginator = ProductPagination()
    paginated_products = paginator.paginate_queryset(products, request)
    serializer = ProductListSerializer(paginated_products, many=True, context={'request': request})
    
    return paginator.get_paginated_response(serializer.data)

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_detail(request, pk):
    """Get product details and increment view count"""
    try:
        product = Product.objects.select_related('seller', 'category').get(pk=pk)
        # Increment view count
        product.views_count += 1
        product.save(update_fields=['views_count'])
        
        serializer = ProductDetailSerializer(product, context={'request': request})
        return Response(serializer.data)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def validate_product_step(request):
    """Validate individual product creation steps"""
    if request.user.user_type != 'seller':
        return Response({'error': 'Only sellers can create products'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    step = request.data.get('step')
    
    if step == 'category':
        category_id = request.data.get('category_id')
        try:
            category = Category.objects.get(id=category_id)
            return Response({
                'valid': True,
                'category': CategorySerializer(category).data,
                'message': 'Category selection valid'
            })
        except Category.DoesNotExist:
            return Response({
                'valid': False,
                'error': 'Invalid category selected'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    elif step == 'basic_info':
        errors = {}
        
        name = request.data.get('name')
        if not name or len(name.strip()) < 3:
            errors['name'] = 'Product name must be at least 3 characters long'
        
        description = request.data.get('description')
        if not description or len(description.strip()) < 10:
            errors['description'] = 'Product description must be at least 10 characters long'
        
        try:
            price = float(request.data.get('price', 0))
            if price <= 0:
                errors['price'] = 'Price must be greater than 0'
        except (ValueError, TypeError):
            errors['price'] = 'Invalid price format'
        
        condition = request.data.get('condition')
        if condition not in ['new', 'used']:
            errors['condition'] = 'Condition must be either new or used'
        
        if errors:
            return Response({
                'valid': False,
                'errors': errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'valid': True,
            'message': 'Basic product information valid'
        })
    
    return Response({
        'error': 'Invalid step parameter'
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_product(request):
    """Create a new product (sellers only)"""
    if request.user.user_type != 'seller':
        return Response({'error': 'Only sellers can create products'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    serializer = ProductCreateSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        product = serializer.save()
        return Response({
            'product': ProductDetailSerializer(product, context={'request': request}).data,
            'message': 'Product created successfully'
        }, status=status.HTTP_201_CREATED)
    return Response({
        'errors': serializer.errors,
        'message': 'Product creation failed'
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_products(request):
    """Get current user's products (sellers only)"""
    if request.user.user_type != 'seller':
        return Response({'error': 'Only sellers can view their products'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    products = Product.objects.filter(seller=request.user).order_by('-created_at')
    paginator = ProductPagination()
    paginated_products = paginator.paginate_queryset(products, request)
    serializer = ProductListSerializer(paginated_products, many=True, context={'request': request})
    
    return paginator.get_paginated_response(serializer.data)

@api_view(['PUT', 'DELETE'])
@permission_classes([permissions.IsAuthenticated])
def manage_product(request, pk):
    """Update or delete a product (seller only)"""
    try:
        product = Product.objects.get(pk=pk, seller=request.user)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found or not owned by you'}, 
                       status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'PUT':
        serializer = ProductUpdateSerializer(product, data=request.data, partial=True, 
                                           context={'request': request})
        if serializer.is_valid():
            product = serializer.save()
            return Response(ProductDetailSerializer(product, context={'request': request}).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        product.delete()
        return Response({'message': 'Product deleted successfully'}, 
                       status=status.HTTP_204_NO_CONTENT)

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def categories(request):
    """Get all categories for product creation"""
    categories = Category.objects.all().order_by('name')
    serializer = CategorySerializer(categories, many=True)
    return Response({
        'categories': serializer.data,
        'message': 'Categories retrieved successfully'
    })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def rate_product(request, pk):
    """Rate a product"""
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Check if user already rated this product
    existing_rating = ProductRating.objects.filter(product=product, user=request.user).first()
    
    serializer = ProductRatingSerializer(existing_rating, data=request.data, partial=True)
    if not existing_rating:
        serializer = ProductRatingSerializer(data=request.data)
    
    if serializer.is_valid():
        if existing_rating:
            serializer.save()
        else:
            serializer.save(user=request.user, product=product)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_product_images(request, pk):
    """Add additional images to an existing product"""
    if request.user.user_type != 'seller':
        return Response({'error': 'Only sellers can manage product images'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    try:
        product = Product.objects.get(pk=pk, seller=request.user)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found or not owned by you'}, 
                       status=status.HTTP_404_NOT_FOUND)
    
    images = request.FILES.getlist('images')
    if not images:
        return Response({'error': 'No images provided'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    created_images = []
    for image in images:
        product_image = ProductImage.objects.create(
            product=product,
            image=image,
            is_primary=False
        )
        created_images.append(product_image)
    
    serializer = ProductImageSerializer(created_images, many=True, context={'request': request})
    return Response({
        'images': serializer.data,
        'message': f'{len(created_images)} images added successfully'
    }, status=status.HTTP_201_CREATED)

@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_product_image(request, pk, image_id):
    """Delete a specific product image"""
    if request.user.user_type != 'seller':
        return Response({'error': 'Only sellers can manage product images'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    try:
        product = Product.objects.get(pk=pk, seller=request.user)
        image = ProductImage.objects.get(id=image_id, product=product)
        
        # Prevent deletion of the last image
        if product.images.count() <= 1:
            return Response({'error': 'Cannot delete the last product image'}, 
                           status=status.HTTP_400_BAD_REQUEST)
        
        # If deleting primary image, make another image primary
        if image.is_primary:
            next_image = product.images.exclude(id=image_id).first()
            if next_image:
                next_image.is_primary = True
                next_image.save()
        
        image.delete()
        return Response({'message': 'Image deleted successfully'}, 
                       status=status.HTTP_204_NO_CONTENT)
    
    except Product.DoesNotExist:
        return Response({'error': 'Product not found or not owned by you'}, 
                       status=status.HTTP_404_NOT_FOUND)
    except ProductImage.DoesNotExist:
        return Response({'error': 'Image not found'}, 
                       status=status.HTTP_404_NOT_FOUND)

@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def set_primary_image(request, pk, image_id):
    """Set a specific image as the primary product image"""
    if request.user.user_type != 'seller':
        return Response({'error': 'Only sellers can manage product images'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    try:
        product = Product.objects.get(pk=pk, seller=request.user)
        
        # Remove primary status from all images
        product.images.update(is_primary=False)
        
        # Set new primary image
        image = ProductImage.objects.get(id=image_id, product=product)
        image.is_primary = True
        image.save()
        
        return Response({'message': 'Primary image updated successfully'})
    
    except Product.DoesNotExist:
        return Response({'error': 'Product not found or not owned by you'}, 
                       status=status.HTTP_404_NOT_FOUND)
    except ProductImage.DoesNotExist:
        return Response({'error': 'Image not found'}, 
                       status=status.HTTP_404_NOT_FOUND)
