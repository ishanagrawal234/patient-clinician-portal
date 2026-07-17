"""
Notification model.
"""

from django.db import models

from apps.core.constants import NotificationType
from apps.core.mixins import TimestampMixin


class Notification(TimestampMixin):
    """
    In-app notification for users.
    Created by the notification service when events occur (query verified,
    appointment booked, account approved, etc.).
    """
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    notification_type = models.CharField(
        max_length=30,
        choices=NotificationType.choices,
        default=NotificationType.GENERAL,
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    action_url = models.CharField(
        max_length=500,
        blank=True,
        help_text='URL to navigate to when notification is clicked.',
    )

    class Meta:
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']

    def __str__(self):
        read_status = '✓' if self.is_read else '○'
        return f'{read_status} {self.title} → {self.user}'
