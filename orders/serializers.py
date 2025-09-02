from rest_framework import serializers
from .models import Cart, CartItem, Order, OrderItem, Dispute
from products.serializers import ProductListSerializer

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    total_price = serializers.ReadOnlyField()
    seller_university = serializers.CharField(source='product.seller.university', read_only=True)
    seller_contact = serializers.CharField(source='product.seller.phone_number', read_only=True)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'total_price', 
                 'seller_university', 'seller_contact', 'added_at']

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.ReadOnlyField()
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total_items', 'total_price', 'created_at', 'updated_at']

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    seller_name = serializers.CharField(source='seller.username', read_only=True)
    seller_university = serializers.CharField(source='seller.university', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'product_name', 'seller_name', 'seller_university', 
                 'quantity', 'price', 'created_at']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    buyer_name = serializers.CharField(source='buyer.username', read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'order_number', 'buyer_name', 'status', 'total_amount', 
                 'items', 'created_at', 'updated_at']

class DisputeSerializer(serializers.ModelSerializer):
    reporter_name = serializers.CharField(source='reporter.username', read_only=True)
    product_name = serializers.CharField(source='order_item.product.name', read_only=True)

    class Meta:
        model = Dispute
        fields = ['id', 'order_item', 'reporter_name', 'product_name', 
                 'dispute_type', 'description', 'status', 'created_at', 'updated_at']
        read_only_fields = ['reporter']
