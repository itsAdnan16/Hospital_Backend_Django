from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404

from .models import Patient, Doctor, PatientDoctorMapping
from .serializers import (
    UserRegisterSerializer, UserLoginSerializer, PatientSerializer, 
    DoctorSerializer, MappingSerializer, UserSerializer
)
from .permissions import IsOwnerOrReadOnly


class RegisterView(APIView):
    """
    User registration endpoint.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                },
                'message': 'User registered successfully'
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom login view that returns user data along with tokens.
    """
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == 200:
            # Get user data
            username = request.data.get('username')
            user = User.objects.get(username=username)
            user_data = UserSerializer(user).data
            
            # Add user data to response
            response.data['user'] = user_data
            response.data['message'] = 'Login successful'
        
        return response


class PatientViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Patient CRUD operations.
    Users can only access patients they created.
    """
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Filter patients to only show those created by the current user.
        """
        return Patient.objects.filter(created_by=self.request.user)
    
    def perform_create(self, serializer):
        """
        Automatically set the created_by field to the current user.
        """
        serializer.save(created_by=self.request.user)
    
    def get_object(self):
        """
        Ensure users can only access their own patients.
        """
        obj = super().get_object()
        if obj.created_by != self.request.user:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to access this patient.")
        return obj


class DoctorViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Doctor CRUD operations.
    All authenticated users can access all doctors.
    """
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]


class PatientDoctorMappingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Patient-Doctor mapping operations.
    """
    serializer_class = MappingSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Filter mappings to only show those for patients created by the current user.
        """
        return PatientDoctorMapping.objects.filter(
            patient__created_by=self.request.user
        )
    
    def perform_create(self, serializer):
        """
        Validate that the patient belongs to the current user.
        """
        patient_id = serializer.validated_data.get('patient_id')
        patient = get_object_or_404(Patient, id=patient_id)
        
        if patient.created_by != self.request.user:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can only assign doctors to your own patients.")
        
        serializer.save()
    
    def get_object(self):
        """
        Ensure users can only access mappings for their own patients.
        """
        obj = super().get_object()
        if obj.patient.created_by != self.request.user:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to access this mapping.")
        return obj
    
    @action(detail=False, methods=['get'])
    def by_patient(self, request):
        """
        Custom action to get all doctors for a specific patient.
        GET /api/mappings/by_patient/?patient_id=<patient_id>
        """
        patient_id = request.query_params.get('patient_id')
        
        if not patient_id:
            return Response(
                {'error': 'patient_id parameter is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            patient = Patient.objects.get(id=patient_id)
            
            # Check if patient belongs to current user
            if patient.created_by != request.user:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("You can only view doctors for your own patients.")
            
            mappings = PatientDoctorMapping.objects.filter(patient=patient)
            serializer = self.get_serializer(mappings, many=True)
            
            return Response({
                'patient': patient.name,
                'doctors': serializer.data
            })
            
        except Patient.DoesNotExist:
            return Response(
                {'error': 'Patient not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'])
    def by_doctor(self, request):
        """
        Custom action to get all patients for a specific doctor.
        GET /api/mappings/by_doctor/?doctor_id=<doctor_id>
        """
        doctor_id = request.query_params.get('doctor_id')
        
        if not doctor_id:
            return Response(
                {'error': 'doctor_id parameter is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            doctor = Doctor.objects.get(id=doctor_id)
            mappings = PatientDoctorMapping.objects.filter(
                doctor=doctor,
                patient__created_by=request.user
            )
            serializer = self.get_serializer(mappings, many=True)
            
            return Response({
                'doctor': f"Dr. {doctor.name}",
                'patients': serializer.data
            })
            
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Doctor not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )


class UserProfileView(APIView):
    """
    View to get current user profile information.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    def patch(self, request):
        """
        Update user profile information.
        """
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)