"""
Appointment views: browse clinicians, booking flow, manage appointments.
"""

import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from apps.accounts.models import ClinicianProfile
from apps.core.constants import AppointmentStatus, VerificationStatus
from apps.notifications.services import (
    notify_appointment_requested,
    notify_appointment_accepted,
    notify_appointment_declined,
)
from .models import Appointment, AvailabilitySlot
from .forms import AppointmentBookingForm

logger = logging.getLogger(__name__)


@login_required
def clinician_list(request):
    """Patient view to browse available clinicians."""
    if not request.user.is_patient:
        return redirect('dashboard:home')

    # Optional filters
    specialty_id = request.GET.get('specialty')
    search_q = request.GET.get('q', '').strip()

    clinicians = ClinicianProfile.objects.filter(
        verification_status=VerificationStatus.APPROVED
    ).select_related('user').prefetch_related('specialties', 'hospitals')

    if specialty_id:
        clinicians = clinicians.filter(specialties__id=specialty_id)
    if search_q:
        clinicians = clinicians.filter(user__first_name__icontains=search_q) | \
                     clinicians.filter(user__last_name__icontains=search_q)

    # Need specialties for filter dropdown
    from apps.clinicians.models import Specialty
    specialties = Specialty.objects.all()

    return render(request, 'appointments/clinician_list.html', {
        'clinicians': clinicians,
        'specialties': specialties,
        'current_specialty': specialty_id,
        'search_q': search_q,
    })


@login_required
def book_appointment(request, clinician_id):
    """Patient view to book an appointment with a specific clinician."""
    if not request.user.is_patient:
        return redirect('dashboard:home')

    clinician = get_object_or_404(
        ClinicianProfile, 
        pk=clinician_id,
        verification_status=VerificationStatus.APPROVED
    )
    
    # Get clinician's availability for display
    slots = AvailabilitySlot.objects.filter(
        clinician=clinician, is_active=True
    ).order_by('day_of_week', 'start_time')

    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST, clinician=clinician)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user.patient_profile
            appointment.clinician = clinician
            appointment.status = AppointmentStatus.REQUESTED
            appointment.save()

            # Notify clinician
            notify_appointment_requested(clinician.user, appointment)

            messages.success(request, f'Appointment requested with {clinician.display_name}.')
            logger.info(f'Appointment requested: Patient {request.user.email} -> Clinician {clinician.user.email}')
            
            return redirect('appointments:list')
    else:
        form = AppointmentBookingForm(clinician=clinician)

    return render(request, 'appointments/book.html', {
        'clinician': clinician,
        'form': form,
        'slots': slots,
    })


@login_required
def appointment_list(request):
    """View to list appointments for the current user (Patient or Clinician)."""
    context = {}
    
    if request.user.is_patient:
        profile = request.user.patient_profile
        upcoming = Appointment.objects.filter(
            patient=profile,
            status__in=[AppointmentStatus.REQUESTED, AppointmentStatus.ACCEPTED]
        ).select_related('clinician__user').order_by('scheduled_date', 'scheduled_time')
        
        past = Appointment.objects.filter(
            patient=profile
        ).exclude(
            status__in=[AppointmentStatus.REQUESTED, AppointmentStatus.ACCEPTED]
        ).select_related('clinician__user').order_by('-scheduled_date', '-scheduled_time')
        
    elif request.user.is_clinician:
        profile = request.user.clinician_profile
        upcoming = Appointment.objects.filter(
            clinician=profile,
            status__in=[AppointmentStatus.REQUESTED, AppointmentStatus.ACCEPTED]
        ).select_related('patient__user').order_by('scheduled_date', 'scheduled_time')
        
        past = Appointment.objects.filter(
            clinician=profile
        ).exclude(
            status__in=[AppointmentStatus.REQUESTED, AppointmentStatus.ACCEPTED]
        ).select_related('patient__user').order_by('-scheduled_date', '-scheduled_time')
    else:
        return redirect('dashboard:home')

    context['upcoming_appointments'] = upcoming
    context['past_appointments'] = past

    return render(request, 'appointments/list.html', context)


@login_required
def appointment_detail(request, appointment_id):
    """View details of a specific appointment and allow clinician to accept/decline."""
    appointment = get_object_or_404(Appointment, pk=appointment_id)
    
    # Auth check
    is_patient = request.user.is_patient and appointment.patient == request.user.patient_profile
    is_clinician = request.user.is_clinician and appointment.clinician == request.user.clinician_profile
    
    if not (is_patient or is_clinician):
        messages.error(request, 'You do not have permission to view this appointment.')
        return redirect('dashboard:home')

    if request.method == 'POST' and is_clinician:
        action = request.POST.get('action')
        
        if action == 'accept':
            appointment.status = AppointmentStatus.ACCEPTED
            appointment.save(update_fields=['status'])
            notify_appointment_accepted(appointment.patient.user, appointment)
            messages.success(request, 'Appointment accepted.')
            logger.info(f'Appointment #{appointment.pk} accepted by clinician')
            
        elif action == 'decline':
            reason = request.POST.get('decline_reason', '').strip()
            appointment.status = AppointmentStatus.DECLINED
            appointment.decline_reason = reason
            appointment.save(update_fields=['status', 'decline_reason'])
            notify_appointment_declined(appointment.patient.user, appointment)
            messages.warning(request, 'Appointment declined.')
            logger.info(f'Appointment #{appointment.pk} declined by clinician')
            
        elif action == 'complete':
            notes = request.POST.get('clinician_notes', '').strip()
            appointment.status = AppointmentStatus.COMPLETED
            appointment.clinician_notes = notes
            appointment.save(update_fields=['status', 'clinician_notes'])
            messages.success(request, 'Appointment marked as completed.')
            
        return redirect('appointments:detail', appointment_id=appointment.pk)

    return render(request, 'appointments/detail.html', {
        'appointment': appointment,
        'is_patient': is_patient,
        'is_clinician': is_clinician,
    })

@login_required
def manage_availability(request):
    """View for clinicians to manage their availability slots."""
    if not request.user.is_clinician:
        messages.error(request, 'Only clinicians can manage availability.')
        return redirect('dashboard:home')
        
    clinician = request.user.clinician_profile
    
    from .forms import AvailabilitySlotForm
    
    if request.method == 'POST':
        form = AvailabilitySlotForm(request.POST)
        if form.is_valid():
            slot = form.save(commit=False)
            slot.clinician = clinician
            try:
                slot.save()
                messages.success(request, 'Availability slot added successfully.')
                return redirect('appointments:manage_availability')
            except Exception as e:
                messages.error(request, f'Failed to add slot: {e}')
    else:
        form = AvailabilitySlotForm()
        
    # Get all active slots, ordered by day and time
    slots = AvailabilitySlot.objects.filter(
        clinician=clinician, 
        is_active=True
    ).order_by('day_of_week', 'start_time')
    
    return render(request, 'appointments/manage_availability.html', {
        'form': form,
        'slots': slots,
    })

@login_required
@require_POST
def delete_availability(request, slot_id):
    """Delete an availability slot."""
    if not request.user.is_clinician:
        return redirect('dashboard:home')
        
    slot = get_object_or_404(AvailabilitySlot, id=slot_id, clinician=request.user.clinician_profile)
    slot.delete()
    messages.success(request, 'Availability slot removed.')
    return redirect('appointments:manage_availability')
