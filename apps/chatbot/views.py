"""
Chatbot views: patient chat interface and clinician verification queue.

Patient views:
    - chat_view: Main chat page (create/resume session)
    - send_message: AJAX endpoint to send a message and get bot response
    - chat_history: View past chat sessions

Clinician views:
    - verification_queue: List of queries assigned to this clinician
    - verify_query: Review and verify/correct a specific query
"""

import json
import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone as dj_timezone
from django.views.decorators.http import require_POST

from apps.accounts.decorators import clinician_required
from apps.core.constants import QueryStatus, UrgencyLevel
from apps.notifications.services import notify_query_verified
from .models import ChatSession, Query

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Patient Chat Views
# ---------------------------------------------------------------------------

@login_required
def chat_view(request):
    """
    Main chat page. Creates a new session or resumes the most recent active one.
    """
    if not request.user.is_patient:
        messages.error(request, 'Only patients can access the chat.')
        return redirect('dashboard:home')

    # Get or create an active session
    session = ChatSession.objects.filter(
        patient=request.user,
        is_active=True,
    ).first()

    if not session:
        session = ChatSession.objects.create(patient=request.user)

    # Load existing queries for this session
    queries = session.queries.all().order_by('created_at')

    return render(request, 'chatbot/chat.html', {
        'session': session,
        'queries': queries,
    })


from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
@login_required
@require_POST
def send_message(request):
    """
    AJAX endpoint: process a patient's question through the RAG pipeline.

    Expects JSON body: { "question": "...", "session_id": N, "voice": bool }
    Returns JSON: { "status": "ok", "query": { ... } }
    """
    if not request.user.is_patient:
        return JsonResponse({'status': 'error', 'message': 'Unauthorized'}, status=403)

    try:
        data = json.loads(request.body)
        question = data.get('question', '').strip()
        session_id = data.get('session_id')
        was_voice = data.get('voice', False)
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

    if not question:
        return JsonResponse({'status': 'error', 'message': 'Question cannot be empty'}, status=400)

    # Get session
    try:
        session = ChatSession.objects.get(pk=session_id, patient=request.user)
    except ChatSession.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Session not found'}, status=404)

    # Process through the RAG pipeline
    from apps.chatbot.rag.pipeline import process_question
    query = process_question(question, session, was_voice_input=was_voice)

    # Return the result
    return JsonResponse({
        'status': 'ok',
        'query': {
            'id': query.pk,
            'question': query.question,
            'bot_response': query.bot_response,
            'urgency_level': query.urgency_level,
            'urgency_display': query.get_urgency_level_display(),
            'status': query.status,
            'status_display': query.get_status_display(),
            'specialty': query.detected_specialty.name if query.detected_specialty else None,
            'created_at': query.created_at.isoformat(),
        },
    })


@login_required
def new_session(request):
    """Start a new chat session (close the current one)."""
    if not request.user.is_patient:
        return redirect('dashboard:home')

    # Deactivate current sessions
    ChatSession.objects.filter(
        patient=request.user,
        is_active=True,
    ).update(is_active=False)

    # Create new
    ChatSession.objects.create(patient=request.user)
    return redirect('chatbot:chat')


@login_required
def chat_history(request):
    """View past chat sessions."""
    if not request.user.is_patient:
        return redirect('dashboard:home')

    sessions = ChatSession.objects.filter(
        patient=request.user,
    ).prefetch_related('queries').order_by('-created_at')

    return render(request, 'chatbot/history.html', {
        'sessions': sessions,
    })


@login_required
def query_detail(request, query_id):
    """View a specific query and its verified response."""
    query = get_object_or_404(Query, pk=query_id)

    # Check authorization
    if request.user.is_patient and query.session.patient != request.user:
        messages.error(request, 'You do not have access to this query.')
        return redirect('dashboard:home')

    return render(request, 'chatbot/query_detail.html', {
        'query': query,
    })


# ---------------------------------------------------------------------------
# Clinician Verification Views
# ---------------------------------------------------------------------------

@clinician_required
def verification_queue(request):
    """
    Clinician's verification queue: list of queries assigned to them.
    Sorted by urgency (critical first) then by creation date (oldest first).
    """
    profile = request.user.clinician_profile

    qs = Query.objects.filter(
        assigned_clinician=profile
    ).select_related(
        'session__patient', 'detected_specialty',
    )

    status_filter = request.GET.get('status')
    if status_filter:
        qs = qs.filter(status=status_filter)
    else:
        # Default view: show pending and assigned
        qs = qs.filter(status__in=[QueryStatus.ASSIGNED, QueryStatus.PENDING])

    queries = qs.order_by(
        # Custom ordering: CRITICAL > HIGH > MEDIUM > LOW
        '-urgency_level',
        'created_at',
    )

    return render(request, 'chatbot/verification_queue.html', {
        'queries': queries,
    })


@clinician_required
def verify_query(request, query_id):
    """
    Review a specific query and verify or correct the AI response.
    """
    profile = request.user.clinician_profile
    query = get_object_or_404(
        Query,
        pk=query_id,
        assigned_clinician=profile,
    )

    if request.method == 'POST':
        action = request.POST.get('action')
        corrected_response = request.POST.get('verified_response', '').strip()

        if action == 'verify':
            # Approve the AI response as-is
            query.verified_response = query.bot_response
            query.status = QueryStatus.VERIFIED
            query.verified_at = dj_timezone.now()
            query.verified_by = request.user
            query.save(update_fields=[
                'verified_response', 'status', 'verified_at', 'verified_by',
            ])
            messages.success(request, 'Response verified successfully.')
            logger.info(f'Query #{query.pk} verified by {request.user.email}')

        elif action == 'correct':
            if not corrected_response:
                messages.error(request, 'Please provide a corrected response.')
                return render(request, 'chatbot/verify_query.html', {'query': query})

            query.verified_response = corrected_response
            query.status = QueryStatus.CORRECTED
            query.verified_at = dj_timezone.now()
            query.verified_by = request.user
            query.save(update_fields=[
                'verified_response', 'status', 'verified_at', 'verified_by',
            ])
            messages.success(request, 'Response corrected and saved.')
            logger.info(f'Query #{query.pk} corrected by {request.user.email}')

        elif action == 'escalate':
            query.status = QueryStatus.ESCALATED
            query.save(update_fields=['status'])
            messages.warning(request, 'Query has been escalated.')
            logger.info(f'Query #{query.pk} escalated by {request.user.email}')

        # Decrement clinician load
        if action in ('verify', 'correct'):
            profile.current_load = max(0, profile.current_load - 1)
            profile.save(update_fields=['current_load'])
            # Notify patient
            try:
                notify_query_verified(query.session.patient, query)
            except Exception as e:
                logger.warning(f'Failed to notify patient: {e}')

        return redirect('chatbot:verification_queue')

    return render(request, 'chatbot/verify_query.html', {
        'query': query,
    })
