"""
Authentication views: login, logout, registration.
"""

import logging

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from apps.core.constants import UserRole
from ..forms import (
    LoginForm,
    PatientRegistrationForm,
    ClinicianRegistrationForm,
    VerificationDocumentForm,
)

logger = logging.getLogger(__name__)


class CustomLoginView(LoginView):
    """Custom login view with styled form and role-based redirect."""
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return '/dashboard/'

    def form_invalid(self, form):
        messages.error(self.request, 'Invalid email or password. Please try again.')
        return super().form_invalid(form)


def register_choice(request):
    """Page where users choose to register as Patient or Clinician."""
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    return render(request, 'accounts/register_choice.html')


def register_patient(request):
    """Patient registration view."""
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your patient account has been created.')
            logger.info(f'New patient registered: {user.email}')
            return redirect('dashboard:home')
    else:
        form = PatientRegistrationForm()

    return render(request, 'accounts/register_patient.html', {'form': form})


def register_clinician(request):
    """
    Clinician registration view.
    Handles both the registration form and document upload.
    After registration, the clinician's account is in PENDING state.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    if request.method == 'POST':
        form = ClinicianRegistrationForm(request.POST)
        doc_form = VerificationDocumentForm(request.POST, request.FILES)

        if form.is_valid() and doc_form.is_valid():
            user = form.save()
            # Save the verification document
            document = doc_form.save(commit=False)
            document.clinician = user.clinician_profile
            document.save()
            # Don't auto-login — account needs verification
            messages.info(
                request,
                'Your account has been created and is pending verification. '
                'You will be notified once your documents are reviewed.'
            )
            logger.info(f'New clinician registered (pending): {user.email}')
            return redirect('accounts:login')
    else:
        form = ClinicianRegistrationForm()
        doc_form = VerificationDocumentForm()

    return render(request, 'accounts/register_clinician.html', {
        'form': form,
        'doc_form': doc_form,
    })


def logout_view(request):
    """Log out the user and redirect to login."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


def verification_pending(request):
    """Page shown to clinicians whose accounts are not yet verified."""
    return render(request, 'accounts/verification_pending.html')
