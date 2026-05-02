import pytest
from django.urls import reverse
from main_app.models import Staff, Student, Course, Subject, Session
from tests.factories import (
    HodUserFactory, StaffFactory, StudentFactory, 
    CourseFactory, SubjectFactory, SessionFactory, StaffUserFactory
)

@pytest.mark.django_db
class TestHODViews:
    @pytest.fixture
    def client(self, client):
        from main_app.models import Admin
        self.hod_user = HodUserFactory()
        Admin.objects.create(admin=self.hod_user)
        client.login(username=self.hod_user.email, password="testpass123")
        return client

    def test_admin_home(self, client):
        response = client.get(reverse('admin_home'))
        assert response.status_code == 200
        assert b"Administrative Dashboard" in response.content

    def test_manage_staff(self, client):
        StaffFactory.create_batch(3)
        response = client.get(reverse('manage_staff'))
        assert response.status_code == 200
        assert Staff.objects.count() >= 3

    def test_add_staff_get(self, client):
        response = client.get(reverse('add_staff'))
        assert response.status_code == 200

    def test_add_staff_post(self, client):
        from django.core.files.uploadedfile import SimpleUploadedFile
        course = CourseFactory()
        small_gif = (
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x00\x00\x00\x21\xf9\x04'
            b'\x01\x0a\x00\x01\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02'
            b'\x02\x4c\x01\x00\x3b'
        )
        mock_pic = SimpleUploadedFile("test.gif", small_gif, content_type="image/gif")
        data = {
            'email': 'newstaff4@test.com',
            'password': 'password123',
            'confirm_password': 'password123',
            'first_name': 'New',
            'last_name': 'Staff',
            'address': 'Address',
            'course': course.id,
            'gender': 'M',
            'profile_pic': mock_pic
        }
        response = client.post(reverse('add_staff'), data)
        assert response.status_code in [200, 302]
        assert Staff.objects.filter(admin__email='newstaff4@test.com').exists()

    def test_manage_student(self, client):
        StudentFactory.create_batch(3)
        response = client.get(reverse('manage_student'))
        assert response.status_code == 200
        assert Student.objects.count() >= 3

    def test_add_student_post(self, client):
        from django.core.files.uploadedfile import SimpleUploadedFile
        course = CourseFactory()
        session = SessionFactory()
        small_gif = (
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x00\x00\x00\x21\xf9\x04'
            b'\x01\x0a\x00\x01\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02'
            b'\x02\x4c\x01\x00\x3b'
        )
        mock_pic = SimpleUploadedFile("test.gif", small_gif, content_type="image/gif")
        data = {
            'email': 'newstudent4@test.com',
            'password': 'password123',
            'confirm_password': 'password123',
            'first_name': 'New',
            'last_name': 'Student',
            'address': 'Address',
            'course': course.id,
            'session': session.id,
            'gender': 'F',
            'profile_pic': mock_pic
        }
        response = client.post(reverse('add_student'), data)
        if response.status_code == 200 and 'form' in response.context:
             print(f"DEBUG StudentForm errors: {response.context['form'].errors}")
        assert response.status_code in [200, 302]
        assert Student.objects.filter(admin__email='newstudent4@test.com').exists()

    def test_manage_course(self, client):
        CourseFactory.create_batch(2)
        response = client.get(reverse('manage_course'))
        assert response.status_code == 200
        assert Course.objects.count() >= 2

    def test_add_course_post(self, client):
        data = {'name': 'New Course'}
        response = client.post(reverse('add_course'), data)
        assert Course.objects.filter(name='New Course').exists()

    def test_manage_subject(self, client):
        SubjectFactory.create_batch(2)
        response = client.get(reverse('manage_subject'))
        assert response.status_code == 200
        assert Subject.objects.count() >= 2

    def test_add_subject_post(self, client):
        course = CourseFactory()
        staff = StaffFactory()
        data = {
            'name': 'New Subject',
            'course': course.id,
            'staff': staff.id
        }
        response = client.post(reverse('add_subject'), data)
        assert Subject.objects.filter(name='New Subject').exists()

    def test_manage_session(self, client):
        SessionFactory.create_batch(2)
        response = client.get(reverse('manage_session'))
        assert response.status_code == 200
        assert Session.objects.count() >= 2

    def test_add_session_post(self, client):
        data = {
            'start_year': '2024-01-01',
            'end_year': '2025-01-01'
        }
        response = client.post(reverse('add_session'), data)
        assert Session.objects.filter(start_year='2024-01-01').exists()

    def test_edit_staff(self, client):
        staff = StaffFactory()
        course = CourseFactory()
        data = {
            'email': 'updated@test.com',
            'first_name': 'Updated',
            'last_name': 'Staff',
            'address': 'New Address',
            'gender': 'F',
            'course': course.id,
            'password': '',
            'confirm_password': ''
        }
        response = client.post(reverse('edit_staff', args=[staff.id]), data)
        assert response.status_code == 302
        staff.refresh_from_db()
        assert staff.admin.first_name == 'Updated'
        assert staff.admin.email == 'updated@test.com'

    def test_delete_staff(self, client):
        staff = StaffFactory()
        response = client.get(reverse('delete_staff', args=[staff.id]))
        assert response.status_code == 302
        staff.admin.refresh_from_db()
        assert not staff.admin.is_active

    def test_edit_student(self, client):
        student = StudentFactory()
        course = CourseFactory()
        session = SessionFactory()
        data = {
            'email': 'stud_updated@test.com',
            'first_name': 'Stud',
            'last_name': 'Updated',
            'address': 'New Stud Address',
            'gender': 'M',
            'course': course.id,
            'session': session.id,
            'password': '',
            'confirm_password': ''
        }
        response = client.post(reverse('edit_student', args=[student.id]), data)
        assert response.status_code == 302
        student.refresh_from_db()
        assert student.admin.first_name == 'Stud'
        assert student.course == course

    def test_delete_student(self, client):
        student = StudentFactory()
        response = client.get(reverse('delete_student', args=[student.id]))
        assert response.status_code == 302
        student.admin.refresh_from_db()
        assert not student.admin.is_active

    def test_edit_course(self, client):
        course = CourseFactory()
        data = {'name': 'Updated Course'}
        response = client.post(reverse('edit_course', args=[course.id]), data)
        assert response.status_code == 302 or response.status_code == 200
        course.refresh_from_db()
        assert course.name == 'Updated Course'

    def test_delete_course(self, client):
        course = CourseFactory()
        response = client.get(reverse('delete_course', args=[course.id]))
        assert response.status_code == 302
        assert not Course.objects.filter(id=course.id, is_active=True).exists()

    def test_edit_subject(self, client):
        subject = SubjectFactory()
        course = CourseFactory()
        staff = StaffFactory()
        data = {
            'name': 'Updated Subject',
            'course': course.id,
            'staff': staff.id
        }
        response = client.post(reverse('edit_subject', args=[subject.id]), data)
        assert response.status_code == 302
        subject.refresh_from_db()
        assert subject.name == 'Updated Subject'

    def test_delete_subject(self, client):
        subject = SubjectFactory()
        response = client.get(reverse('delete_subject', args=[subject.id]))
        assert response.status_code == 302
        assert not Subject.objects.filter(id=subject.id, is_active=True).exists()

    def test_edit_session(self, client):
        session = SessionFactory()
        data = {
            'start_year': '2023-01-01',
            'end_year': '2024-01-01'
        }
        response = client.post(reverse('edit_session', args=[session.id]), data)
        assert response.status_code == 302
        session.refresh_from_db()
        assert str(session.start_year) == '2023-01-01'

    def test_delete_session(self, client):
        session = SessionFactory()
        response = client.get(reverse('delete_session', args=[session.id]))
        assert response.status_code == 302
        assert not Session.objects.filter(id=session.id).exists()

    def test_check_email_availability(self, client):
        user = StaffUserFactory(email="taken@test.com")
        response = client.post(reverse('check_email_availability'), {'email': 'taken@test.com'})
        assert response.content == b"False"
        response = client.post(reverse('check_email_availability'), {'email': 'available@test.com'})
        assert response.content == b"True"

    def test_student_feedback_message(self, client):
        from main_app.models import FeedbackStudent
        student = StudentFactory()
        feedback = FeedbackStudent.objects.create(student=student, feedback="Bad lunch", reply="")
        response = client.post(reverse('view_student_feedback'), {'id': feedback.id, 'reply': 'We will fix it'})
        assert response.content == b"True"
        feedback.refresh_from_db()
        assert feedback.reply == "We will fix it"

    def test_staff_feedback_message(self, client):
        from main_app.models import FeedbackStaff
        staff = StaffFactory()
        feedback = FeedbackStaff.objects.create(staff=staff, feedback="Need more markers", reply="")
        response = client.post(reverse('view_staff_feedback'), {'id': feedback.id, 'reply': 'Markers sent'})
        assert response.content == b"True"
        feedback.refresh_from_db()
        assert feedback.reply == "Markers sent"

    def test_admin_view_attendance(self, client):
        response = client.get(reverse('view_attendance'))
        assert response.status_code == 200

    def test_admin_notify_staff(self, client):
        response = client.get(reverse('admin_notify_staff'))
        assert response.status_code == 200

    def test_send_staff_notification(self, client):
        from main_app.models import NotificationStaff
        staff = StaffFactory()
        data = {'id': staff.admin.id, 'message': 'Meeting at 5'}
        response = client.post(reverse('send_staff_notification'), data)
        assert response.content == b"True"
        assert NotificationStaff.objects.filter(staff=staff, message='Meeting at 5').exists()

    def test_admin_view_profile(self, client):
        response = client.get(reverse('admin_view_profile'))
        assert response.status_code == 200

    def test_admin_view_profile_post(self, client):
        data = {
            'first_name': 'NewAdmin',
            'last_name': 'Name',
            'email': self.hod_user.email,
            'gender': 'M',
            'password': '',
            'confirm_password': ''
        }
        response = client.post(reverse('admin_view_profile'), data)
        assert response.status_code == 302
        self.hod_user.refresh_from_db()
        assert self.hod_user.first_name == 'NewAdmin'

    def test_view_staff_leave(self, client):
        response = client.get(reverse('view_staff_leave'))
        assert response.status_code == 200

    def test_view_student_leave(self, client):
        response = client.get(reverse('view_student_leave'))
        assert response.status_code == 200

    def test_admin_notify_student(self, client):
        response = client.get(reverse('admin_notify_student'))
        assert response.status_code == 200

    def test_send_student_notification(self, client):
        student = StudentFactory()
        response = client.post(reverse('send_student_notification'), {'id': student.admin.id, 'message': 'Hello'})
        assert response.status_code == 200
        assert response.content == b"True"

    def test_delete_staff(self, client):
        from main_app.models import CustomUser
        staff = StaffFactory()
        staff_id = staff.id
        admin_id = staff.admin.id
        response = client.get(reverse('delete_staff', args=[staff_id]))
        assert response.status_code == 302
        assert not CustomUser.objects.get(id=admin_id).is_active

    def test_delete_student(self, client):
        from main_app.models import CustomUser
        student = StudentFactory()
        student_id = student.id
        admin_id = student.admin.id
        response = client.get(reverse('delete_student', args=[student_id]))
        assert response.status_code == 302
        assert not CustomUser.objects.get(id=admin_id).is_active

    def test_delete_course(self, client):
        course = CourseFactory()
        course_id = course.id
        response = client.get(reverse('delete_course', args=[course_id]))
        assert response.status_code == 302
        assert not Course.objects.get(id=course_id).is_active

    def test_delete_subject(self, client):
        subject = SubjectFactory()
        subject_id = subject.id
        response = client.get(reverse('delete_subject', args=[subject_id]))
        assert response.status_code == 302
        assert not Subject.objects.get(id=subject_id).is_active

    def test_delete_session(self, client):
        session = SessionFactory()
        session_id = session.id
        response = client.get(reverse('delete_session', args=[session_id]))
        assert response.status_code == 302
        assert not Session.objects.filter(id=session_id).exists()

    def test_add_staff_post_invalid(self, client):
        data = {'email': 'invalid'}
        response = client.post(reverse('add_staff'), data)
        assert response.status_code == 200
        assert 'form' in response.context
        assert not response.context['form'].is_valid()

    def test_staff_feedback_message_post(self, client):
        from main_app.models import FeedbackStaff
        staff = StaffFactory()
        feedback = FeedbackStaff.objects.create(staff=staff, feedback="Help", reply="")
        response = client.post(reverse('view_staff_feedback'), {'id': feedback.id, 'reply': 'Ok'})
        assert response.status_code == 200
        assert response.content == b"True"
        feedback.refresh_from_db()
        assert feedback.reply == "Ok"

    def test_student_feedback_message_post(self, client):
        from main_app.models import FeedbackStudent
        student = StudentFactory()
        feedback = FeedbackStudent.objects.create(student=student, feedback="Help", reply="")
        response = client.post(reverse('view_student_feedback'), {'id': feedback.id, 'reply': 'Ok'})
        assert response.status_code == 200
        assert response.content == b"True"
        feedback.refresh_from_db()
        assert feedback.reply == "Ok"

        from main_app.models import NotificationStudent
        student = StudentFactory()
        data = {'id': student.admin.id, 'message': 'Holiday tomorrow'}
        response = client.post(reverse('send_student_notification'), data)
        assert response.content == b"True"
        assert NotificationStudent.objects.filter(student=student, message='Holiday tomorrow').exists()

    def test_get_admin_attendance(self, client):
        subject = SubjectFactory()
        session = SessionFactory()
        from main_app.models import Attendance, AttendanceReport
        attendance = Attendance.objects.create(session=session, subject=subject, date='2024-05-01')
        student = StudentFactory()
        AttendanceReport.objects.create(student=student, attendance=attendance, status=True)
        data = {
            'subject': subject.id, 
            'session': session.id,
            'attendance_date_id': attendance.id
        }
        response = client.post(reverse('get_admin_attendance'), data)
        assert response.status_code == 200
        assert b"True" in response.content
