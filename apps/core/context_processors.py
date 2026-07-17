"""
Global context processors.
These inject data into every template automatically.
"""

from apps.core.constants import UserRole


def global_context(request):
    """
    Injects global data available to all templates:
    - user_role: The current user's role (or None)
    - unread_notification_count: Number of unread notifications
    - roles: The UserRole enum for template comparisons
    """
    context = {
        'roles': UserRole,
    }

    if request.user.is_authenticated:
        context['user_role'] = request.user.role
        # Notification count — imported here to avoid circular imports
        from apps.notifications.models import Notification
        context['unread_notification_count'] = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
    else:
        context['user_role'] = None
        context['unread_notification_count'] = 0

    return context
