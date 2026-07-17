"""
Admin views for managing clinician verification.
"""

import logging
from datetime import timezone

from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone as dj_timezone

from apps.core.constants import VerificationStatus
from apps.accounts.decorators import admin_required
from ..models import ClinicianProfile, VerificationDocument

logger = logging.getLogger(__name__)


@admin_required
def pending_clinicians(request):
    """List clinicians awaiting verification."""
    pending = ClinicianProfile.objects.filter(
        verification_status__in=[
            VerificationStatus.PENDING,
            VerificationStatus.UNDER_REVIEW,
        ]
    ).select_related('user').prefetch_related('documents')

    return render(request, 'accounts/admin/pending_clinicians.html', {
        'pending_clinicians': pending,
    })


@admin_required
def verify_clinician(request, clinician_id):
    """View clinician details and approve/reject their account."""
    profile = get_object_or_404(ClinicianProfile, pk=clinician_id)
    documents = profile.documents.all()

    if request.method == 'POST':
        action = request.POST.get('action')
        notes = request.POST.get('notes', '')

        if action == 'approve':
            profile.verification_status = VerificationStatus.APPROVED
            profile.verification_notes = notes
            profile.user.is_active = True
            profile.user.save()
            profile.save()
            # Update all document statuses
            documents.update(
                status=VerificationStatus.APPROVED,
                reviewed_by=request.user,
                reviewed_at=dj_timezone.now(),
            )
            messages.success(
                request,
                f'Clinician {profile.display_name} has been approved.'
            )
            logger.info(
                f'Clinician approved: {profile.user.email} by {request.user.email}'
            )
            # TODO: Send notification to clinician

        elif action == 'reject':
            profile.verification_status = VerificationStatus.REJECTED
            profile.verification_notes = notes
            profile.save()
            documents.update(
                status=VerificationStatus.REJECTED,
                reviewed_by=request.user,
                reviewed_at=dj_timezone.now(),
                admin_notes=notes,
            )
            messages.warning(
                request,
                f'Clinician {profile.display_name} has been rejected.'
            )
            logger.info(
                f'Clinician rejected: {profile.user.email} by {request.user.email}'
            )
            # TODO: Send notification to clinician

        return redirect('accounts:pending_clinicians')

    return render(request, 'accounts/admin/verify_clinician.html', {
        'profile': profile,
        'documents': documents,
    })
