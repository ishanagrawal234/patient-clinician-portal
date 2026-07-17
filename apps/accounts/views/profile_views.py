"""
Profile views: view and edit user profiles.
"""

import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from apps.core.constants import UserRole
from ..forms import UserProfileForm, PatientProfileForm, ClinicianProfileForm

logger = logging.getLogger(__name__)


@login_required
def profile_view(request):
    """View current user's profile."""
    user = request.user
    context = {'user': user}

    if user.is_patient:
        context['profile'] = user.patient_profile
    elif user.is_clinician:
        context['profile'] = user.clinician_profile

    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit(request):
    """Edit current user's profile."""
    user = request.user

    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, instance=user)

        # Get the role-specific profile form
        if user.is_patient:
            profile_form = PatientProfileForm(
                request.POST, instance=user.patient_profile
            )
        elif user.is_clinician:
            profile_form = ClinicianProfileForm(
                request.POST, request.FILES, instance=user.clinician_profile
            )
        else:
            profile_form = None

        forms_valid = user_form.is_valid()
        if profile_form:
            forms_valid = forms_valid and profile_form.is_valid()

        if forms_valid:
            user_form.save()
            if profile_form:
                profile_form.save()
            messages.success(request, 'Profile updated successfully.')
            logger.info(f'Profile updated: {user.email}')
            return redirect('accounts:profile')
    else:
        user_form = UserProfileForm(instance=user)
        if user.is_patient:
            profile_form = PatientProfileForm(instance=user.patient_profile)
        elif user.is_clinician:
            profile_form = ClinicianProfileForm(instance=user.clinician_profile)
        else:
            profile_form = None

    return render(request, 'accounts/profile_edit.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })
