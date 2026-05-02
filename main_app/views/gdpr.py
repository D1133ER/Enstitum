"""
GDPR compliance views for data export, deletion, and privacy consent.
"""

from typing import Any, Dict, List, Optional
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import reverse
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View

from main_app.models import CustomUser, Student, Staff, Admin, StudentResult, Attendance, AttendanceReport


@method_decorator(login_required, name='dispatch')
class ExportUserDataView(View):
    """Export all user data in JSON format (GDPR Article 20 - Data Portability)."""

    def get(self, request: Any, *args: Any, **kwargs: Any) -> HttpResponse:
        user = request.user
        data: Dict[str, Any] = {
            'user_info': {
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'user_type': user.user_type,
                'gender': user.gender,
                'address': user.address,
                'date_joined': str(user.date_joined),
                'privacy_consent': user.privacy_consent,
            },
            'profile': None,
            'results': [],
            'attendance': [],
        }

        # Get profile based on user_type
        if user.user_type == '1' and hasattr(user, 'admin'):
            data['profile'] = {'type': 'HOD'}
        elif user.user_type == '2' and hasattr(user, 'staff'):
            staff = user.staff
            data['profile'] = {
                'type': 'Staff',
                'course': staff.course.name if staff.course else None,
            }
        elif user.user_type == '3' and hasattr(user, 'student'):
            student = user.student
            data['profile'] = {
                'type': 'Student',
                'course': student.course.name if student.course else None,
                'session': str(student.session) if student.session else None,
            }
            # Get results
            results = StudentResult.objects.filter(student=student)
            data['results'] = [
                {
                    'subject': r.subject.name,
                    'test': r.test,
                    'exam': r.exam,
                    'total': r.test + r.exam,
                }
                for r in results
            ]
            # Get attendance
            attendance_reports = AttendanceReport.objects.filter(
                student=student
            ).select_related('attendance__subject')
            data['attendance'] = [
                {
                    'subject': ar.attendance.subject.name,
                    'date': str(ar.attendance.date),
                    'status': ar.status,
                }
                for ar in attendance_reports
            ]

        return JsonResponse(data, json_dumps_params={'indent': 2})


@method_decorator(login_required, name='dispatch')
class DeleteUserDataView(View):
    """Delete user data (GDPR Article 17 - Right to Erasure)."""

    def get(self, request: Any, *args: Any, **kwargs: Any) -> HttpResponse:
        return render(request, 'main_app/gdpr/delete_data_confirm.html')

    def post(self, request: Any, *args: Any, **kwargs: Any) -> HttpResponse:
        user = request.user
        # Anonymize instead of delete to preserve referential integrity
        user.first_name = "Deleted"
        user.last_name = "User"
        user.email = f"deleted_{user.id}@deleted.com"
        user.address = ""
        user.profile_pic = None
        user.fcm_token = ""
        user.privacy_consent = False
        user.is_active = False
        user.deleted_at = timezone.now()
        user.save()

        # Anonymize profile data
        if user.user_type == '3' and hasattr(user, 'student'):
            student = user.student
            StudentResult.objects.filter(student=student).delete()
            AttendanceReport.objects.filter(student=student).delete()

        messages.success(request, "Your data has been deleted/anonymized.")
        return redirect(reverse('login_page'))


@method_decorator(login_required, name='dispatch')
class PrivacyConsentView(View):
    """Update privacy consent status."""

    def post(self, request: Any, *args: Any, **kwargs: Any) -> HttpResponse:
        consent = request.POST.get('consent') == 'on'
        request.user.privacy_consent = consent
        request.user.save(update_fields=['privacy_consent'])
        return JsonResponse({'success': True, 'consent': consent})
