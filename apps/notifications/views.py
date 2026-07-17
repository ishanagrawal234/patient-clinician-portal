"""
Notification views: list, mark read, unread count API.
"""

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST

from .models import Notification


@login_required
def notification_list(request):
    """Display all notifications for the current user."""
    notifications = Notification.objects.filter(user=request.user)
    return render(request, 'notifications/list.html', {
        'notifications': notifications,
    })


@login_required
@require_POST
def mark_read(request, notification_id):
    """Mark a single notification as read."""
    notification = get_object_or_404(
        Notification, pk=notification_id, user=request.user
    )
    notification.is_read = True
    notification.save(update_fields=['is_read'])

    # If AJAX request, return JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok'})
    return redirect('notifications:list')


@login_required
@require_POST
def mark_all_read(request):
    """Mark all notifications as read for the current user."""
    Notification.objects.filter(
        user=request.user, is_read=False
    ).update(is_read=True)

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok'})
    return redirect('notifications:list')


@login_required
def unread_count(request):
    """
    AJAX endpoint for polling: returns the unread notification count.
    Called by notifications.js every N seconds.
    """
    count = Notification.objects.filter(
        user=request.user, is_read=False
    ).count()
    return JsonResponse({'count': count})
