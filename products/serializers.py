from rest_framework import serializers
from .models import Category, Product, ProductImage, ProductVideo, ProductRating

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'created_at']

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'is_primary', 'created_at']

class ProductVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVideo
        fields = ['id', 'video', 'title', 'created_at']

class ProductRatingSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = ProductRating
        fields = ['id', 'user', 'user_name', 'rating', 'comment', 'created_at']
        read_only_fields = ['user']

class ProductListSerializer(serializers.ModelSerializer):
    seller_name = serializers.CharField(source='seller.username', read_only=True)
    seller_university = serializers.CharField(source='seller.university', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    primary_image = serializers.SerializerMethodField()
    average_rating = serializers.ReadOnlyField()
    discounted_price = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'discounted_price', 
                 'condition', 'is_available', 'is_featured', 'is_best_seller', 
                 'is_discount', 'discount_percentage', 'seller_name', 
                 'seller_university', 'category_name', 'primary_image', 
                 'average_rating', 'views_count', 'created_at']

    def get_primary_image(self, obj):
        primary_image = obj.images.filter(is_primary=True).first()
        if primary_image:
            return self.context['request'].build_absolute_uri(primary_image.image.url)
        first_image = obj.images.first()
        if first_image:
            return self.context['request'].build_absolute_uri(first_image.image.url)
        return None

class ProductDetailSerializer(serializers.ModelSerializer):
    seller_name = serializers.CharField(source='seller.username', read_only=True)
    seller_university = serializers.CharField(source='seller.university', read_only=True)
    seller_region = serializers.CharField(source='seller.university.region.name', read_only=True)
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    videos = ProductVideoSerializer(many=True, read_only=True)
    ratings = ProductRatingSerializer(many=True, read_only=True)
    average_rating = serializers.ReadOnlyField()
    discounted_price = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'discounted_price',
                 'condition', 'is_available', 'is_featured', 'is_best_seller',
                 'is_discount', 'discount_percentage', 'seller_name',
                 'seller_university', 'seller_region', 'category', 'images',
                 'videos', 'ratings', 'average_rating', 'views_count',
                 'created_at', 'updated_at']

class ProductCreateSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    uploaded_images = serializers.ListField(
        child=serializers.ImageField(max_length=1000000, allow_empty_file=False, use_url=False),
        write_only=True, required=False
    )
    category_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'condition', 'category_id',
                 'is_available', 'is_discount', 'discount_percentage', 'images',
                 'uploaded_images']
    
    def validate_category_id(self, value):
        try:
            Category.objects.get(id=value)
            return value
        except Category.DoesNotExist:
            raise serializers.ValidationError("Invalid category selected")
    
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0")
        return value
    
    def validate_discount_percentage(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("Discount percentage must be between 0 and 100")
        return value
    
    def validate(self, attrs):
        # Check if user is a seller
        user = self.context['request'].user
        if user.user_type != 'seller':
            raise serializers.ValidationError("Only sellers can create products")
        
        # Validate discount logic
        is_discount = attrs.get('is_discount', False)
        discount_percentage = attrs.get('discount_percentage', 0)
        
        if is_discount and discount_percentage <= 0:
            raise serializers.ValidationError("Discount percentage must be greater than 0 when discount is enabled")
        
        if not is_discount and discount_percentage > 0:
            attrs['discount_percentage'] = 0
        
        return attrs

    def create(self, validated_data):
        uploaded_images = validated_data.pop('uploaded_images', [])
        category_id = validated_data.pop('category_id')
        category = Category.objects.get(id=category_id)
        validated_data['category'] = category
        
        product = Product.objects.create(seller=self.context['request'].user, **validated_data)
        
        for i, image in enumerate(uploaded_images):
            ProductImage.objects.create(
                product=product,
                image=image,
                is_primary=(i == 0)  # First image is primary
            )
        
        return product

class ProductUpdateSerializer(serializers.ModelSerializer):
    category_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'condition', 'category_id',
                 'is_available', 'is_discount', 'discount_percentage']
    
    def validate_category_id(self, value):
        if value:
            try:
                Category.objects.get(id=value)
                return value
            except Category.DoesNotExist:
                raise serializers.ValidationError("Invalid category selected")
        return value
    
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0")
        return value
    
    def update(self, instance, validated_data):
        # Check if user is the seller of this product
        user = self.context['request'].user
        if instance.seller != user:
            raise serializers.ValidationError("You can only update your own products")
        
        category_id = validated_data.pop('category_id', None)
        if category_id:
            category = Category.objects.get(id=category_id)
            validated_data['category'] = category
        
        return super().update(instance, validated_data)
