"""URL configuration for dashboard views."""

from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    path('patient/', views.patient_dashboard, name='patient'),
    path('clinician/', views.clinician_dashboard, name='clinician'),
    path('admin/', views.admin_dashboard, name='admin'),
]
