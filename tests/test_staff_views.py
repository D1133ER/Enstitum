import pytest
from django.urls import reverse
from main_app.models import Attendance, StudentResult, LeaveReportStaff, FeedbackStaff
from tests.factories import (
    StaffUserFactory, StaffFactory, StudentFactory, 
    CourseFactory, SubjectFactory, SessionFactory
)

@pytest.mark.django_db
class TestStaffViews:
    @pytest.fixture
    def client(self, client):
        self.staff_user = StaffUserFactory()
        self.course = CourseFactory()
        self.staff_profile = StaffFactory(admin=self.staff_user, course=self.course)
        self.subject = SubjectFactory(staff=self.staff_profile, course=self.course)
        client.login(username=self.staff_user.email, password="testpass123")
        return client

    def test_staff_home(self, client):
        response = client.get(reverse('staff_home'))
        assert response.status_code == 200
        assert b"Staff Panel" in response.content

    def test_staff_apply_leave_post(self, client):
        data = {
            'date': '2024-05-01',
            'message': 'Sick leave'
        }
        response = client.post(reverse('staff_apply_leave'), data)
        assert response.status_code in [200, 302]
        assert LeaveReportStaff.objects.filter(staff=self.staff_profile, message='Sick leave').exists()

    def test_staff_feedback_post(self, client):
        data = {
            'feedback': 'Test feedback'
        }
        response = client.post(reverse('staff_feedback'), data)
        assert response.status_code in [200, 302]
        assert FeedbackStaff.objects.filter(staff=self.staff_profile, feedback='Test feedback').exists()

    def test_staff_take_attendance_get(self, client):
        # save_attendance requires student_ids in POST
        data = {
            'student_ids': '[]',
            'date': '2024-05-01',
            'subject': self.subject.id,
            'session': SessionFactory().id
        }
        response = client.post(reverse('staff_take_attendance'), data)
        assert response.status_code == 200

    def test_staff_add_result_get(self, client):
        response = client.get(reverse('staff_add_result'))
        assert response.status_code == 200

    def test_fetch_student_result(self, client):
        student = StudentFactory()
        result = StudentResult.objects.create(student=student, subject=self.subject, test=10, exam=20)
        data = {'subject': self.subject.id, 'student': student.id}
        response = client.post(reverse('fetch_student_result'), data)
        assert response.status_code == 200
        assert b"20" in response.content

    def test_get_student_attendance(self, client):
        attendance = Attendance.objects.create(session=SessionFactory(), subject=self.subject, date='2024-05-01')
        response = client.post(reverse('staff_get_attendance'), {'attendance_date_id': attendance.id})
        assert response.status_code == 200

    def test_update_attendance(self, client):
        student = StudentFactory()
        attendance = Attendance.objects.create(session=SessionFactory(), subject=self.subject, date='2024-05-01')
        from main_app.models import AttendanceReport
        AttendanceReport.objects.create(student=student, attendance=attendance, status=True)
        import json
        student_ids = json.dumps([{'id': student.admin.id, 'status': False}])
        data = {'student_ids': student_ids, 'date': attendance.id}
        response = client.post(reverse('staff_save_updateattendance'), data)
        assert response.content == b"OK"

    def test_staff_fcmtoken(self, client):
        response = client.post(reverse('staff_fcmtoken'), {'token': 'test-token'})
        assert response.content == b"True"
        self.staff_user.refresh_from_db()
        assert self.staff_user.fcm_token == 'test-token'

    def test_staff_view_notification(self, client):
        response = client.get(reverse('staff_view_notification'))
        assert response.status_code == 200

    def test_staff_view_profile_get(self, client):
        response = client.get(reverse('staff_view_profile'))
        assert response.status_code == 200

    def test_staff_view_profile_post(self, client):
        data = {
            'first_name': 'Updated',
            'last_name': 'Staff',
            'email': self.staff_user.email,
            'gender': 'F',
            'address': 'New Address',
            'password': '',
            'confirm_password': ''
        }
        response = client.post(reverse('staff_view_profile'), data)
        assert response.status_code == 302
        self.staff_user.refresh_from_db()
        assert self.staff_user.first_name == 'Updated'
        assert self.staff_user.gender == 'F'

    def test_staff_add_result_post(self, client):
        student = StudentFactory(course=self.course)
        data = {
            'student_list': student.id,
            'subject': self.subject.id,
            'test': 85.5,
            'exam': 90.0
        }
        response = client.post(reverse('staff_add_result'), data)
        assert response.status_code == 200
        assert StudentResult.objects.filter(student=student, subject=self.subject, test=85.5).exists()

    def test_staff_add_result_invalid_scores(self, client):
        student = StudentFactory(course=self.course)
        data = {
            'student_list': student.id,
            'subject': self.subject.id,
            'test': 101,  # Invalid
            'exam': 90.0
        }
        response = client.post(reverse('staff_add_result'), data)
        assert response.status_code == 200
        from django.contrib.messages import get_messages
        messages = [str(m) for m in get_messages(response.wsgi_request)]
        assert any("Error" in m for m in messages)
