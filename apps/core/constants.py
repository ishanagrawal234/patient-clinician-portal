"""
Centralized constants for the PCP project.
All enums, choices, and configuration values live here to avoid magic strings.
"""

from django.db import models


# ---------------------------------------------------------------------------
# User Roles
# ---------------------------------------------------------------------------

class UserRole(models.TextChoices):
    """Roles available in the system."""
    PATIENT = 'PATIENT', 'Patient'
    CLINICIAN = 'CLINICIAN', 'Clinician'
    ADMIN = 'ADMIN', 'Admin'


# ---------------------------------------------------------------------------
# Clinician Verification Statuses
# ---------------------------------------------------------------------------

class VerificationStatus(models.TextChoices):
    """Status of clinician account verification."""
    PENDING = 'PENDING', 'Pending'
    UNDER_REVIEW = 'UNDER_REVIEW', 'Under Review'
    APPROVED = 'APPROVED', 'Approved'
    REJECTED = 'REJECTED', 'Rejected'
    SUSPENDED = 'SUSPENDED', 'Suspended'


# ---------------------------------------------------------------------------
# Verification Document Types
# ---------------------------------------------------------------------------

class DocumentType(models.TextChoices):
    """Types of verification documents a clinician can upload."""
    HOSPITAL_ID = 'HOSPITAL_ID', 'Hospital ID Card'
    MEDICAL_LICENSE = 'MEDICAL_LICENSE', 'Medical License'
    DEGREE_CERTIFICATE = 'DEGREE_CERTIFICATE', 'Degree Certificate'
    GOVERNMENT_ID = 'GOVERNMENT_ID', 'Government ID'
    OTHER = 'OTHER', 'Other'


# ---------------------------------------------------------------------------
# Query / Chat Statuses
# ---------------------------------------------------------------------------

class QueryStatus(models.TextChoices):
    """Status of a patient's chat query."""
    PENDING = 'PENDING', 'Pending Verification'
    ASSIGNED = 'ASSIGNED', 'Assigned to Clinician'
    VERIFIED = 'VERIFIED', 'Verified'
    CORRECTED = 'CORRECTED', 'Corrected'
    ESCALATED = 'ESCALATED', 'Escalated'
    REJECTED = 'REJECTED', 'Rejected'


# ---------------------------------------------------------------------------
# Urgency Levels
# ---------------------------------------------------------------------------

class UrgencyLevel(models.TextChoices):
    """Urgency classification for patient queries."""
    LOW = 'LOW', '🟢 Low'
    MEDIUM = 'MEDIUM', '🟡 Medium'
    HIGH = 'HIGH', '🟠 High'
    CRITICAL = 'CRITICAL', '🔴 Critical'


# ---------------------------------------------------------------------------
# Appointment Statuses
# ---------------------------------------------------------------------------

class AppointmentStatus(models.TextChoices):
    """Status of an appointment."""
    REQUESTED = 'REQUESTED', 'Requested'
    ACCEPTED = 'ACCEPTED', 'Accepted'
    DECLINED = 'DECLINED', 'Declined'
    COMPLETED = 'COMPLETED', 'Completed'
    CANCELLED = 'CANCELLED', 'Cancelled'
    NO_SHOW = 'NO_SHOW', 'No Show'


# ---------------------------------------------------------------------------
# Notification Types
# ---------------------------------------------------------------------------

class NotificationType(models.TextChoices):
    """Types of notifications sent to users."""
    QUERY_VERIFIED = 'QUERY_VERIFIED', 'Query Verified'
    QUERY_ASSIGNED = 'QUERY_ASSIGNED', 'Query Assigned'
    QUERY_URGENT = 'QUERY_URGENT', 'Urgent Query'
    APPOINTMENT_REQUESTED = 'APPOINTMENT_REQUESTED', 'Appointment Requested'
    APPOINTMENT_ACCEPTED = 'APPOINTMENT_ACCEPTED', 'Appointment Accepted'
    APPOINTMENT_DECLINED = 'APPOINTMENT_DECLINED', 'Appointment Declined'
    APPOINTMENT_CANCELLED = 'APPOINTMENT_CANCELLED', 'Appointment Cancelled'
    ACCOUNT_APPROVED = 'ACCOUNT_APPROVED', 'Account Approved'
    ACCOUNT_REJECTED = 'ACCOUNT_REJECTED', 'Account Rejected'
    GENERAL = 'GENERAL', 'General'


# ---------------------------------------------------------------------------
# Days of the Week
# ---------------------------------------------------------------------------

class DayOfWeek(models.IntegerChoices):
    """Days of the week for availability slots."""
    MONDAY = 0, 'Monday'
    TUESDAY = 1, 'Tuesday'
    WEDNESDAY = 2, 'Wednesday'
    THURSDAY = 3, 'Thursday'
    FRIDAY = 4, 'Friday'
    SATURDAY = 5, 'Saturday'
    SUNDAY = 6, 'Sunday'


# ---------------------------------------------------------------------------
# Gender Choices
# ---------------------------------------------------------------------------

class Gender(models.TextChoices):
    """Gender options for patient profiles."""
    MALE = 'MALE', 'Male'
    FEMALE = 'FEMALE', 'Female'
    OTHER = 'OTHER', 'Other'
    PREFER_NOT_TO_SAY = 'PREFER_NOT_TO_SAY', 'Prefer not to say'


# ---------------------------------------------------------------------------
# Appointment Duration Options (minutes)
# ---------------------------------------------------------------------------

APPOINTMENT_DURATION_CHOICES = [
    (15, '15 minutes'),
    (30, '30 minutes'),
    (45, '45 minutes'),
    (60, '1 hour'),
]

DEFAULT_APPOINTMENT_DURATION = 30  # minutes


# ---------------------------------------------------------------------------
# Load Balancing Weights
# ---------------------------------------------------------------------------

ROUTING_WEIGHT_LOAD = 0.4
ROUTING_WEIGHT_AVAILABILITY = 0.35
ROUTING_WEIGHT_SPECIALTY = 0.25
