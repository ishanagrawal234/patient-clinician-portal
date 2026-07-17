"""
Dashboard views — role-based landing pages after login.
"""

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from apps.core.constants import UserRole, QueryStatus, AppointmentStatus


@login_required
def dashboard_home(request):
    """Redirect to the appropriate dashboard based on user role."""
    if request.user.is_patient:
        return redirect('dashboard:patient')
    elif request.user.is_clinician:
        return redirect('dashboard:clinician')
    elif request.user.is_admin_user:
        return redirect('dashboard:admin')
    return render(request, 'dashboard/home.html')


@login_required
def patient_dashboard(request):
    """Patient dashboard — overview of queries, appointments, notifications."""
    user = request.user
    profile = user.patient_profile

    # Recent queries
    from apps.chatbot.models import Query, ChatSession
    recent_sessions = ChatSession.objects.filter(patient=user).order_by('-created_at')[:5]
    recent_queries = Query.objects.filter(
        session__patient=user
    ).order_by('-created_at')[:5]
    pending_count = Query.objects.filter(
        session__patient=user,
        status__in=[QueryStatus.PENDING, QueryStatus.ASSIGNED],
    ).count()
    verified_count = Query.objects.filter(
        session__patient=user,
        status__in=[QueryStatus.VERIFIED, QueryStatus.CORRECTED],
    ).count()

    # Upcoming appointments
    from apps.appointments.models import Appointment
    upcoming_appointments = Appointment.objects.filter(
        patient=profile,
        status__in=[AppointmentStatus.REQUESTED, AppointmentStatus.ACCEPTED],
    ).order_by('scheduled_date', 'scheduled_time')[:5]

    return render(request, 'dashboard/patient.html', {
        'profile': profile,
        'recent_queries': recent_queries,
        'pending_count': pending_count,
        'verified_count': verified_count,
        'upcoming_appointments': upcoming_appointments,
    })


@login_required
def clinician_dashboard(request):
    """Clinician dashboard — verification queue, appointments, stats."""
    user = request.user
    profile = user.clinician_profile

    # Verification queue stats
    from apps.chatbot.models import Query
    pending_queries = Query.objects.filter(
        assigned_clinician=profile,
        status__in=[QueryStatus.PENDING, QueryStatus.ASSIGNED],
    ).order_by(
        # Critical first, then by date
        '-urgency_level', 'created_at',
    )[:10]
    pending_count = pending_queries.count()

    # Appointment requests
    from apps.appointments.models import Appointment
    pending_appointments = Appointment.objects.filter(
        clinician=profile,
        status=AppointmentStatus.REQUESTED,
    ).order_by('scheduled_date')[:5]

    upcoming_appointments = Appointment.objects.filter(
        clinician=profile,
        status=AppointmentStatus.ACCEPTED,
    ).order_by('scheduled_date', 'scheduled_time')[:5]

    return render(request, 'dashboard/clinician.html', {
        'profile': profile,
        'pending_queries': pending_queries,
        'pending_query_count': pending_count,
        'pending_appointments': pending_appointments,
        'upcoming_appointments': upcoming_appointments,
    })


@login_required
def admin_dashboard(request):
    """Admin dashboard — system overview and pending actions."""
    from apps.accounts.models import User, ClinicianProfile
    from apps.core.constants import VerificationStatus
    from apps.chatbot.models import Query

    # System stats
    total_patients = User.objects.filter(role=UserRole.PATIENT).count()
    total_clinicians = User.objects.filter(role=UserRole.CLINICIAN).count()
    pending_verifications = ClinicianProfile.objects.filter(
        verification_status__in=[
            VerificationStatus.PENDING,
            VerificationStatus.UNDER_REVIEW,
        ]
    ).count()
    total_queries = Query.objects.count()
    pending_queries = Query.objects.filter(
        status__in=[QueryStatus.PENDING, QueryStatus.ASSIGNED]
    ).count()

    return render(request, 'dashboard/admin.html', {
        'total_patients': total_patients,
        'total_clinicians': total_clinicians,
        'pending_verifications': pending_verifications,
        'total_queries': total_queries,
        'pending_queries': pending_queries,
    })
