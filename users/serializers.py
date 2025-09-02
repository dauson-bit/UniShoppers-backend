from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import CustomUser, Region, University

class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ['id', 'name']

class UniversitySerializer(serializers.ModelSerializer):
    region_name = serializers.CharField(source='region.name', read_only=True)
    
    class Meta:
        model = University
        fields = ['id', 'name', 'region', 'region_name']

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    region_id = serializers.IntegerField(write_only=True)
    university_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'full_name', 'phone_number', 
                 'user_type', 'region_id', 'university_id', 'password', 'password_confirm',
                 'profile_picture', 'theme_mode']
    
    def validate_username(self, value):
        if CustomUser.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists")
        return value
    
    def validate_email(self, value):
        if CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value
    
    def validate_phone_number(self, value):
        if value and CustomUser.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("Phone number already exists")
        return value
    
    def validate(self, attrs):
        # Validate password confirmation
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password_confirm": "Passwords don't match"})
        
        # Validate region exists
        region_id = attrs.get('region_id')
        try:
            region = Region.objects.get(id=region_id)
        except Region.DoesNotExist:
            raise serializers.ValidationError({"region_id": "Invalid region selected"})
        
        # Validate university exists and belongs to selected region
        university_id = attrs.get('university_id')
        try:
            university = University.objects.get(id=university_id)
            if university.region.id != region_id:
                raise serializers.ValidationError({"university_id": "University does not belong to selected region"})
        except University.DoesNotExist:
            raise serializers.ValidationError({"university_id": "Invalid university selected"})
        
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        region_id = validated_data.pop('region_id')
        university_id = validated_data.pop('university_id')
        password = validated_data.pop('password')
        
        # Get the region and university objects
        region = Region.objects.get(id=region_id)
        university = University.objects.get(id=university_id)
        validated_data['region'] = region
        validated_data['university'] = university
        
        # Create user
        user = CustomUser.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user

class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        if username and password:
            # Try to authenticate with username first
            user = authenticate(username=username, password=password)
            
            # If that fails and username looks like email, try email authentication
            if not user and '@' in username:
                try:
                    # Find user by email and authenticate with their username
                    user_obj = CustomUser.objects.get(email=username)
                    user = authenticate(username=user_obj.username, password=password)
                except CustomUser.DoesNotExist:
                    pass
            
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include username and password')

class UserProfileSerializer(serializers.ModelSerializer):
    university_name = serializers.CharField(source='university.name', read_only=True)
    region_name = serializers.CharField(source='region.name', read_only=True)
    
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'full_name', 
                 'phone_number', 'user_type', 'university', 'university_name', 
                 'region_name', 'profile_picture', 'theme_mode', 'created_at']
        read_only_fields = ['id', 'username', 'created_at', 'university_name', 'region_name']
