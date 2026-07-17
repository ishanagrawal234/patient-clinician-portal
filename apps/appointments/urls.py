"""
URL configuration for the appointments app.
"""

from django.urls import path
from . import views

app_name = 'appointments'

urlpatterns = [
    path('', views.appointment_list, name='list'),
    path('clinicians/', views.clinician_list, name='clinician_list'),
    path('book/<int:clinician_id>/', views.book_appointment, name='book'),
    path('<int:appointment_id>/', views.appointment_detail, name='detail'),
    path('manage-availability/', views.manage_availability, name='manage_availability'),
    path('manage-availability/delete/<int:slot_id>/', views.delete_availability, name='delete_availability'),
]
