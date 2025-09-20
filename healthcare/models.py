from django.db import models
from django.contrib.auth.models import User


class Patient(models.Model):
    """
    Patient model to store patient information.
    Each patient is associated with a user who created the record.
    """
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_patients')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'patients'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.age} years)"


class Doctor(models.Model):
    """
    Doctor model to store doctor information.
    Doctors are global entities, not associated with specific users.
    """
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    specialty = models.CharField(max_length=100)
    experience_years = models.IntegerField()
    phone = models.CharField(max_length=15)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'doctors'
        ordering = ['name']
    
    def __str__(self):
        return f"Dr. {self.name} - {self.specialty}"


class PatientDoctorMapping(models.Model):
    """
    Mapping model to associate patients with doctors.
    Ensures unique patient-doctor relationships.
    """
    id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='doctor_mappings')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='patient_mappings')
    assigned_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'patient_doctor_mappings'
        unique_together = ['patient', 'doctor']
        ordering = ['-assigned_at']
    
    def __str__(self):
        return f"{self.patient.name} - Dr. {self.doctor.name}"