from django.contrib import admin
from .models import Patient, Doctor, PatientDoctorMapping


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('name', 'age', 'gender', 'phone', 'created_by', 'created_at')
    list_filter = ('gender', 'created_at', 'created_by')
    search_fields = ('name', 'phone', 'address')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'specialty', 'experience_years', 'phone', 'created_at')
    list_filter = ('specialty', 'created_at')
    search_fields = ('name', 'specialty', 'phone')
    readonly_fields = ('created_at',)
    ordering = ('name',)


@admin.register(PatientDoctorMapping)
class PatientDoctorMappingAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'assigned_at')
    list_filter = ('assigned_at', 'doctor__specialty')
    search_fields = ('patient__name', 'doctor__name')
    readonly_fields = ('assigned_at',)
    ordering = ('-assigned_at',)