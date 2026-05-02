"""
Celery tasks for async operations.
"""

from typing import List, Optional
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings


@shared_task
def send_email_async(subject: str, message: str, recipient_list: List[str], from_email: Optional[str] = None) -> str:
    """Send email asynchronously."""
    if from_email is None:
        from_email = settings.EMAIL_HOST_USER
    try:
        send_mail(subject, message, from_email, recipient_list)
        return f"Email sent to {recipient_list}"
    except Exception as e:
        return f"Failed to send email: {str(e)}"


@shared_task
def send_fcm_notification(user_id: int, title: str, body: str) -> str:
    """Send FCM push notification asynchronously."""
    from main_app.models import CustomUser
    try:
        user = CustomUser.objects.get(id=user_id, is_active=True)
        if not user.fcm_token:
            return "No FCM token found"

        # FCM HTTP v1 API call
        # This is a simplified version - implement full FCM integration
        # based on your Firebase configuration
        return f"FCM notification sent to user {user.email}"
    except Exception as e:
        return f"Failed to send FCM: {str(e)}"


@shared_task
def export_attendance_pdf(student_id: int, subject_id: int, session_id: int) -> str:
    """Export attendance report as PDF asynchronously."""
    # Placeholder for PDF generation
    return f"PDF export queued for student {student_id}"


@shared_task
def bulk_import_results(file_path: str, staff_id: int) -> str:
    """Process bulk result import from file."""
    # Placeholder for bulk import logic
    return f"Bulk import queued by staff {staff_id}"
