"""
Forms for user registration, login, and profile management.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from apps.core.constants import DocumentType, Gender, UserRole
from .models import User, PatientProfile, ClinicianProfile, VerificationDocument


# ---------------------------------------------------------------------------
# Authentication Forms
# ---------------------------------------------------------------------------

class LoginForm(AuthenticationForm):
    """Custom login form with styled widgets."""
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter your email',
            'autofocus': True,
            'id': 'login-email',
        }),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter your password',
            'id': 'login-password',
        }),
    )


# ---------------------------------------------------------------------------
# Registration Forms
# ---------------------------------------------------------------------------

class PatientRegistrationForm(UserCreationForm):
    """Registration form for patients."""
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'First name',
            'id': 'reg-first-name',
        }),
    )
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Last name',
            'id': 'reg-last-name',
        }),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'Email address',
            'id': 'reg-email',
        }),
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Phone number (optional)',
            'id': 'reg-phone',
        }),
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Create a password',
            'id': 'reg-password1',
        }),
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Confirm your password',
            'id': 'reg-password2',
        }),
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = UserRole.PATIENT
        if commit:
            user.save()
        return user


class ClinicianRegistrationForm(UserCreationForm):
    """
    Registration form for clinicians.
    Includes professional info fields. Document upload is handled separately.
    """
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'First name',
            'id': 'reg-first-name',
        }),
    )
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Last name',
            'id': 'reg-last-name',
        }),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'Email address',
            'id': 'reg-email',
        }),
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Phone number',
            'id': 'reg-phone',
        }),
    )
    license_number = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Medical license number',
            'id': 'reg-license',
        }),
    )
    experience_years = forms.IntegerField(
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-input',
            'placeholder': 'Years of experience',
            'id': 'reg-experience',
        }),
    )
    bio = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input form-textarea',
            'placeholder': 'Brief professional bio',
            'rows': 3,
            'id': 'reg-bio',
        }),
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Create a password',
            'id': 'reg-password1',
        }),
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Confirm your password',
            'id': 'reg-password2',
        }),
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = UserRole.CLINICIAN
        if commit:
            user.save()
            # Update the auto-created clinician profile with extra fields
            profile = user.clinician_profile
            profile.license_number = self.cleaned_data['license_number']
            profile.experience_years = self.cleaned_data['experience_years']
            profile.bio = self.cleaned_data.get('bio', '')
            profile.save()
        return user


class VerificationDocumentForm(forms.ModelForm):
    """Form for uploading a verification document."""
    class Meta:
        model = VerificationDocument
        fields = ['document_type', 'file', 'description']
        widgets = {
            'document_type': forms.Select(attrs={
                'class': 'form-input',
                'id': 'doc-type',
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-input',
                'id': 'doc-file',
                'accept': '.pdf,.jpg,.jpeg,.png,.doc,.docx',
            }),
            'description': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Brief description of this document',
                'id': 'doc-description',
            }),
        }


# ---------------------------------------------------------------------------
# Profile Edit Forms
# ---------------------------------------------------------------------------

class UserProfileForm(forms.ModelForm):
    """Form for editing basic user info (shared by all roles)."""
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input', 'id': 'profile-first-name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input', 'id': 'profile-last-name'}),
            'phone': forms.TextInput(attrs={'class': 'form-input', 'id': 'profile-phone'}),
        }


class PatientProfileForm(forms.ModelForm):
    """Form for editing patient-specific profile info."""
    class Meta:
        model = PatientProfile
        fields = [
            'date_of_birth', 'gender', 'blood_group',
            'medical_history', 'allergies',
            'emergency_contact_name', 'emergency_contact_phone',
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-input', 'type': 'date', 'id': 'profile-dob',
            }),
            'gender': forms.Select(attrs={'class': 'form-input', 'id': 'profile-gender'}),
            'blood_group': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'e.g., A+, B-, O+',
                'id': 'profile-blood-group',
            }),
            'medical_history': forms.Textarea(attrs={
                'class': 'form-input form-textarea', 'rows': 3,
                'id': 'profile-medical-history',
            }),
            'allergies': forms.Textarea(attrs={
                'class': 'form-input form-textarea', 'rows': 2,
                'id': 'profile-allergies',
            }),
            'emergency_contact_name': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Emergency contact name',
                'id': 'profile-emergency-name',
            }),
            'emergency_contact_phone': forms.TextInput(attrs={
                'class': 'form-input', 'placeholder': 'Emergency contact phone',
                'id': 'profile-emergency-phone',
            }),
        }


class ClinicianProfileForm(forms.ModelForm):
    """Form for editing clinician-specific profile info."""
    class Meta:
        model = ClinicianProfile
        fields = ['license_number', 'experience_years', 'bio', 'profile_image']
        widgets = {
            'license_number': forms.TextInput(attrs={
                'class': 'form-input', 'id': 'profile-license',
            }),
            'experience_years': forms.NumberInput(attrs={
                'class': 'form-input', 'id': 'profile-experience',
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-input form-textarea', 'rows': 4,
                'id': 'profile-bio',
            }),
            'profile_image': forms.FileInput(attrs={
                'class': 'form-input', 'id': 'profile-image',
                'accept': 'image/*',
            }),
        }
