"""
Shared utility functions for the PCP project.
"""

import logging

logger = logging.getLogger(__name__)


def truncate_text(text, max_length=100):
    """Truncate text to max_length, adding ellipsis if needed."""
    if not text:
        return ''
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + '...'
