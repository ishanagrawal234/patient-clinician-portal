"""
Notification service — centralized notification creation.
All parts of the app use this service instead of creating Notification objects directly.
"""

import logging

from apps.core.constants import NotificationType
from .models import Notification

logger = logging.getLogger(__name__)


def create_notification(user, notification_type, title, message, action_url=''):
    """
    Create a notification for a user.
    This is the single entry point for all notification creation across the app.
    """
    notification = Notification.objects.create(
        user=user,
        notification_type=notification_type,
        title=title,
        message=message,
        action_url=action_url,
    )
    logger.info(f'Notification created: "{title}" for {user.email}')
    return notification


def notify_query_verified(patient_user, query):
    """Notify patient that their query has been verified."""
    clinician_name = query.assigned_clinician.display_name if query.assigned_clinician else 'a clinician'
    return create_notification(
        user=patient_user,
        notification_type=NotificationType.QUERY_VERIFIED,
        title='Query Verified',
        message=f'Your query has been verified by {clinician_name}.',
        action_url=f'/chat/query/{query.pk}/',
    )


def notify_query_assigned(clinician_user, query):
    """Notify clinician that a query has been assigned to them."""
    urgency = query.get_urgency_level_display()
    return create_notification(
        user=clinician_user,
        notification_type=NotificationType.QUERY_ASSIGNED,
        title=f'New Query Assigned ({urgency})',
        message=f'A new patient query has been assigned to you for verification.',
        action_url=f'/chat/verify/{query.pk}/',
    )


def notify_urgent_query(clinician_user, query):
    """Notify clinician of a high-urgency query."""
    return create_notification(
        user=clinician_user,
        notification_type=NotificationType.QUERY_URGENT,
        title='🔴 Urgent Query Requires Attention',
        message='A critical patient query needs your immediate review.',
        action_url=f'/chat/verify/{query.pk}/',
    )


def notify_appointment_requested(clinician_user, appointment):
    """Notify clinician of a new appointment request."""
    patient_name = appointment.patient.user.get_full_name()
    return create_notification(
        user=clinician_user,
        notification_type=NotificationType.APPOINTMENT_REQUESTED,
        title='New Appointment Request',
        message=f'{patient_name} has requested an appointment on {appointment.scheduled_date}.',
        action_url=f'/appointments/{appointment.pk}/',
    )


def notify_appointment_accepted(patient_user, appointment):
    """Notify patient that their appointment has been accepted."""
    clinician_name = appointment.clinician.display_name
    return create_notification(
        user=patient_user,
        notification_type=NotificationType.APPOINTMENT_ACCEPTED,
        title='Appointment Confirmed',
        message=f'Your appointment with {clinician_name} on {appointment.scheduled_date} has been confirmed.',
        action_url=f'/appointments/{appointment.pk}/',
    )


def notify_appointment_declined(patient_user, appointment):
    """Notify patient that their appointment has been declined."""
    clinician_name = appointment.clinician.display_name
    return create_notification(
        user=patient_user,
        notification_type=NotificationType.APPOINTMENT_DECLINED,
        title='Appointment Declined',
        message=f'Your appointment with {clinician_name} has been declined. Reason: {appointment.decline_reason}',
        action_url=f'/appointments/',
    )


def notify_account_approved(clinician_user):
    """Notify clinician that their account has been approved."""
    return create_notification(
        user=clinician_user,
        notification_type=NotificationType.ACCOUNT_APPROVED,
        title='Account Approved! 🎉',
        message='Your clinician account has been verified and approved. You can now access the portal.',
        action_url='/dashboard/',
    )


def notify_account_rejected(clinician_user, reason=''):
    """Notify clinician that their account has been rejected."""
    msg = 'Your clinician account verification was not approved.'
    if reason:
        msg += f' Reason: {reason}'
    msg += ' You may resubmit your documents.'
    return create_notification(
        user=clinician_user,
        notification_type=NotificationType.ACCOUNT_REJECTED,
        title='Account Verification Update',
        message=msg,
        action_url='/accounts/profile/',
    )
