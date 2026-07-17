"""
Clinician routing: automatically assign a query to the best-fit
clinician based on specialty match, current workload, and availability.

Weighted scoring:
    - Specialty match:  25% (ROUTING_WEIGHT_SPECIALTY)
    - Current load:     40% (ROUTING_WEIGHT_LOAD)
    - Availability:     35% (ROUTING_WEIGHT_AVAILABILITY)
"""

import logging
from datetime import date

from django.utils import timezone as dj_timezone

from apps.accounts.models import ClinicianProfile
from apps.appointments.models import AvailabilitySlot, BlockedDate
from apps.core.constants import (
    QueryStatus,
    UrgencyLevel,
    VerificationStatus,
    ROUTING_WEIGHT_LOAD,
    ROUTING_WEIGHT_AVAILABILITY,
    ROUTING_WEIGHT_SPECIALTY,
)
from apps.notifications.services import notify_query_assigned, notify_urgent_query

logger = logging.getLogger(__name__)


def _get_eligible_clinicians(specialty=None):
    """
    Get all verified clinicians, optionally filtered by specialty.
    Returns a queryset of ClinicianProfile.
    """
    qs = ClinicianProfile.objects.filter(
        verification_status=VerificationStatus.APPROVED,
    ).select_related('user')

    if specialty:
        # Prefer clinicians with matching specialty, but include all as fallback
        specialists = qs.filter(specialties=specialty)
        if specialists.exists():
            return specialists, True
    return qs, False


def _score_clinician(clinician, has_specialty_match, today):
    """
    Calculate a routing score for a clinician. Higher is better.

    Factors:
        1. Load score: fewer pending queries = higher score
        2. Availability score: available today = higher score
        3. Specialty score: matching specialty = higher score
    """
    # Load score: inverse of current load (0 load = 1.0, 10+ load = 0.0)
    max_load = 10
    load_score = max(0.0, 1.0 - (clinician.current_load / max_load))

    # Availability score: check if clinician is available today
    day_of_week = today.weekday()
    is_available = AvailabilitySlot.objects.filter(
        clinician=clinician,
        day_of_week=day_of_week,
        is_active=True,
    ).exists()
    is_blocked = BlockedDate.objects.filter(
        clinician=clinician,
        date=today,
    ).exists()
    availability_score = 1.0 if (is_available and not is_blocked) else 0.3

    # Specialty score
    specialty_score = 1.0 if has_specialty_match else 0.3

    # Weighted total
    total = (
        ROUTING_WEIGHT_LOAD * load_score
        + ROUTING_WEIGHT_AVAILABILITY * availability_score
        + ROUTING_WEIGHT_SPECIALTY * specialty_score
    )

    return total


def assign_clinician(query):
    """
    Assign the best-fit clinician to a query.

    Updates the query's assigned_clinician, status, and assigned_at fields.
    Sends notifications to the assigned clinician.

    Args:
        query: The Query instance to assign.

    Returns:
        ClinicianProfile or None: The assigned clinician, or None if no
        eligible clinician was found.
    """
    specialty = query.detected_specialty
    clinicians, specialty_matched = _get_eligible_clinicians(specialty)

    if not clinicians.exists():
        logger.warning(
            f'No eligible clinicians found for query #{query.pk}. '
            f'Query remains unassigned.'
        )
        return None

    today = date.today()

    # Score each clinician
    scored = []
    for clinician in clinicians:
        score = _score_clinician(clinician, specialty_matched, today)
        scored.append((score, clinician))

    # Sort by score descending, pick the best
    scored.sort(key=lambda x: x[0], reverse=True)
    best_score, best_clinician = scored[0]

    # Assign
    query.assigned_clinician = best_clinician
    query.status = QueryStatus.ASSIGNED
    query.assigned_at = dj_timezone.now()
    query.save(update_fields=['assigned_clinician', 'status', 'assigned_at'])

    # Update clinician's current load
    best_clinician.current_load += 1
    best_clinician.save(update_fields=['current_load'])

    logger.info(
        f'Query #{query.pk} assigned to {best_clinician.display_name} '
        f'(score: {best_score:.3f}, load: {best_clinician.current_load})'
    )

    # Send notifications
    try:
        notify_query_assigned(best_clinician.user, query)
        # Send urgent notification for HIGH/CRITICAL queries
        if query.urgency_level in [UrgencyLevel.HIGH, UrgencyLevel.CRITICAL]:
            notify_urgent_query(best_clinician.user, query)
    except Exception as e:
        logger.warning(f'Failed to send assignment notification: {e}')

    return best_clinician
