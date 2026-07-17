# Patient Clinical Portal (PCP)

A full-stack Django web application designed to connect patients and clinicians. The platform features an AI-assisted medical chatbot using a local Retrieval-Augmented Generation (RAG) pipeline to provide rapid, context-aware answers to medical queries, backed by a "human-in-the-loop" clinician verification system.

## Features

- **Role-Based Authentication**: Secure login and registration for three distinct roles: Patients, Clinicians, and Administrators.
- **AI-Powered Medical Chatbot**: A local RAG pipeline built with PyTorch, FAISS, and Hugging Face Transformers that performs semantic search across clinical guidelines to generate accurate answers to patient questions.
- **Human-in-the-loop Verification**: AI-generated responses are routed to qualified clinicians based on current load, specialty match, and availability for review and approval before being sent to the patient.
- **Dynamic Appointment Scheduling**: Patients can book in-person appointments with clinicians based on weekly recurring availability slots set by the clinicians.
- **Real-Time Notifications**: System-wide notifications alerting users of new messages, appointment requests, approvals, and AI query verifications.
- **Modern UI**: A responsive, custom-built frontend utilizing CSS Grid and Flexbox for a clean, accessible user experience without relying on heavy external styling libraries.

## Tech Stack

- **Backend**: Python, Django
- **Database**: SQLite (default for development)
- **Machine Learning / AI**: PyTorch, Hugging Face Transformers, FAISS (Facebook AI Similarity Search), Sentence-Transformers
- **Frontend**: HTML5, Vanilla CSS3 (Custom Design Tokens), Vanilla JavaScript

## Project Structure

```text
PCP/
├── apps/                   # Django applications
│   ├── accounts/           # User authentication and profile management
│   ├── appointments/       # Booking and availability management
│   ├── chatbot/            # RAG pipeline, chat interface, and verification queue
│   ├── core/               # Shared constants, mixins, and utilities
│   ├── dashboard/          # Role-specific dashboard views
│   └── notifications/      # Real-time alert system
├── chatbot_data/           # Local FAISS vector index and metadata for the RAG pipeline
├── config/                 # Main Django project configuration settings
├── media/                  # User-uploaded files (profile images, verification docs)
├── static/                 # CSS, JavaScript, and static assets
├── templates/              # HTML templates
└── manage.py               # Django management script
```

## Setup & Installation

1. **Clone the repository** and navigate to the project root.
2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Run database migrations**:
   ```bash
   python manage.py migrate
   ```
5. **Start the development server**:
   You can use the provided Windows batch script:
   ```bash
   .\run_server.bat
   ```
   Or run it manually:
   ```bash
   python manage.py runserver
   ```
6. **Access the portal**: Open your web browser and navigate to `http://127.0.0.1:8000/`.
