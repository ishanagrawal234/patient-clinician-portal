"""
RAG (Retrieval-Augmented Generation) pipeline for the PCP chatbot.

Submodules:
    ingestion  — Download dataset, embed, build FAISS index
    retriever  — Semantic search over the FAISS index
    generator  — Response generation via flan-t5-base
    classifier — Urgency detection + specialty mapping
    pipeline   — Orchestrator tying everything together
"""
