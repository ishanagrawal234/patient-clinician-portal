"""
Management command to ingest the MedQuAD dataset and build the FAISS index.

Usage:
    python manage.py ingest_documents

This downloads the MedQuAD dataset from HuggingFace, generates embeddings
using all-MiniLM-L6-v2, and saves a FAISS index to chatbot_data/.
Run this once during initial setup.
"""

import time

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Download MedQuAD dataset, generate embeddings, and build FAISS index.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force re-ingestion even if index already exists.',
        )

    def handle(self, *args, **options):
        from apps.chatbot.rag.retriever import is_index_ready
        from apps.chatbot.rag.ingestion import run_ingestion

        if is_index_ready() and not options['force']:
            self.stdout.write(self.style.WARNING(
                'FAISS index already exists. Use --force to re-ingest.'
            ))
            return

        self.stdout.write(self.style.HTTP_INFO(
            '🚀 Starting document ingestion...\n'
            'This will:\n'
            '  1. Download MedQuAD dataset from HuggingFace\n'
            '  2. Generate embeddings with all-MiniLM-L6-v2\n'
            '  3. Build and save FAISS index\n'
            '\nThis may take a few minutes on first run.\n'
        ))

        start = time.time()

        try:
            count = run_ingestion()
            elapsed = time.time() - start
            self.stdout.write(self.style.SUCCESS(
                f'\n✅ Ingestion complete!\n'
                f'   Documents indexed: {count}\n'
                f'   Time taken: {elapsed:.1f}s\n'
                f'   Index location: chatbot_data/\n'
            ))
        except Exception as e:
            self.stdout.write(self.style.ERROR(
                f'\n❌ Ingestion failed: {e}\n'
                f'   Make sure you have installed the ML dependencies:\n'
                f'   pip install -r requirements.txt\n'
            ))
            raise
