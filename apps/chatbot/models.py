"""
Models for the chatbot: ChatSession and Query.
"""

from django.db import models

from apps.core.constants import QueryStatus, UrgencyLevel
from apps.core.mixins import TimestampMixin


class ChatSession(TimestampMixin):
    """
    A chat session between a patient and the chatbot.
    Groups multiple queries together in one conversation.
    """
    patient = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='chat_sessions',
        limit_choices_to={'role': 'PATIENT'},
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Chat Session'
        verbose_name_plural = 'Chat Sessions'
        ordering = ['-created_at']

    def __str__(self):
        return f'Session #{self.pk} — {self.patient.get_full_name()}'


class Query(TimestampMixin):
    """
    A single question-response pair within a chat session.
    Tracks the full lifecycle: question → bot response → clinician verification.
    """
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='queries',
    )
    # Patient's question
    question = models.TextField()
    was_voice_input = models.BooleanField(
        default=False,
        help_text='Whether the question was submitted via voice input.',
    )

    # Bot response
    bot_response = models.TextField(
        blank=True,
        help_text='AI-generated response (unverified).',
    )

    # Clinician verification
    verified_response = models.TextField(
        blank=True,
        help_text='Clinician-verified or corrected response.',
    )
    status = models.CharField(
        max_length=20,
        choices=QueryStatus.choices,
        default=QueryStatus.PENDING,
    )

    # Urgency & routing
    urgency_level = models.CharField(
        max_length=20,
        choices=UrgencyLevel.choices,
        default=UrgencyLevel.LOW,
    )
    detected_specialty = models.ForeignKey(
        'clinicians.Specialty',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text='Specialty detected from the query for routing.',
    )
    assigned_clinician = models.ForeignKey(
        'accounts.ClinicianProfile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_queries',
    )

    # Timestamps for tracking
    assigned_at = models.DateTimeField(null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_queries',
    )

    class Meta:
        verbose_name = 'Query'
        verbose_name_plural = 'Queries'
        ordering = ['-created_at']

    def __str__(self):
        return f'Q#{self.pk}: {self.question[:50]}...'

    @property
    def is_verified(self):
        return self.status in [QueryStatus.VERIFIED, QueryStatus.CORRECTED]

    @property
    def display_response(self):
        """Return the verified response if available, otherwise the bot response."""
        if self.verified_response:
            return self.verified_response
        return self.bot_response
