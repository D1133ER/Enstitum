"""
Signals for main_app models.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import UserManager
from django.contrib.auth.signals import user_logged_out
from django.utils import timezone

from main_app.models import CustomUser, Admin, Staff, Student


@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    """Create associated profile when a new CustomUser is created."""
    if created:
        if instance.user_type == '1':
            Admin.objects.get_or_create(admin=instance)
        elif instance.user_type == '2':
            Staff.objects.get_or_create(admin=instance)
        elif instance.user_type == '3':
            Student.objects.get_or_create(admin=instance)


@receiver(post_save, sender=CustomUser)
def save_user_profile(sender, instance, **kwargs):
    """Save associated profile when CustomUser is saved."""
    if instance.user_type == '1':
        if hasattr(instance, 'admin'):
            instance.admin.save()
    elif instance.user_type == '2':
        if hasattr(instance, 'staff'):
            instance.staff.save()
    elif instance.user_type == '3':
        if hasattr(instance, 'student'):
            instance.student.save()


@receiver(user_logged_out)
def rotate_fcm_on_logout(sender, user, request, **kwargs):
    """Rotate FCM token on logout."""
    if user and hasattr(user, 'fcm_token'):
        user.fcm_token = ""
        user.fcm_token_rotated_at = timezone.now()
        user.save(update_fields=['fcm_token', 'fcm_token_rotated_at'])
