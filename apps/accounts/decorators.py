"""
Custom decorators for role-based access control.
Use these instead of repeating role checks in every view.
"""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import redirect

from apps.core.constants import UserRole, VerificationStatus


def role_required(allowed_roles):
    """
    Decorator that restricts view access to users with specific roles.
    Usage: @role_required([UserRole.PATIENT])
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden(
                'You do not have permission to access this page.'
            )
        return wrapper
    return decorator


def patient_required(view_func):
    """Restrict view to patient users only."""
    return role_required([UserRole.PATIENT])(view_func)


def clinician_required(view_func):
    """
    Restrict view to clinician users only.
    Also checks that the clinician's account is verified (approved).
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != UserRole.CLINICIAN:
            return HttpResponseForbidden(
                'You do not have permission to access this page.'
            )
        # Check verification status
        profile = getattr(request.user, 'clinician_profile', None)
        if profile and profile.verification_status != VerificationStatus.APPROVED:
            return redirect('accounts:verification_pending')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Restrict view to admin users only."""
    return role_required([UserRole.ADMIN])(view_func)
