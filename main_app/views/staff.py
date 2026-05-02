import json
from typing import Any
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.db import IntegrityError
from django.db.models import Count

from django.core.files.storage import FileSystemStorage
from main_app.models import (
    Attendance, AttendanceReport, CustomUser, FeedbackStaff,
    LeaveReportStaff, NotificationStaff, Session, Staff,
    Student, StudentResult, Subject
)
from main_app.forms import (
    LeaveReportStaffForm, FeedbackStaffForm, StaffEditForm
)
from main_app.services.result_service import ResultService
from main_app.services.attendance_service import AttendanceService
from main_app.services.staff_service import StaffService


def staff_home(request: Any) -> HttpResponse:
    staff = get_object_or_404(Staff, admin=request.user)
    total_students = Student.objects.filter(course=staff.course).select_related('admin', 'course', 'session').count()
    total_leave = LeaveReportStaff.objects.filter(staff=staff).count()

    subjects = Subject.objects.filter(staff=staff).annotate(
        attendance_count=Count('attendance')
    ).select_related('course')
    total_subject = subjects.count()
    total_attendance = sum(s.attendance_count for s in subjects)  # type: ignore

    subject_list = [s.name for s in subjects]
    attendance_list = [s.attendance_count for s in subjects]  # type: ignore

    context = {
        'page_title': f'Staff Panel - {staff.admin.last_name} ({staff.course})',
        'total_students': total_students,
        'total_attendance': total_attendance,
        'total_leave': total_leave,
        'total_subject': total_subject,
        'subject_list': json.dumps(subject_list),
        'attendance_list': json.dumps(attendance_list)
    }
    return render(request, 'staff_template/home_content.html', context)


def staff_add_result(request: Any) -> HttpResponse:
    staff = get_object_or_404(Staff, admin=request.user)
    subjects = Subject.objects.filter(staff=staff)
    sessions = Session.objects.all()
    context = {
        'page_title': 'Result Upload',
        'subjects': subjects,
        'sessions': sessions
    }
    if request.method == 'POST':
        try:
            student_id = request.POST.get('student_list')
            subject_id = request.POST.get('subject')
            test = float(request.POST.get('test', 0))
            exam = float(request.POST.get('exam', 0))
            
            result = ResultService.update_result(student_id, subject_id, test, exam)
            messages.success(request, "Result saved successfully")
        except ValueError as e:
            messages.warning(request, f"Error: {str(e)}")
        except Exception as e:
            messages.warning(request, "Error Occurred While Processing Form")
    return render(request, "staff_template/staff_add_result.html", context)


@csrf_exempt
def fetch_student_result(request: Any) -> HttpResponse:
    try:
        subject_id = request.POST.get('subject')
        student_id = request.POST.get('student')

        result = StudentResult.objects.filter(
            student_id=student_id,
            subject_id=subject_id
        ).select_related('student__admin', 'subject').first()

        if result:
            result_data = {
                "exam": result.exam,
                "test": result.test
            }
            return JsonResponse(json.dumps(result_data), content_type='application/json', safe=False)
        return JsonResponse({"error": "No result found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


@csrf_exempt
def save_attendance(request: Any) -> HttpResponse:
    student_data = request.POST.get('student_ids')
    date = request.POST.get('date')
    subject_id = request.POST.get('subject')
    session_id = request.POST.get('session')
    
    if student_data is None:
        return HttpResponse("False")
    
    students = json.loads(student_data)
    success = AttendanceService.save_attendance(students, date, subject_id, session_id)
    
    return HttpResponse("OK" if success else "False")


def staff_update_attendance(request: Any) -> HttpResponse:
    staff = get_object_or_404(Staff, admin=request.user)
    subjects = Subject.objects.filter(staff=staff)
    sessions = Session.objects.all()
    context = {
        'subjects': subjects,
        'sessions': sessions,
        'page_title': 'Update Attendance'
    }

    return render(request, 'staff_template/staff_update_attendance.html', context)


@csrf_exempt
def get_student_attendance(request: Any) -> HttpResponse:
    attendance_date_id = request.POST.get('attendance_date_id')
    try:
        student_data = AttendanceService.get_student_attendance_data(attendance_date_id)
        return JsonResponse(json.dumps(student_data), content_type='application/json', safe=False)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


@csrf_exempt
def update_attendance(request: Any) -> HttpResponse:
    student_data = request.POST.get('student_ids')
    date = request.POST.get('date')
    if student_data is None:
        return HttpResponse("False")
    students = json.loads(student_data)
    success = AttendanceService.update_attendance(students, date)
    return HttpResponse("OK" if success else "False")


def staff_apply_leave(request: Any) -> HttpResponse:
    form = LeaveReportStaffForm(request.POST or None)
    staff = get_object_or_404(Staff, admin_id=request.user.id)
    context = {
        'form': form,
        'leave_history': LeaveReportStaff.objects.filter(staff=staff),
        'page_title': 'Apply for Leave'
    }
    if request.method == 'POST':
        if form.is_valid():
            try:
                obj = form.save(commit=False)
                obj.staff = staff
                obj.save()
                messages.success(
                    request, "Application for leave has been submitted for review")
                return redirect(reverse('staff_apply_leave'))
            except Exception:
                messages.error(request, "Could not apply!")
        else:
            messages.error(request, "Form has errors!")
    return render(request, "staff_template/staff_apply_leave.html", context)


def staff_feedback(request: Any) -> HttpResponse:
    form = FeedbackStaffForm(request.POST or None)
    staff = get_object_or_404(Staff, admin_id=request.user.id)
    context = {
        'form': form,
        'feedbacks': FeedbackStaff.objects.filter(staff=staff),
        'page_title': 'Add Feedback'
    }
    if request.method == 'POST':
        if form.is_valid():
            try:
                obj = form.save(commit=False)
                obj.staff = staff
                obj.save()
                messages.success(request, "Feedback submitted for review")
                return redirect(reverse('staff_feedback'))
            except Exception:
                messages.error(request, "Could not Submit!")
        else:
            messages.error(request, "Form has errors!")
    return render(request, "staff_template/staff_feedback.html", context)


def staff_view_profile(request: Any) -> HttpResponse:
    staff = get_object_or_404(Staff, admin=request.user)
    form = StaffEditForm(request.POST or None, request.FILES or None, instance=staff)
    context = {'form': form, 'page_title': 'View/Update Profile'}
    if request.method == 'POST':
        try:
            if form.is_valid():
                StaffService.update_staff_profile(
                    staff=staff,
                    first_name=form.cleaned_data.get('first_name'),
                    last_name=form.cleaned_data.get('last_name'),
                    address=form.cleaned_data.get('address'),
                    gender=form.cleaned_data.get('gender'),
                    password=form.cleaned_data.get('password') or None,
                    profile_pic=request.FILES.get('profile_pic') or None
                )
                messages.success(request, "Profile Updated!")
                return redirect(reverse('staff_view_profile'))
            else:
                messages.error(request, "Invalid Data Provided")
                return render(request, "staff_template/staff_view_profile.html", context)
        except Exception as e:
            messages.error(
                request, "Error Occured While Updating Profile " + str(e))
            return render(request, "staff_template/staff_view_profile.html", context)

    return render(request, "staff_template/staff_view_profile.html", context)


@csrf_exempt
def staff_fcmtoken(request: Any) -> HttpResponse:
    token = request.POST.get('token')
    try:
        staff_user = get_object_or_404(CustomUser, id=request.user.id)
        staff_user.fcm_token = str(token)
        staff_user.save()
        return HttpResponse("True")
    except Exception:
        return HttpResponse("False")


def staff_view_notification(request: Any) -> HttpResponse:
    staff = get_object_or_404(Staff, admin=request.user)
    notifications = NotificationStaff.objects.filter(staff=staff)
    context = {
        'notifications': notifications,
        'page_title': "View Notifications"
    }
    return render(request, "staff_template/staff_view_notification.html", context)


