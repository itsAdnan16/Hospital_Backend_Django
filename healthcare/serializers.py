from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import Patient, Doctor, PatientDoctorMapping


class UserRegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    Uses email as username and includes first_name for the name field.
    """
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    first_name = serializers.CharField(max_length=30, source='name')
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password_confirm', 'first_name')
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match.")
        return attrs
    
    def validate_username(self, value):
        # Use email as username
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return value
    
    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def create(self, validated_data):
        # Remove password_confirm from validated_data
        validated_data.pop('password_confirm')
        
        # Set email as username
        validated_data['username'] = validated_data['email']
        
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('name', '')
        )
        return user


class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    """
    username = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials.')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include "username" and "password".')


class PatientSerializer(serializers.ModelSerializer):
    """
    Serializer for Patient model.
    created_by is read-only and automatically set to the current user.
    """
    created_by = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = Patient
        fields = ('id', 'name', 'age', 'gender', 'address', 'phone', 'created_by', 'created_at')
        read_only_fields = ('id', 'created_by', 'created_at')
    
    def validate_age(self, value):
        if value <= 0:
            raise serializers.ValidationError("Age must be greater than 0.")
        if value > 150:
            raise serializers.ValidationError("Age must be less than 150.")
        return value
    
    def validate_phone(self, value):
        if not value.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', '').isdigit():
            raise serializers.ValidationError("Phone number must contain only digits and common formatting characters.")
        return value


class DoctorSerializer(serializers.ModelSerializer):
    """
    Serializer for Doctor model.
    """
    class Meta:
        model = Doctor
        fields = ('id', 'name', 'specialty', 'experience_years', 'phone', 'created_at')
        read_only_fields = ('id', 'created_at')
    
    def validate_experience_years(self, value):
        if value < 0:
            raise serializers.ValidationError("Experience years cannot be negative.")
        if value > 100:
            raise serializers.ValidationError("Experience years must be less than 100.")
        return value
    
    def validate_phone(self, value):
        if not value.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', '').isdigit():
            raise serializers.ValidationError("Phone number must contain only digits and common formatting characters.")
        return value


class MappingSerializer(serializers.ModelSerializer):
    """
    Serializer for PatientDoctorMapping model.
    """
    patient_id = serializers.IntegerField(write_only=True)
    doctor_id = serializers.IntegerField(write_only=True)
    patient_name = serializers.CharField(source='patient.name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    doctor_specialty = serializers.CharField(source='doctor.specialty', read_only=True)
    
    class Meta:
        model = PatientDoctorMapping
        fields = ('id', 'patient_id', 'doctor_id', 'patient_name', 'doctor_name', 
                 'doctor_specialty', 'assigned_at')
        read_only_fields = ('id', 'assigned_at')
    
    def validate_patient_id(self, value):
        try:
            Patient.objects.get(id=value)
        except Patient.DoesNotExist:
            raise serializers.ValidationError("Patient with this ID does not exist.")
        return value
    
    def validate_doctor_id(self, value):
        try:
            Doctor.objects.get(id=value)
        except Doctor.DoesNotExist:
            raise serializers.ValidationError("Doctor with this ID does not exist.")
        return value
    
    def validate(self, attrs):
        patient_id = attrs.get('patient_id')
        doctor_id = attrs.get('doctor_id')
        
        # Check if mapping already exists
        if PatientDoctorMapping.objects.filter(patient_id=patient_id, doctor_id=doctor_id).exists():
            raise serializers.ValidationError("This patient-doctor mapping already exists.")
        
        return attrs
    
    def create(self, validated_data):
        patient = Patient.objects.get(id=validated_data['patient_id'])
        doctor = Doctor.objects.get(id=validated_data['doctor_id'])
        
        mapping = PatientDoctorMapping.objects.create(
            patient=patient,
            doctor=doctor
        )
        return mapping


class UserSerializer(serializers.ModelSerializer):
    """
    Simple user serializer for returning user information.
    """
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'date_joined')
        read_only_fields = ('id', 'username', 'date_joined')
