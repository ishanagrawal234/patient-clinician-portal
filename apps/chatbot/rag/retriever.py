"""
Retriever: load the FAISS index and perform semantic search.

Given a patient's question, embeds it and finds the top-K most similar
QA pairs from the knowledge base.
"""

import json
import logging

import faiss
import numpy as np
from django.conf import settings
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

# Module-level singletons — loaded once, reused across requests.
_embedding_model = None
_faiss_index = None
_metadata = None


def _load_embedding_model():
    """Load the sentence-transformer model (cached after first call)."""
    global _embedding_model
    if _embedding_model is None:
        logger.info(f'Loading embedding model: {settings.CHATBOT_EMBEDDING_MODEL}')
        _embedding_model = SentenceTransformer(settings.CHATBOT_EMBEDDING_MODEL)
        # Use GPU if available, otherwise CPU
        logger.info(f'Embedding model loaded on: {_embedding_model.device}')
    return _embedding_model


def _load_faiss_index():
    """Load the FAISS index from disk (cached after first call)."""
    global _faiss_index
    if _faiss_index is None:
        index_path = str(settings.CHATBOT_INDEX_PATH)
        logger.info(f'Loading FAISS index from: {index_path}')
        _faiss_index = faiss.read_index(index_path)
        logger.info(f'FAISS index loaded: {_faiss_index.ntotal} vectors')
    return _faiss_index


def _load_metadata():
    """Load the chunk metadata (questions + answers) from disk."""
    global _metadata
    if _metadata is None:
        metadata_path = str(settings.CHATBOT_METADATA_PATH)
        logger.info(f'Loading metadata from: {metadata_path}')
        with open(metadata_path, 'r', encoding='utf-8') as f:
            _metadata = json.load(f)
        logger.info(f'Metadata loaded: {len(_metadata)} entries')
    return _metadata


def retrieve(question, top_k=None):
    """
    Retrieve the top-K most similar QA pairs for a given question.

    Args:
        question: The patient's question text.
        top_k: Number of results to return (default: settings.CHATBOT_TOP_K).

    Returns:
        List of dicts, each containing:
            - 'question': Original question from dataset
            - 'answer': Original answer from dataset
            - 'score': Similarity score (higher = more similar)
    """
    if top_k is None:
        top_k = settings.CHATBOT_TOP_K

    model = _load_embedding_model()
    index = _load_faiss_index()
    metadata = _load_metadata()

    # Embed the query
    query_embedding = model.encode(
        [question],
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype(np.float32)

    # Search
    scores, indices = index.search(query_embedding, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(metadata):
            continue
        entry = metadata[idx]
        results.append({
            'question': entry['question'],
            'answer': entry['answer'],
            'score': float(score),
        })

    logger.debug(
        f'Retrieved {len(results)} results for: "{question[:80]}..." '
        f'(top score: {results[0]["score"]:.4f})'
        if results else f'No results for: "{question[:80]}..."'
    )
    return results


def is_index_ready():
    """Check whether the FAISS index and metadata files exist on disk."""
    import os
    index_exists = os.path.exists(str(settings.CHATBOT_INDEX_PATH))
    metadata_exists = os.path.exists(str(settings.CHATBOT_METADATA_PATH))
    return index_exists and metadata_exists


def reload_index():
    """Force-reload the index and metadata (e.g., after re-ingestion)."""
    global _faiss_index, _metadata
    _faiss_index = None
    _metadata = None
    _load_faiss_index()
    _load_metadata()
    logger.info('Index and metadata reloaded.')
