"""
Pipeline: the main orchestrator that ties together retrieval, generation,
classification, and routing into a single call.

This is the primary interface used by the chat views.
"""

import logging
from datetime import timezone

from django.utils import timezone as dj_timezone

from apps.chatbot.models import ChatSession, Query
from apps.chatbot.rag.retriever import retrieve, is_index_ready
from apps.chatbot.rag.generator import generate_response
from apps.chatbot.rag.classifier import classify_urgency, detect_specialty
from apps.clinicians.models import Specialty

logger = logging.getLogger(__name__)


class PipelineResult:
    """Container for the full pipeline output."""

    def __init__(self):
        self.bot_response = ''
        self.urgency_level = 'LOW'
        self.detected_specialty_name = None
        self.detected_specialty = None  # Specialty model instance
        self.retrieved_chunks = []
        self.error = None

    @property
    def is_success(self):
        return self.error is None


def process_question(question, session, was_voice_input=False):
    """
    Full RAG pipeline: takes a patient's question and returns a complete
    Query object with bot response, urgency, specialty, and routing.

    Args:
        question: The patient's question text.
        session: The ChatSession instance.
        was_voice_input: Whether the input came from voice.

    Returns:
        Query: The saved Query object with all fields populated.
    """
    result = PipelineResult()

    # Verify the index is ready
    if not is_index_ready():
        logger.error('FAISS index not found. Run: python manage.py ingest_documents')
        result.error = (
            'The medical knowledge base has not been set up yet. '
            'Please contact an administrator.'
        )
        # Still create a Query record so it's not lost
        query = Query.objects.create(
            session=session,
            question=question,
            was_voice_input=was_voice_input,
            bot_response=result.error,
            urgency_level='LOW',
        )
        return query

    try:
        # Step 1: Retrieve similar documents
        logger.info(f'Processing question: "{question[:80]}..."')
        retrieved_chunks = retrieve(question)
        result.retrieved_chunks = retrieved_chunks

        # Step 2: Generate response from context
        if retrieved_chunks:
            bot_response = generate_response(question, retrieved_chunks)
        else:
            bot_response = (
                "I couldn't find relevant medical information for your question. "
                "Please try rephrasing, or consult a healthcare professional "
                "for personalized advice."
            )
        result.bot_response = bot_response

        # Step 3: Classify urgency
        urgency = classify_urgency(question)
        result.urgency_level = urgency

        # Step 4: Detect specialty
        specialty_name = detect_specialty(question)
        result.detected_specialty_name = specialty_name

        # Look up the Specialty object in DB
        specialty_obj = None
        if specialty_name:
            try:
                specialty_obj = Specialty.objects.get(name=specialty_name)
                result.detected_specialty = specialty_obj
            except Specialty.DoesNotExist:
                logger.warning(
                    f'Specialty "{specialty_name}" not found in DB. '
                    f'Run: python manage.py seed_specialties'
                )

    except Exception as e:
        logger.exception(f'Pipeline error: {e}')
        result.error = str(e)
        result.bot_response = (
            "I encountered an issue processing your question. "
            "A clinician will review your query directly. "
            "If this is urgent, please seek immediate medical attention."
        )

    # Step 5: Create and save the Query record
    query = Query.objects.create(
        session=session,
        question=question,
        was_voice_input=was_voice_input,
        bot_response=result.bot_response,
        urgency_level=result.urgency_level,
        detected_specialty=result.detected_specialty,
    )

    # Step 6: Route to a clinician
    try:
        from apps.chatbot.routing import assign_clinician
        assign_clinician(query)
    except Exception as e:
        logger.warning(f'Clinician routing failed: {e}')
        # Query is still saved — it can be manually assigned later

    logger.info(
        f'Query #{query.pk} created: urgency={query.urgency_level}, '
        f'specialty={result.detected_specialty_name}, '
        f'status={query.status}'
    )
    return query
