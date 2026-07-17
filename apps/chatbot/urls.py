"""URL configuration for the chatbot app."""

from django.urls import path

from . import views

app_name = 'chatbot'

urlpatterns = [
    # Patient chat
    path('', views.chat_view, name='chat'),
    path('send/', views.send_message, name='send_message'),
    path('new-session/', views.new_session, name='new_session'),
    path('history/', views.chat_history, name='history'),
    path('query/<int:query_id>/', views.query_detail, name='query_detail'),

    # Clinician verification
    path('verify/', views.verification_queue, name='verification_queue'),
    path('verify/<int:query_id>/', views.verify_query, name='verify_query'),
]
