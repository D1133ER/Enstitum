"""main_app URL Configuration - Basic URL patterns
This file is imported lazily via include() to avoid import timing issues.
"""

from django.urls import path

# Base views
from main_app.views.base import (
    login_page, doLogin, logout_user, get_attendance,
    showFirebaseJS
)

# HOD views
from main_app.views.hod import (
    admin_home, add_staff, add_student, add_course, add_subject,
    manage_staff, manage_student, manage_course, manage_subject,
    edit_staff, edit_student, edit_course, edit_subject,
    add_session, manage_session, edit_session,
    check_email_availability,
    student_feedback_message, staff_feedback_message,
    view_staff_leave, view_student_leave,
    admin_view_attendance, get_admin_attendance,
    admin_view_profile, admin_notify_staff, admin_notify_student,
    send_student_notification, send_staff_notification,
    delete_staff, delete_student, delete_course, delete_subject, delete_session
)

# Staff views
from main_app.views.staff import (
    staff_home, staff_add_result, fetch_student_result,
    save_attendance, staff_update_attendance,
    get_student_attendance, update_attendance,
    staff_apply_leave, staff_feedback, staff_view_profile,
    staff_fcmtoken, staff_view_notification
)

# Student views
from main_app.views.student import (
    student_home, student_view_attendance, student_apply_leave,
    student_feedback, student_view_profile, student_fcmtoken,
    student_view_notification, student_view_result
)

# GDPR views (Class-Based Views)
from main_app.views.gdpr import (
    ExportUserDataView, DeleteUserDataView, PrivacyConsentView
)

urlpatterns = [
    # Base/Authentication
    path("", login_page, name="login_page"),
    path("doLogin/", doLogin, name="doLogin"),
    path("logout_user/", logout_user, name="logout_user"),
    path("get_attendance/", get_attendance, name="get_attendance"),
    path("firebase-messaging-sw.js", showFirebaseJS, name="firebase_sw"),

    # GDPR Compliance
    path("gdpr/export/", ExportUserDataView.as_view(), name="gdpr_export"),
    path("gdpr/delete/", DeleteUserDataView.as_view(), name="gdpr_delete"),
    path("gdpr/consent/", PrivacyConsentView.as_view(), name="gdpr_consent"),

    # HOD/Admin URLs
    path("admin/home/", admin_home, name="admin_home"),
    path("staff/add/", add_staff, name="add_staff"),
    path("student/add/", add_student, name="add_student"),
    path("course/add/", add_course, name="add_course"),
    path("subject/add/", add_subject, name="add_subject"),
    path("staff/manage/", manage_staff, name="manage_staff"),
    path("student/manage/", manage_student, name="manage_student"),
    path("course/manage/", manage_course, name="manage_course"),
    path("subject/manage/", manage_subject, name="manage_subject"),
    path("staff/edit/<int:staff_id>/", edit_staff, name="edit_staff"),
    path("student/edit/<int:student_id>/", edit_student, name="edit_student"),
    path("course/edit/<int:course_id>/", edit_course, name="edit_course"),
    path("subject/edit/<int:subject_id>/", edit_subject, name="edit_subject"),
    path("session/add/", add_session, name="add_session"),
    path("session/manage/", manage_session, name="manage_session"),
    path("session/edit/<int:session_id>/", edit_session, name="edit_session"),
    path("attendance/view/", admin_view_attendance, name="view_attendance"),
    path("get_admin_attendance/", get_admin_attendance, name="get_admin_attendance"),
    path("student/view/feedback/", student_feedback_message, name="view_student_feedback"),
    path("staff/view/feedback/", staff_feedback_message, name="view_staff_feedback"),
    path("student/view/leave/", view_student_leave, name="view_student_leave"),
    path("staff/view/leave/", view_staff_leave, name="view_staff_leave"),
    path("admin/view/profile/", admin_view_profile, name="admin_view_profile"),
    path("admin/notify/staff/", admin_notify_staff, name="admin_notify_staff"),
    path("admin/notify/student/", admin_notify_student, name="admin_notify_student"),
    path("send_student_notification/", send_student_notification, name="send_student_notification"),
    path("send_staff_notification/", send_staff_notification, name="send_staff_notification"),
    path("staff/delete/<int:staff_id>/", delete_staff, name="delete_staff"),
    path("student/delete/<int:student_id>/", delete_student, name="delete_student"),
    path("course/delete/<int:course_id>/", delete_course, name="delete_course"),
    path("subject/delete/<int:subject_id>/", delete_subject, name="delete_subject"),
    path("session/delete/<int:session_id>/", delete_session, name="delete_session"),
    path("check/email/availability/", check_email_availability, name="check_email_availability"),

    # Staff URLs
    path("staff/home/", staff_home, name="staff_home"),
    path("staff/apply/leave/", staff_apply_leave, name="staff_apply_leave"),
    path("staff/feedback/", staff_feedback, name="staff_feedback"),
    path("staff/view/profile/", staff_view_profile, name="staff_view_profile"),
    path("staff/attendance/take/", save_attendance, name="staff_take_attendance"),
    path("staff/attendance/update/", staff_update_attendance, name="staff_update_attendance"),
    path("staff/get/students/", get_student_attendance, name="get_students"),
    path("staff/get/attendance/", get_student_attendance, name="staff_get_attendance"),
    path("staff/attendance/save_update/", update_attendance, name="staff_save_updateattendance"),
    path("staff/result/add/", staff_add_result, name="staff_add_result"),
    path("staff/result/fetch/", fetch_student_result, name="fetch_student_result"),
    path("staff/fcmtoken/", staff_fcmtoken, name="staff_fcmtoken"),
    path("staff/view/notification/", staff_view_notification, name="staff_view_notification"),

    # Student URLs
    path("student/home/", student_home, name="student_home"),
    path("student/view/attendance/", student_view_attendance, name="student_view_attendance"),
    path("student/apply/leave/", student_apply_leave, name="student_apply_leave"),
    path("student/feedback/", student_feedback, name="student_feedback"),
    path("student/view/profile/", student_view_profile, name="student_view_profile"),
    path("student/view/result/", student_view_result, name="student_view_result"),
    path("student/fcmtoken/", student_fcmtoken, name="student_fcmtoken"),
    path("student/view/notification/", student_view_notification, name="student_view_notification"),
]
