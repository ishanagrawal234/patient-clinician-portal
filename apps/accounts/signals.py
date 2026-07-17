"""
Signals for the accounts app.
Automatically creates profile objects when users are created.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.core.constants import UserRole
from .models import User, PatientProfile, ClinicianProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Automatically create the corresponding profile when a user is created.
    - Patient → PatientProfile
    - Clinician → ClinicianProfile
    """
    if not created:
        return

    if instance.role == UserRole.PATIENT:
        PatientProfile.objects.get_or_create(user=instance)
    elif instance.role == UserRole.CLINICIAN:
        ClinicianProfile.objects.get_or_create(user=instance)
        # Notify admins that a new clinician needs verification
        try:
            from apps.notifications.services import notify_clinician_verification_requested
            notify_clinician_verification_requested(instance)
        except Exception as e:
            # Catch exceptions to prevent breaking user registration
            import logging
            logging.getLogger(__name__).error(f"Failed to notify admins of new clinician: {e}")
