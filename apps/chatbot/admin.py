"""Django admin configuration for chatbot app."""

from django.contrib import admin
from .models import ChatSession, Query


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('patient__email', 'patient__first_name')


@admin.register(Query)
class QueryAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'session', 'status', 'urgency_level',
        'assigned_clinician', 'was_voice_input', 'created_at',
    )
    list_filter = ('status', 'urgency_level', 'was_voice_input')
    search_fields = ('question', 'bot_response')
    readonly_fields = ('created_at', 'assigned_at', 'verified_at')
