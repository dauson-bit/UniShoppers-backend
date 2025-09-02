from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem, Order, OrderItem, Dispute
from .serializers import CartSerializer, CartItemSerializer, OrderSerializer, DisputeSerializer
from products.models import Product
import uuid

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_cart(request):
    """Get user's cart"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    serializer = CartSerializer(cart, context={'request': request})
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_to_cart(request):
    """Add product to cart"""
    product_id = request.data.get('product_id')
    quantity = request.data.get('quantity', 1)
    
    try:
        product = Product.objects.get(id=product_id, is_available=True)
    except Product.DoesNotExist:
        return Response({'error': 'Product not found or not available'}, 
                       status=status.HTTP_404_NOT_FOUND)
    
    # Prevent users from adding their own products to cart
    if product.seller == request.user:
        return Response({'error': 'You cannot add your own product to cart'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart, 
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += int(quantity)
        cart_item.save()
    
    serializer = CartItemSerializer(cart_item, context={'request': request})
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_cart_item(request, item_id):
    """Update cart item quantity"""
    try:
        cart_item = CartItem.objects.get(id=item_id, cart__user=request.user)
    except CartItem.DoesNotExist:
        return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)
    
    quantity = request.data.get('quantity', 1)
    if quantity <= 0:
        cart_item.delete()
        return Response({'message': 'Item removed from cart'}, status=status.HTTP_204_NO_CONTENT)
    
    cart_item.quantity = quantity
    cart_item.save()
    
    serializer = CartItemSerializer(cart_item, context={'request': request})
    return Response(serializer.data)

@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def remove_from_cart(request, item_id):
    """Remove item from cart"""
    try:
        cart_item = CartItem.objects.get(id=item_id, cart__user=request.user)
        cart_item.delete()
        return Response({'message': 'Item removed from cart'}, status=status.HTTP_204_NO_CONTENT)
    except CartItem.DoesNotExist:
        return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_order(request):
    """Create order from cart"""
    try:
        cart = Cart.objects.get(user=request.user)
    except Cart.DoesNotExist:
        return Response({'error': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)
    
    if not cart.items.exists():
        return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Create order
    order = Order.objects.create(
        buyer=request.user,
        order_number=f"UNI-{uuid.uuid4().hex[:8].upper()}",
        total_amount=cart.total_price
    )
    
    # Create order items
    for cart_item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            product=cart_item.product,
            seller=cart_item.product.seller,
            quantity=cart_item.quantity,
            price=cart_item.product.discounted_price
        )
    
    # Clear cart
    cart.items.all().delete()
    
    serializer = OrderSerializer(order, context={'request': request})
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_orders(request):
    """Get user's orders"""
    orders = Order.objects.filter(buyer=request.user).order_by('-created_at')
    serializer = OrderSerializer(orders, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_sales(request):
    """Get seller's sales"""
    if request.user.user_type != 'seller':
        return Response({'error': 'Only sellers can view sales'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    orders = Order.objects.filter(items__seller=request.user).distinct().order_by('-created_at')
    serializer = OrderSerializer(orders, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_dispute(request):
    """Create a dispute for an order item"""
    order_item_id = request.data.get('order_item_id')
    
    try:
        order_item = OrderItem.objects.get(id=order_item_id, order__buyer=request.user)
    except OrderItem.DoesNotExist:
        return Response({'error': 'Order item not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Check if dispute already exists
    if Dispute.objects.filter(order_item=order_item).exists():
        return Response({'error': 'Dispute already exists for this item'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    serializer = DisputeSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(reporter=request.user, order_item=order_item)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_disputes(request):
    """Get user's disputes"""
    disputes = Dispute.objects.filter(reporter=request.user).order_by('-created_at')
    serializer = DisputeSerializer(disputes, many=True, context={'request': request})
    return Response(serializer.data)
