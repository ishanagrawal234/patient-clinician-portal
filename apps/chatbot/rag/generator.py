"""
Response generator: uses Groq API (llama3-8b-8192) to generate a natural-language
answer from the retrieved context chunks.
"""

import logging
from django.conf import settings
from groq import Groq

logger = logging.getLogger(__name__)

# Initialize Groq client
_client = None

def _get_client():
    global _client
    if _client is None:
        _client = Groq(api_key=settings.GROQ_API_KEY)
    return _client

def generate_response(question, retrieved_chunks):
    """
    Generate a response to the patient's question using retrieved context.
    """
    client = _get_client()

    # Build the context from retrieved chunks
    context_parts = []
    for i, chunk in enumerate(retrieved_chunks, 1):
        context_parts.append(
            f"Medical Reference {i}:\n"
            f"Q: {chunk['question']}\n"
            f"A: {chunk['answer']}"
        )
    context = '\n\n'.join(context_parts)

    system_prompt = (
        "You are a helpful, empathetic, and professional medical information assistant. "
        "CRITICAL INSTRUCTION: You must ONLY answer questions related to health, medicine, wellness, or biology. "
        "If the user's question is NOT related to these topics, you must politely refuse to answer by stating: "
        "'I am a medical assistant and can only answer health-related questions.' Do not provide any other information or acknowledge the non-medical topic.\n\n"
        "If the question IS medical, base your answer on the following medical references. "
        "Keep your response concise—no more than 2 or 3 brief paragraphs. "
        "If the references don't fully cover the question, say so honestly. "
        "Always recommend consulting a doctor for serious concerns.\n\n"
        f"Medical References:\n{context}"
    )

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            temperature=0.5,
            max_tokens=settings.CHATBOT_MAX_RESPONSE_LENGTH,
        )
        response = completion.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Error generating response from Groq: {e}")
        response = (
            "I found some relevant medical information but couldn't generate "
            "a clear response right now. Please consult a healthcare professional for "
            "accurate advice."
        )

    logger.debug(f'Generated response ({len(response)} chars) for: "{question[:60]}..."')
    return response


def generate_urgency_classification(question):
    """
    Use the LLM as a fallback urgency classifier when keyword detection
    is inconclusive.
    """
    client = _get_client()

    system_prompt = (
        "Classify the urgency of this medical question into exactly one "
        "category: LOW, MEDIUM, HIGH, or CRITICAL. Return ONLY the category word.\n\n"
        "LOW: General health questions, wellness inquiries, minor symptoms\n"
        "MEDIUM: Persistent symptoms, recurring issues, non-emergency concerns\n"
        "HIGH: Significant pain, worsening symptoms, potential complications\n"
        "CRITICAL: Life-threatening symptoms, severe pain, emergency situations"
    )

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Question: {question}"}
            ],
            temperature=0.1,
            max_tokens=10,
        )
        result = completion.choices[0].message.content.strip().upper()
    except Exception as e:
        logger.error(f"Error classifying urgency via Groq: {e}")
        return 'MEDIUM'

    valid_levels = {'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'}
    for level in valid_levels:
        if level in result:
            return level

    logger.warning(f'Could not parse urgency from model output: "{result}", defaulting to MEDIUM')
    return 'MEDIUM'
