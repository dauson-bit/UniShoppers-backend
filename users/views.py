from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import login, logout
from .serializers import (
    UserRegistrationSerializer, 
    UserLoginSerializer, 
    UserProfileSerializer,
    RegionSerializer,
    UniversitySerializer
)
from .models import CustomUser, Region, University

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    """Complete user registration after all steps are validated"""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'user': UserProfileSerializer(user).data,
            'token': token.key,
            'message': 'User registered successfully',
            'registration_complete': True
        }, status=status.HTTP_201_CREATED)
    return Response({
        'errors': serializer.errors,
        'message': 'Registration failed'
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_view(request):
    print(f"Login request data: {request.data}")  # Debug logging
    print(f"Request method: {request.method}")
    print(f"Content type: {request.content_type}")
    
    # Check if user exists in database
    username = request.data.get('username')
    if username:
        try:
            if '@' in username:
                user_exists = CustomUser.objects.filter(email=username).exists()
                print(f"User with email {username} exists: {user_exists}")
                if user_exists:
                    user_obj = CustomUser.objects.get(email=username)
                    print(f"Found user: {user_obj.username}, active: {user_obj.is_active}")
            else:
                user_exists = CustomUser.objects.filter(username=username).exists()
                print(f"User with username {username} exists: {user_exists}")
        except Exception as e:
            print(f"Error checking user: {e}")
    
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': UserProfileSerializer(user).data,
            'message': 'Login successful'
        }, status=status.HTTP_200_OK)
    
    print(f"Login validation errors: {serializer.errors}")  # Debug logging
    return Response({
        'errors': serializer.errors,
        'message': 'Login failed'
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    try:
        request.user.auth_token.delete()
        return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)
    except:
        return Response({'error': 'Error logging out'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT'])
@permission_classes([permissions.IsAuthenticated])
def profile(request):
    if request.method == 'GET':
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_regions(request):
    """Get all available regions for registration step 1"""
    regions = Region.objects.all()
    serializer = RegionSerializer(regions, many=True)
    return Response({
        'regions': serializer.data,
        'message': 'Regions retrieved successfully'
    })

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_universities_by_region(request, region_id):
    """Get universities for a specific region for registration step 2"""
    try:
        region = Region.objects.get(id=region_id)
        universities = University.objects.filter(region=region)
        serializer = UniversitySerializer(universities, many=True)
        return Response({
            'universities': serializer.data,
            'region': RegionSerializer(region).data,
            'message': f'Universities in {region.name} retrieved successfully'
        })
    except Region.DoesNotExist:
        return Response({
            'error': 'Region not found'
        }, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def validate_registration_step(request):
    """Validate individual registration steps before final submission"""
    step = request.data.get('step')
    
    if step == 'region':
        region_id = request.data.get('region_id')
        try:
            region = Region.objects.get(id=region_id)
            return Response({
                'valid': True,
                'region': RegionSerializer(region).data,
                'message': 'Region selection valid'
            })
        except Region.DoesNotExist:
            return Response({
                'valid': False,
                'error': 'Invalid region selected'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    elif step == 'university':
        university_id = request.data.get('university_id')
        region_id = request.data.get('region_id')
        try:
            university = University.objects.get(id=university_id)
            if university.region.id != region_id:
                return Response({
                    'valid': False,
                    'error': 'University does not belong to selected region'
                }, status=status.HTTP_400_BAD_REQUEST)
            return Response({
                'valid': True,
                'university': UniversitySerializer(university).data,
                'message': 'University selection valid'
            })
        except University.DoesNotExist:
            return Response({
                'valid': False,
                'error': 'Invalid university selected'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    elif step == 'user_type':
        user_type = request.data.get('user_type')
        if user_type in ['buyer', 'seller']:
            return Response({
                'valid': True,
                'user_type': user_type,
                'message': 'User type selection valid'
            })
        else:
            return Response({
                'valid': False,
                'error': 'Invalid user type. Must be buyer or seller'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    elif step == 'credentials':
        # Validate username, email, phone uniqueness
        errors = {}
        
        username = request.data.get('username')
        if username and CustomUser.objects.filter(username=username).exists():
            errors['username'] = 'Username already exists'
        
        email = request.data.get('email')
        if email and CustomUser.objects.filter(email=email).exists():
            errors['email'] = 'Email already exists'
        
        phone_number = request.data.get('phone_number')
        if phone_number and CustomUser.objects.filter(phone_number=phone_number).exists():
            errors['phone_number'] = 'Phone number already exists'
        
        password = request.data.get('password')
        password_confirm = request.data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            errors['password_confirm'] = "Passwords don't match"
        
        if password and len(password) < 8:
            errors['password'] = 'Password must be at least 8 characters long'
        
        if errors:
            return Response({
                'valid': False,
                'errors': errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'valid': True,
            'message': 'Credentials validation passed'
        })
    
    return Response({
        'error': 'Invalid step parameter'
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def upload_profile_picture(request):
    """Upload or update user profile picture"""
    if 'profile_picture' not in request.FILES:
        return Response({
            'error': 'No profile picture file provided'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user = request.user
    user.profile_picture = request.FILES['profile_picture']
    user.save()
    
    return Response({
        'message': 'Profile picture updated successfully',
        'profile_picture_url': user.profile_picture.url if user.profile_picture else None
    }, status=status.HTTP_200_OK)

@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_theme_mode(request):
    """Update user theme mode preference"""
    theme_mode = request.data.get('theme_mode')
    
    if theme_mode not in ['light', 'dark']:
        return Response({
            'error': 'Invalid theme mode. Must be "light" or "dark"'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user = request.user
    user.theme_mode = theme_mode
    user.save()
    
    return Response({
        'message': 'Theme mode updated successfully',
        'theme_mode': user.theme_mode
    }, status=status.HTTP_200_OK)
