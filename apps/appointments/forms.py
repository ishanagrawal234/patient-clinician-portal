"""
Forms for the appointments app.
"""

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone as dj_timezone
from datetime import datetime, date, time, timedelta

from apps.core.constants import DayOfWeek, APPOINTMENT_DURATION_CHOICES
from .models import Appointment, AvailabilitySlot, BlockedDate


class AppointmentBookingForm(forms.ModelForm):
    """Form for a patient to book an appointment with a clinician."""
    
    scheduled_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-input',
            'type': 'date',
            'min': date.today().isoformat(),
        })
    )
    scheduled_time = forms.TimeField(
        widget=forms.TimeInput(attrs={
            'class': 'form-input',
            'type': 'time',
        })
    )
    patient_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input form-textarea',
            'rows': 3,
            'placeholder': 'Briefly describe your symptoms or reason for visit...',
        })
    )

    class Meta:
        model = Appointment
        fields = ['scheduled_date', 'scheduled_time', 'patient_notes']

    def __init__(self, *args, clinician=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.clinician = clinician
        if self.clinician:
            # Optionally restrict the date picker max date (e.g., 2 months ahead)
            max_date = date.today() + timedelta(days=60)
            self.fields['scheduled_date'].widget.attrs['max'] = max_date.isoformat()

    def clean(self):
        cleaned_data = super().clean()
        sched_date = cleaned_data.get('scheduled_date')
        sched_time = cleaned_data.get('scheduled_time')

        if not sched_date or not sched_time:
            return cleaned_data
            
        # 1. Past Date/Time check
        now = dj_timezone.now()
        if sched_date < now.date() or (sched_date == now.date() and sched_time < now.time()):
            raise ValidationError("You cannot book an appointment in the past.")

        if not self.clinician:
            return cleaned_data

        # 2. Blocked Date Check
        is_blocked = BlockedDate.objects.filter(
            clinician=self.clinician,
            date=sched_date
        ).exists()
        if is_blocked:
            raise ValidationError("The clinician is unavailable on this date.")

        # 3. Availability Slot Check
        day_of_week = sched_date.weekday()
        # Find if the time falls within any active slot for that day
        slots = AvailabilitySlot.objects.filter(
            clinician=self.clinician,
            day_of_week=day_of_week,
            is_active=True
        )
        
        slot_matched = False
        for slot in slots:
            if slot.start_time <= sched_time and slot.end_time >= sched_time:
                slot_matched = True
                break
                
        if not slot_matched:
            raise ValidationError("The clinician does not have available hours at this time.")

        # 4. Conflict Check
        # Ensure clinician doesn't have an accepted/requested appointment at the exact time
        from apps.core.constants import AppointmentStatus
        conflict = Appointment.objects.filter(
            clinician=self.clinician,
            scheduled_date=sched_date,
            scheduled_time=sched_time,
            status__in=[AppointmentStatus.REQUESTED, AppointmentStatus.ACCEPTED]
        ).exists()

        if conflict:
            raise ValidationError("This time slot is already booked. Please select another time.")

        return cleaned_data


class AvailabilitySlotForm(forms.ModelForm):
    """Form for clinicians to add availability slots."""
    class Meta:
        model = AvailabilitySlot
        fields = ['day_of_week', 'start_time', 'end_time']
        widgets = {
            'day_of_week': forms.Select(attrs={'class': 'form-input'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-input', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-input', 'type': 'time'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_time')
        end = cleaned_data.get('end_time')

        if start and end and start >= end:
            raise ValidationError("End time must be after start time.")
        return cleaned_data
