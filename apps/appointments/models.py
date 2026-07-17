"""
Models for appointments: AvailabilitySlot, BlockedDate, Appointment.
"""

from django.db import models

from apps.core.constants import (
    AppointmentStatus,
    DayOfWeek,
    DEFAULT_APPOINTMENT_DURATION,
)
from apps.core.mixins import TimestampMixin


class AvailabilitySlot(TimestampMixin):
    """
    Recurring weekly availability slots for a clinician.
    e.g., Monday 9:00 - 13:00, Wednesday 14:00 - 17:00.
    """
    clinician = models.ForeignKey(
        'accounts.ClinicianProfile',
        on_delete=models.CASCADE,
        related_name='availability_slots',
    )
    day_of_week = models.IntegerField(choices=DayOfWeek.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Availability Slot'
        verbose_name_plural = 'Availability Slots'
        ordering = ['day_of_week', 'start_time']
        unique_together = ['clinician', 'day_of_week', 'start_time']

    def __str__(self):
        day_name = DayOfWeek(self.day_of_week).label
        return (
            f'{self.clinician.display_name} — {day_name} '
            f'{self.start_time.strftime("%H:%M")}-{self.end_time.strftime("%H:%M")}'
        )


class BlockedDate(TimestampMixin):
    """
    Specific dates when a clinician is unavailable (holidays, leave, etc.).
    Overrides regular availability slots for that date.
    """
    clinician = models.ForeignKey(
        'accounts.ClinicianProfile',
        on_delete=models.CASCADE,
        related_name='blocked_dates',
    )
    date = models.DateField()
    reason = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = 'Blocked Date'
        verbose_name_plural = 'Blocked Dates'
        ordering = ['date']
        unique_together = ['clinician', 'date']

    def __str__(self):
        return f'{self.clinician.display_name} — {self.date} (blocked)'


class Appointment(TimestampMixin):
    """
    An appointment booking between a patient and clinician.
    In-person at the hospital. Booking and confirmation happens on the portal.
    """
    patient = models.ForeignKey(
        'accounts.PatientProfile',
        on_delete=models.CASCADE,
        related_name='appointments',
    )
    clinician = models.ForeignKey(
        'accounts.ClinicianProfile',
        on_delete=models.CASCADE,
        related_name='appointments',
    )
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    duration_minutes = models.PositiveIntegerField(
        default=DEFAULT_APPOINTMENT_DURATION,
    )
    status = models.CharField(
        max_length=20,
        choices=AppointmentStatus.choices,
        default=AppointmentStatus.REQUESTED,
    )
    patient_notes = models.TextField(
        blank=True,
        help_text='Notes from the patient about the visit reason.',
    )
    clinician_notes = models.TextField(
        blank=True,
        help_text='Notes from the clinician (post-visit).',
    )
    decline_reason = models.TextField(
        blank=True,
        help_text='Reason for declining (if declined).',
    )

    class Meta:
        verbose_name = 'Appointment'
        verbose_name_plural = 'Appointments'
        ordering = ['-scheduled_date', '-scheduled_time']

    def __str__(self):
        return (
            f'Appointment: {self.patient} with {self.clinician} '
            f'on {self.scheduled_date} at {self.scheduled_time}'
        )
