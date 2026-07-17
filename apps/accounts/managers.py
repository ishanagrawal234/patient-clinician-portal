"""
Custom user manager for the PCP User model.
Handles user creation with role assignment.
"""

from django.contrib.auth.models import BaseUserManager

from apps.core.constants import UserRole


class UserManager(BaseUserManager):
    """
    Custom manager for User model where email is the unique identifier
    for authentication instead of username.
    """

    def _create_user(self, email, password, role, **extra_fields):
        """Internal method to create and save a User."""
        if not email:
            raise ValueError('Email address is required.')
        email = self.normalize_email(email)
        user = self.model(email=email, role=role, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, role=UserRole.PATIENT, **extra_fields):
        """Create a regular user (default role: Patient)."""
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, role, **extra_fields)

    def create_patient(self, email, password=None, **extra_fields):
        """Convenience method to create a patient user."""
        return self.create_user(email, password, role=UserRole.PATIENT, **extra_fields)

    def create_clinician(self, email, password=None, **extra_fields):
        """Convenience method to create a clinician user."""
        return self.create_user(email, password, role=UserRole.CLINICIAN, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        """Create a superuser with admin role."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(email, password, role=UserRole.ADMIN, **extra_fields)
