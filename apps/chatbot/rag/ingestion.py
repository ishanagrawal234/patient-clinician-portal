"""
Document ingestion: download MedQuAD, chunk QA pairs, embed with
all-MiniLM-L6-v2, and build + save a FAISS index.

Usage:
    python manage.py ingest_documents
"""

import json
import logging
import os

import faiss
import numpy as np
from django.conf import settings
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


def load_medquad_dataset():
    """
    Download and return the MedQuAD dataset from HuggingFace.
    Returns a list of dicts with 'question' and 'answer' keys.
    """
    from datasets import load_dataset

    logger.info(f'Loading dataset: {settings.CHATBOT_DATASET_NAME}')
    dataset = load_dataset(settings.CHATBOT_DATASET_NAME, split='train')

    documents = []
    skipped = 0
    for row in dataset:
        question = (row.get('Question') or row.get('question') or '').strip()
        answer = (row.get('Answer') or row.get('answer') or '').strip()
        if question and answer:
            documents.append({
                'question': question,
                'answer': answer,
            })
        else:
            skipped += 1

    logger.info(
        f'Loaded {len(documents)} QA pairs '
        f'(skipped {skipped} incomplete records)'
    )
    return documents


def chunk_documents(documents):
    """
    Convert QA pairs into chunks suitable for embedding.
    Each chunk combines the question and answer so that semantic search
    can match on both the question phrasing and the answer content.

    Returns a list of dicts with 'text' (for embedding) and 'metadata'.
    """
    chunks = []
    for i, doc in enumerate(documents):
        # Combine Q+A for richer embedding — the answer text helps with
        # semantic similarity when the patient's phrasing differs from
        # the original question.
        combined_text = f"Question: {doc['question']}\nAnswer: {doc['answer']}"
        chunks.append({
            'id': i,
            'text': combined_text,
            'question': doc['question'],
            'answer': doc['answer'],
        })
    logger.info(f'Created {len(chunks)} chunks from QA pairs')
    return chunks


def build_faiss_index(chunks, embedding_model):
    """
    Embed all chunks and build a FAISS index for similarity search.

    Args:
        chunks: List of dicts with 'text' key.
        embedding_model: SentenceTransformer model instance.

    Returns:
        (faiss.Index, np.ndarray of embeddings)
    """
    texts = [chunk['text'] for chunk in chunks]

    logger.info(f'Embedding {len(texts)} chunks (this may take a few minutes)...')
    embeddings = embedding_model.encode(
        texts,
        show_progress_bar=True,
        batch_size=64,
        convert_to_numpy=True,
        normalize_embeddings=True,  # L2 normalize for cosine similarity
    )

    # Build FAISS index with inner product (equivalent to cosine similarity
    # when vectors are normalized)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings.astype(np.float32))

    logger.info(
        f'FAISS index built: {index.ntotal} vectors, '
        f'{dimension} dimensions'
    )
    return index, embeddings


def save_index_and_metadata(index, chunks):
    """
    Save the FAISS index and chunk metadata to disk.
    """
    data_dir = settings.CHATBOT_DATA_DIR
    os.makedirs(data_dir, exist_ok=True)

    # Save FAISS index
    index_path = str(settings.CHATBOT_INDEX_PATH)
    faiss.write_index(index, index_path)
    logger.info(f'FAISS index saved to: {index_path}')

    # Save metadata (questions + answers) as JSON
    metadata = []
    for chunk in chunks:
        metadata.append({
            'id': chunk['id'],
            'question': chunk['question'],
            'answer': chunk['answer'],
        })

    metadata_path = str(settings.CHATBOT_METADATA_PATH)
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    logger.info(f'Metadata saved to: {metadata_path} ({len(metadata)} entries)')


def run_ingestion():
    """
    Full ingestion pipeline:
    1. Download MedQuAD dataset
    2. Chunk QA pairs
    3. Load embedding model
    4. Build FAISS index
    5. Save index + metadata to disk

    Returns the number of documents ingested.
    """
    # Step 1: Load dataset
    documents = load_medquad_dataset()

    # Step 2: Chunk
    chunks = chunk_documents(documents)

    # Step 3: Load embedding model
    logger.info(f'Loading embedding model: {settings.CHATBOT_EMBEDDING_MODEL}')
    embedding_model = SentenceTransformer(settings.CHATBOT_EMBEDDING_MODEL)

    # Step 4: Build index
    index, _ = build_faiss_index(chunks, embedding_model)

    # Step 5: Save
    save_index_and_metadata(index, chunks)

    logger.info(f'Ingestion complete! {len(chunks)} documents indexed.')
    return len(chunks)
