"""
Django admin configuration for accounts models.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, PatientProfile, ClinicianProfile, VerificationDocument


class PatientProfileInline(admin.StackedInline):
    model = PatientProfile
    can_delete = False
    verbose_name_plural = 'Patient Profile'
    fk_name = 'user'


class ClinicianProfileInline(admin.StackedInline):
    model = ClinicianProfile
    can_delete = False
    verbose_name_plural = 'Clinician Profile'
    fk_name = 'user'


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom admin for the User model using email instead of username."""
    list_display = ('email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('-date_joined',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone')}),
        ('Role', {'fields': ('role',)}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'role', 'password1', 'password2'),
        }),
    )

    def get_inlines(self, request, obj=None):
        """Show the appropriate profile inline based on user role."""
        if obj is None:
            return []
        if obj.is_patient:
            return [PatientProfileInline]
        elif obj.is_clinician:
            return [ClinicianProfileInline]
        return []


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'date_of_birth', 'gender', 'blood_group')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')
    list_filter = ('gender',)


@admin.register(ClinicianProfile)
class ClinicianProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'license_number', 'verification_status',
        'experience_years', 'rating', 'current_load',
    )
    list_filter = ('verification_status', 'specialties')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'license_number')
    filter_horizontal = ('specialties', 'hospitals')


@admin.register(VerificationDocument)
class VerificationDocumentAdmin(admin.ModelAdmin):
    list_display = ('clinician', 'document_type', 'status', 'created_at', 'reviewed_at')
    list_filter = ('document_type', 'status')
    search_fields = ('clinician__user__email',)
    readonly_fields = ('created_at', 'reviewed_at')
