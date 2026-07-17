"""Django admin configuration for appointments app."""

from django.contrib import admin
from .models import AvailabilitySlot, BlockedDate, Appointment


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ('clinician', 'day_of_week', 'start_time', 'end_time', 'is_active')
    list_filter = ('day_of_week', 'is_active')
    search_fields = ('clinician__user__email',)


@admin.register(BlockedDate)
class BlockedDateAdmin(admin.ModelAdmin):
    list_display = ('clinician', 'date', 'reason')
    list_filter = ('date',)
    search_fields = ('clinician__user__email',)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'patient', 'clinician', 'scheduled_date',
        'scheduled_time', 'status', 'created_at',
    )
    list_filter = ('status', 'scheduled_date')
    search_fields = (
        'patient__user__email', 'clinician__user__email',
    )
