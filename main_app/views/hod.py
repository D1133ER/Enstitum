import json
import os
from typing import Any
import requests
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpResponse, JsonResponse
from django.shortcuts import (get_object_or_404, redirect, render)
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import UpdateView
from django.views.decorators.cache import cache_page

from django.db.models import Count, Q
from main_app.forms import (
    AdminForm, CourseForm, SessionForm, StaffForm, StudentForm, SubjectForm
)
from main_app.models import (
    Admin, Attendance, AttendanceReport, Course, CustomUser,
    FeedbackStaff, FeedbackStudent, LeaveReportStaff,
    LeaveReportStudent, NotificationStaff, NotificationStudent,
    Session, Staff, Student, Subject
)
from main_app.services.staff_service import StaffService
from main_app.services.student_service import StudentService
from main_app.services.college_service import CollegeService


@cache_page(60 * 15)  # Cache for 15 minutes
def admin_home(request: Any) -> HttpResponse:
    total_staff = Staff.objects.select_related('admin', 'course').count()
    total_students = Student.objects.select_related('admin', 'course', 'session').count()
    total_course = Course.objects.count()

    subjects = Subject.objects.annotate(attendance_count=Count('attendance')).select_related('staff', 'course')
    total_subject = subjects.count()

    subject_list = [s.name[:7] for s in subjects]
    attendance_list = [s.attendance_count for s in subjects]  # type: ignore

    # Total Subjects and students in Each Course
    course_stats = Course.objects.annotate(
        subject_count=Count('subject', distinct=True),
        student_count=Count('student', distinct=True)
    )

    course_name_list = [c.name for c in course_stats]
    student_count_list_in_course = [c.student_count for c in course_stats]  # type: ignore

    # Student counts in subjects (via course)
    subject_stats = Subject.objects.annotate(
        student_count=Count('course__student')
    ).select_related('course')

    student_count_list_in_subject = [s.student_count for s in subject_stats]  # type: ignore

    context = {
        'page_title': "Administrative Dashboard",
        'total_students': total_students,
        'total_staff': total_staff,
        'total_course': total_course,
        'total_subject': total_subject,
        "course_name_list": json.dumps(course_name_list),
        "student_count_list_in_subject": json.dumps(student_count_list_in_subject),
        "student_count_list_in_course": json.dumps(student_count_list_in_course),
        "attendance_list": json.dumps(attendance_list),
        "subject_list": json.dumps(subject_list),
    }
    return render(request, 'hod_template/home_content.html', context)


def add_staff(request: Any) -> HttpResponse:
    form = StaffForm(request.POST or None, request.FILES or None)
    context = {'form': form, 'page_title': 'Add Staff'}
    if request.method == 'POST':
        if form.is_valid():
            try:
                StaffService.add_staff(
                    email=str(form.cleaned_data.get('email')),
                    password=form.cleaned_data.get('password'),
                    first_name=form.cleaned_data.get('first_name'),
                    last_name=form.cleaned_data.get('last_name'),
                    address=form.cleaned_data.get('address'),
                    gender=form.cleaned_data.get('gender'),
                    course=form.cleaned_data.get('course'),
                    profile_pic=request.FILES.get('profile_pic')
                )
                messages.success(request, "Successfully Added")
                return redirect(reverse('add_staff'))

            except Exception as e:
                messages.error(request, "Could Not Add " + str(e))
        else:
            messages.error(request, "Please fulfil all requirements")

    return render(request, 'hod_template/add_staff_template.html', context)


def add_student(request: Any) -> HttpResponse:
    student_form = StudentForm(request.POST or None, request.FILES or None)
    context = {'form': student_form, 'page_title': 'Add Student'}
    if request.method == 'POST':
        if student_form.is_valid():
            try:
                StudentService.add_student(
                    email=str(student_form.cleaned_data.get('email')),
                    password=student_form.cleaned_data.get('password'),
                    first_name=student_form.cleaned_data.get('first_name'),
                    last_name=student_form.cleaned_data.get('last_name'),
                    address=student_form.cleaned_data.get('address'),
                    gender=student_form.cleaned_data.get('gender'),
                    course=student_form.cleaned_data.get('course'),
                    session=student_form.cleaned_data.get('session'),
                    profile_pic=request.FILES.get('profile_pic')
                )
                messages.success(request, "Successfully Added")
                return redirect(reverse('add_student'))
            except Exception as e:
                messages.error(request, "Could Not Add: " + str(e))
        else:
            messages.error(request, "Could Not Add: ")
    return render(request, 'hod_template/add_student_template.html', context)


def add_course(request: Any) -> HttpResponse:
    form = CourseForm(request.POST or None)
    context = {
        'form': form,
        'page_title': 'Add Course'
    }
    if request.method == 'POST':
        if form.is_valid():
            try:
                CollegeService.add_course(name=form.cleaned_data.get('name'))
                messages.success(request, "Successfully Added")
                return redirect(reverse('add_course'))
            except Exception:
                messages.error(request, "Could Not Add")
        else:
            messages.error(request, "Could Not Add")
    return render(request, 'hod_template/add_course_template.html', context)


def add_subject(request: Any) -> HttpResponse:
    form = SubjectForm(request.POST or None)
    context = {
        'form': form,
        'page_title': 'Add Subject'
    }
    if request.method == 'POST':
        if form.is_valid():
            try:
                CollegeService.add_subject(
                    name=form.cleaned_data.get('name'),
                    course=form.cleaned_data.get('course'),
                    staff=form.cleaned_data.get('staff')
                )
                messages.success(request, "Successfully Added")
                return redirect(reverse('add_subject'))

            except Exception:
                messages.error(request, "Could Not Add")
        else:
            messages.error(request, "Fill Form Properly")

    return render(request, 'hod_template/add_subject_template.html', context)


def manage_staff(request: Any) -> HttpResponse:
    allStaff = CustomUser.objects.filter(user_type=2).order_by('id')
    paginator = Paginator(allStaff, 3)
    page_number = request.GET.get('page')
    try:
        page_obj = paginator.get_page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.get_page(1)
    except EmptyPage:
        page_obj = paginator.get_page(paginator.num_pages)
    context = {
        'allStaff': page_obj,
        'nums': page_obj.paginator.num_pages * 'p',
        'page_title': 'Manage Staff'
    }
    return render(request, "hod_template/manage_staff.html", context)


def manage_student(request: Any) -> HttpResponse:
    students = CustomUser.objects.filter(user_type=3).order_by('id')
    paginator = Paginator(students, 5)
    page_number = request.GET.get('page')
    try:
        page_obj = paginator.get_page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.get_page(1)
    except EmptyPage:
        page_obj = paginator.get_page(paginator.num_pages)

    context = {
        'students': page_obj,
        'nums': page_obj.paginator.num_pages * 'p',
        'page_title': 'Manage Students'
    }

    return render(request, "hod_template/manage_student.html", context)


def manage_course(request: Any) -> HttpResponse:
    courses = Course.objects.all()
    context = {
        'courses': courses,
        'page_title': 'Manage Courses'
    }
    return render(request, "hod_template/manage_course.html", context)


def manage_subject(request: Any) -> HttpResponse:
    subjects = Subject.objects.all()
    context = {
        'subjects': subjects,
        'page_title': 'Manage Subjects'
    }
    return render(request, "hod_template/manage_subject.html", context)


def edit_staff(request: Any, staff_id: int) -> HttpResponse:
    staff = get_object_or_404(Staff, id=staff_id)
    form = StaffForm(request.POST or None, instance=staff)
    context = {
        'form': form,
        'staff_id': staff_id,
        'page_title': 'Edit Staff'
    }
    if request.method == 'POST':
        if form.is_valid():
            try:
                StaffService.update_staff_profile(
                    staff=staff,
                    first_name=form.cleaned_data.get('first_name'),
                    last_name=form.cleaned_data.get('last_name'),
                    address=form.cleaned_data.get('address'),
                    gender=form.cleaned_data.get('gender'),
                    password=form.cleaned_data.get('password') or None,
                    profile_pic=request.FILES.get('profile_pic') or None
                )
                # Update email and course separately as they are not in the generic update_staff_profile yet
                user = staff.admin
                user.email = str(form.cleaned_data.get('email'))
                user.save()
                staff.course = form.cleaned_data.get('course')
                staff.save()
                
                messages.success(request, "Successfully Updated")
                return redirect(reverse('edit_staff', args=[staff_id]))
            except Exception as e:
                messages.error(request, "Could Not Update " + str(e))
        else:
            messages.error(request, "Please fill form properly")

    return render(request, "hod_template/edit_staff_template.html", context)


def edit_student(request: Any, student_id: int) -> HttpResponse:
    student = get_object_or_404(Student, id=student_id)
    form = StudentForm(request.POST or None, instance=student)
    context = {
        'form': form,
        'student_id': student_id,
        'page_title': 'Edit Student'
    }
    if request.method == 'POST':
        if form.is_valid():
            try:
                StudentService.update_student_profile(
                    student=student,
                    first_name=form.cleaned_data.get('first_name'),
                    last_name=form.cleaned_data.get('last_name'),
                    address=form.cleaned_data.get('address'),
                    gender=form.cleaned_data.get('gender'),
                    password=form.cleaned_data.get('password') or None,
                    profile_pic=request.FILES.get('profile_pic') or None
                )
                # Update email, course, and session separately
                user = student.admin
                user.email = form.cleaned_data.get('email')
                user.save()
                student.course = form.cleaned_data.get('course')
                student.session = form.cleaned_data.get('session')
                student.save()
                
                messages.success(request, "Successfully Updated")
                return redirect(reverse('edit_student', args=[student_id]))
            except Exception as e:
                messages.error(request, "Could Not Update " + str(e))
        else:
            messages.error(request, "Please Fill Form Properly!")

    return render(request, "hod_template/edit_student_template.html", context)


def edit_course(request: Any, course_id: int) -> HttpResponse:
    instance = get_object_or_404(Course, id=course_id)
    form = CourseForm(request.POST or None, instance=instance)
    context = {
        'form': form,
        'course_id': course_id,
        'page_title': 'Edit Course'
    }
    if request.method == 'POST':
        if form.is_valid():
            try:
                CollegeService.update_course(
                    course_id=course_id,
                    name=form.cleaned_data.get('name')
                )
                messages.success(request, "Successfully Updated")
            except Exception:
                messages.error(request, "Could Not Update")
        else:
            messages.error(request, "Could Not Update")

    return render(request, 'hod_template/edit_course_template.html', context)


def edit_subject(request: Any, subject_id: int) -> HttpResponse:
    instance = get_object_or_404(Subject, id=subject_id)
    form = SubjectForm(request.POST or None, instance=instance)
    context = {
        'form': form,
        'subject_id': subject_id,
        'page_title': 'Edit Subject'
    }
    if request.method == 'POST':
        if form.is_valid():
            try:
                CollegeService.update_subject(
                    subject_id=subject_id,
                    name=form.cleaned_data.get('name'),
                    course=form.cleaned_data.get('course'),
                    staff=form.cleaned_data.get('staff')
                )
                messages.success(request, "Successfully Updated")
                return redirect(reverse('edit_subject', args=[subject_id]))
            except Exception:
                messages.error(request, "Could Not Update")
        else:
            messages.error(request, "Fill Form Properly")
    return render(request, 'hod_template/edit_subject_template.html', context)


def add_session(request: Any) -> HttpResponse:
    form = SessionForm(request.POST or None)
    context = {'form': form, 'page_title': 'Add Session'}
    if request.method == 'POST':
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Session Created")
                return redirect(reverse('add_session'))
            except Exception as e:
                messages.error(request, 'Could Not Add ' + str(e))
        else:
            messages.error(request, 'Fill Form Properly ')
    return render(request, "hod_template/add_session_template.html", context)


def manage_session(request: Any) -> HttpResponse:
    sessions = Session.objects.all()
    context = {'sessions': sessions, 'page_title': 'Manage Sessions'}
    return render(request, "hod_template/manage_session.html", context)


def edit_session(request: Any, session_id: int) -> HttpResponse:
    instance = get_object_or_404(Session, id=session_id)
    form = SessionForm(request.POST or None, instance=instance)
    context = {'form': form, 'session_id': session_id,
               'page_title': 'Edit Session'}
    if request.method == 'POST':
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Session Updated")
                return redirect(reverse('edit_session', args=[session_id]))
            except Exception as e:
                messages.error(
                    request, "Session Could Not Be Updated " + str(e))
                return render(request, "hod_template/edit_session_template.html", context)
        else:
            messages.error(request, "Invalid Form Submitted ")
            return render(request, "hod_template/edit_session_template.html", context)

    else:
        return render(request, "hod_template/edit_session_template.html", context)


@csrf_exempt
def check_email_availability(request: Any) -> HttpResponse:
    email = request.POST.get("email")
    try:
        user = CustomUser.objects.filter(email=email).exists()
        if user:
            return HttpResponse(False)
        return HttpResponse(True)
    except Exception as e:
        return HttpResponse(False)


@csrf_exempt
def student_feedback_message(request: Any) -> HttpResponse:
    if request.method != 'POST':
        feedbacks = FeedbackStudent.objects.all()
        context = {
            'feedbacks': feedbacks,
            'page_title': 'Student Feedback Messages'
        }
        return render(request, 'hod_template/student_feedback_template.html', context)
    else:
        feedback_id = request.POST.get('id')
        try:
            feedback = get_object_or_404(FeedbackStudent, id=feedback_id)
            reply = request.POST.get('reply')
            feedback.reply = reply
            feedback.save()
            return HttpResponse(True)
        except Exception as e:
            return HttpResponse(False)


@csrf_exempt
def staff_feedback_message(request: Any) -> HttpResponse:
    if request.method != 'POST':
        feedbacks = FeedbackStaff.objects.all()
        context = {
            'feedbacks': feedbacks,
            'page_title': 'Staff Feedback Messages'
        }
        return render(request, 'hod_template/staff_feedback_template.html', context)
    else:
        feedback_id = request.POST.get('id')
        try:
            feedback = get_object_or_404(FeedbackStaff, id=feedback_id)
            reply = request.POST.get('reply')
            feedback.reply = str(reply)
            feedback.save()
            return HttpResponse(True)
        except Exception:
            return HttpResponse(False)


@csrf_exempt
def view_staff_leave(request: Any) -> HttpResponse:
    if request.method != 'POST':
        allLeave = LeaveReportStaff.objects.all()
        context = {
            'allLeave': allLeave,
            'page_title': 'Leave Applications From Staff'
        }
        return render(request, "hod_template/staff_leave_view.html", context)
    else:
        id = request.POST.get('id')
        status = request.POST.get('status')
        if (status == '1'):
            status_val = 1
        else:
            status_val = -1
        try:
            leave = get_object_or_404(LeaveReportStaff, id=id)
            leave.status = status_val
            leave.save()
            return HttpResponse(True)
        except Exception:
            return HttpResponse("False")


@csrf_exempt
def view_student_leave(request: Any) -> HttpResponse:
    if request.method != 'POST':
        allLeave = LeaveReportStudent.objects.all()
        context = {
            'allLeave': allLeave,
            'page_title': 'Leave Applications From Students'
        }
        return render(request, "hod_template/student_leave_view.html", context)
    else:
        id = request.POST.get('id')
        status = request.POST.get('status')
        if (status == '1'):
            status_val = 1
        else:
            status_val = -1
        try:
            leave = get_object_or_404(LeaveReportStudent, id=id)
            leave.status = status_val
            leave.save()
            return HttpResponse(True)
        except Exception:
            return HttpResponse("False")


def admin_view_attendance(request: Any) -> HttpResponse:
    subjects = Subject.objects.all()
    sessions = Session.objects.all()
    context = {
        'subjects': subjects,
        'sessions': sessions,
        'page_title': 'View Attendance'
    }

    return render(request, "hod_template/admin_view_attendance.html", context)


@csrf_exempt
def get_admin_attendance(request: Any) -> HttpResponse:
    subject_id = request.POST.get('subject')
    session_id = request.POST.get('session')
    attendance_date_id = request.POST.get('attendance_date_id')
    try:
        subject = get_object_or_404(Subject, id=subject_id)
        session = get_object_or_404(Session, id=session_id)
        attendance = get_object_or_404(
            Attendance, id=attendance_date_id, session=session)
        attendance_reports = AttendanceReport.objects.filter(
            attendance=attendance)
        json_data = []
        for report in attendance_reports:
            data = {
                "status":  str(report.status),
                "name": str(report.student)
            }
            json_data.append(data)
        return JsonResponse(json.dumps(json_data), safe=False)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


def admin_view_profile(request: Any) -> HttpResponse:
    admin = get_object_or_404(Admin, admin=request.user)
    form = AdminForm(request.POST or None, request.FILES or None,
                     instance=admin)
    context = {'form': form,
               'page_title': 'View/Edit Profile'
               }
    if request.method == 'POST':
        try:
            if form.is_valid():
                first_name = form.cleaned_data.get('first_name')
                last_name = form.cleaned_data.get('last_name')
                password = form.cleaned_data.get('password') or None
                confirmPassword = form.cleaned_data.get('confirm_password') or None
                passport = request.FILES.get('profile_pic') or None
                custom_user = admin.admin
                if password is not None:
                    if password != confirmPassword:
                        messages.error(request, "Password not matched")
                        return redirect(reverse('admin_view_profile'))
                    custom_user.set_password(password)
                if passport is not None:
                    fs = FileSystemStorage()
                    filename = fs.save(passport.name, passport)
                    passport_url = fs.url(filename)
                    custom_user.profile_pic = passport_url
                custom_user.first_name = first_name
                custom_user.last_name = last_name
                custom_user.save()
                messages.success(request, "Profile Updated!")
                return redirect(reverse('admin_view_profile'))
            else:
                messages.error(request, "Invalid Data Provided")
        except Exception as e:
            messages.error(
                request, "Error Occured While Updating Profile " + str(e))
    return render(request, "hod_template/admin_view_profile.html", context)


def admin_notify_staff(request: Any) -> HttpResponse:
    staff = CustomUser.objects.filter(user_type=2).order_by('id')
    paginator = Paginator(staff, 5)
    page_number = request.GET.get('page')
    try:
        page_obj = paginator.get_page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.get_page(1)
    except EmptyPage:
        page_obj = paginator.get_page(paginator.num_pages)

    context = {
        'page_title': "Send Notifications To Staff",
        'nums': page_obj.paginator.num_pages * 'p',
        'allStaff': page_obj
    }
    return render(request, "hod_template/staff_notification.html", context)


def admin_notify_student(request: Any) -> HttpResponse:
    student = CustomUser.objects.filter(user_type=3).order_by('id')
    context = {
        'page_title': "Send Notifications To Students",
        'students': student
    }
    return render(request, "hod_template/student_notification.html", context)


@csrf_exempt
def send_student_notification(request: Any) -> HttpResponse:
    id = request.POST.get('id')
    message = request.POST.get('message')
    student = get_object_or_404(Student, admin_id=id)
    try:
        url = "https://fcm.googleapis.com/fcm/send"
        body = {
            'notification': {
                'title': "Student Management System",
                'body': message,
                'click_action': reverse('student_view_notification'),
                'icon': static('dist/img/AdminLTELogo.png')
            },
            'to': student.admin.fcm_token
        }
        fcm_key = os.environ.get('FCM_SERVER_KEY', '')
        headers = {'Authorization': f'key={fcm_key}',
                   'Content-Type': 'application/json'}
        requests.post(url, data=json.dumps(body), headers=headers)
        notification = NotificationStudent(student=student, message=message)
        notification.save()
        return HttpResponse("True")
    except Exception:
        return HttpResponse("False")


@csrf_exempt
def send_staff_notification(request: Any) -> HttpResponse:
    id = request.POST.get('id')
    message = request.POST.get('message')
    staff = get_object_or_404(Staff, admin_id=id)
    try:
        url = "https://fcm.googleapis.com/fcm/send"
        body = {
            'notification': {
                'title': "Student Management System",
                'body': message,
                'click_action': reverse('staff_view_notification'),
                'icon': static('dist/img/AdminLTELogo.png')
            },
            'to': staff.admin.fcm_token
        }
        fcm_key = os.environ.get('FCM_SERVER_KEY', '')
        headers = {'Authorization': f'key={fcm_key}',
                   'Content-Type': 'application/json'}
        requests.post(url, data=json.dumps(body), headers=headers)
        notification = NotificationStaff(staff=staff, message=message)
        notification.save()
        return HttpResponse("True")
    except Exception:
        return HttpResponse("False")


def delete_staff(request: Any, staff_id: int) -> HttpResponse:
    staff = get_object_or_404(CustomUser, staff__id=staff_id)
    staff.delete()
    messages.success(request, "Staff deleted successfully!")
    return redirect(reverse('manage_staff'))


def delete_student(request: Any, student_id: int) -> HttpResponse:
    student = get_object_or_404(CustomUser, student__id=student_id)
    student.delete()
    messages.success(request, "Student deleted successfully!")
    return redirect(reverse('manage_student'))


def delete_course(request: Any, course_id: int) -> HttpResponse:
    course = get_object_or_404(Course, id=course_id)
    try:
        course.delete()
        messages.success(request, "Course deleted successfully!")
    except Exception:
        messages.error(
            request, "Sorry, some students are assigned to this course already. Kindly change the affected student course and try again")
    return redirect(reverse('manage_course'))


def delete_subject(request: Any, subject_id: int) -> HttpResponse:
    subject = get_object_or_404(Subject, id=subject_id)
    subject.delete()
    messages.success(request, "Subject deleted successfully!")
    return redirect(reverse('manage_subject'))


def delete_session(request: Any, session_id: int) -> HttpResponse:
    session = get_object_or_404(Session, id=session_id)
    try:
        session.delete()
        messages.success(request, "Session deleted successfully!")
    except Exception:
        messages.error(
            request, "There are students assigned to this session. Please move them to another session.")
    return redirect(reverse('manage_session'))
