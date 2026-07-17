"""
URL configuration for the accounts app.
"""

from django.urls import path

from .views.auth_views import (
    CustomLoginView,
    register_choice,
    register_patient,
    register_clinician,
    logout_view,
    verification_pending,
)
from .views.profile_views import profile_view, profile_edit
from .views.admin_views import pending_clinicians, verify_clinician

app_name = 'accounts'

urlpatterns = [
    # Authentication
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_choice, name='register_choice'),
    path('register/patient/', register_patient, name='register_patient'),
    path('register/clinician/', register_clinician, name='register_clinician'),
    path('verification-pending/', verification_pending, name='verification_pending'),

    # Profile
    path('profile/', profile_view, name='profile'),
    path('profile/edit/', profile_edit, name='profile_edit'),

    # Admin — Clinician Verification
    path('admin/pending-clinicians/', pending_clinicians, name='pending_clinicians'),
    path('admin/verify-clinician/<int:clinician_id>/', verify_clinician, name='verify_clinician'),
]
