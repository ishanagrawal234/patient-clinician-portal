"""
Models for clinician specialties and hospital affiliations.
"""

from django.db import models

from apps.core.mixins import TimestampMixin


class Specialty(TimestampMixin):
    """Medical specialty (e.g., Cardiology, Dermatology)."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text='CSS class or emoji for the specialty icon.',
    )

    class Meta:
        verbose_name = 'Specialty'
        verbose_name_plural = 'Specialties'
        ordering = ['name']

    def __str__(self):
        return self.name


class Hospital(TimestampMixin):
    """Hospital or clinic where clinicians are affiliated."""
    name = models.CharField(max_length=200)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Hospital'
        verbose_name_plural = 'Hospitals'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} — {self.city}'
