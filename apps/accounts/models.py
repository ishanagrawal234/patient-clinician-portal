"""
Account models: Custom User, PatientProfile, ClinicianProfile, VerificationDocument.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.core.constants import (
    DocumentType,
    Gender,
    UserRole,
    VerificationStatus,
)
from apps.core.mixins import TimestampMixin
from .managers import UserManager


class User(AbstractUser):
    """
    Custom User model using email as the primary identifier.
    Every user has a role: Patient, Clinician, or Admin.
    """
    # Remove the default username field — we use email instead
    username = None
    email = models.EmailField('email address', unique=True)
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.PATIENT,
    )
    phone = models.CharField(max_length=20, blank=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']

    def __str__(self):
        return f'{self.get_full_name()} ({self.get_role_display()})'

    @property
    def is_patient(self):
        return self.role == UserRole.PATIENT

    @property
    def is_clinician(self):
        return self.role == UserRole.CLINICIAN

    @property
    def is_admin_user(self):
        return self.role == UserRole.ADMIN


class PatientProfile(TimestampMixin):
    """
    Extended profile for patients.
    Created automatically via signal when a Patient user is registered.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='patient_profile',
    )
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        blank=True,
    )
    blood_group = models.CharField(max_length=5, blank=True)
    medical_history = models.TextField(
        blank=True,
        help_text='Any pre-existing conditions or relevant medical history.',
    )
    allergies = models.TextField(
        blank=True,
        help_text='Known allergies (medications, food, etc.).',
    )
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)

    class Meta:
        verbose_name = 'Patient Profile'
        verbose_name_plural = 'Patient Profiles'

    def __str__(self):
        return f'Patient: {self.user.get_full_name()}'


class ClinicianProfile(TimestampMixin):
    """
    Extended profile for clinicians.
    Created automatically via signal when a Clinician user is registered.
    Requires verification (document approval) before access is granted.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='clinician_profile',
    )
    license_number = models.CharField(
        max_length=50,
        blank=True,
        help_text='Medical license or registration number.',
    )
    experience_years = models.PositiveIntegerField(
        default=0,
        help_text='Years of professional experience.',
    )
    bio = models.TextField(
        blank=True,
        help_text='Short professional bio displayed on public profile.',
    )
    profile_image = models.ImageField(
        upload_to='clinician_photos/',
        null=True,
        blank=True,
    )
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
    )
    verification_notes = models.TextField(
        blank=True,
        help_text='Admin notes about verification decision.',
    )
    specialties = models.ManyToManyField(
        'clinicians.Specialty',
        blank=True,
        related_name='clinicians',
    )
    hospitals = models.ManyToManyField(
        'clinicians.Hospital',
        blank=True,
        related_name='clinicians',
    )
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        help_text='Average patient rating (0.00 - 5.00).',
    )
    total_ratings = models.PositiveIntegerField(
        default=0,
        help_text='Total number of ratings received.',
    )
    current_load = models.PositiveIntegerField(
        default=0,
        help_text='Number of currently pending queries assigned to this clinician.',
    )

    class Meta:
        verbose_name = 'Clinician Profile'
        verbose_name_plural = 'Clinician Profiles'

    def __str__(self):
        return f'Dr. {self.user.get_full_name()}'

    @property
    def is_verified(self):
        return self.verification_status == VerificationStatus.APPROVED

    @property
    def display_name(self):
        return f'Dr. {self.user.get_full_name()}'


class VerificationDocument(TimestampMixin):
    """
    Documents uploaded by clinicians for identity/credential verification.
    Reviewed by admins to approve/reject clinician accounts.
    """
    clinician = models.ForeignKey(
        ClinicianProfile,
        on_delete=models.CASCADE,
        related_name='documents',
    )
    document_type = models.CharField(
        max_length=30,
        choices=DocumentType.choices,
    )
    file = models.FileField(upload_to='verification_docs/')
    description = models.CharField(
        max_length=255,
        blank=True,
        help_text='Optional description of the document.',
    )
    status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
    )
    admin_notes = models.TextField(
        blank=True,
        help_text='Admin review notes for this document.',
    )
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_documents',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Verification Document'
        verbose_name_plural = 'Verification Documents'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_document_type_display()} - {self.clinician}'
