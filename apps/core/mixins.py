"""
Reusable model mixins for the PCP project.
"""

from django.db import models


class TimestampMixin(models.Model):
    """
    Abstract mixin that adds created_at and updated_at timestamps.
    Inherit from this in any model that needs automatic timestamps.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
