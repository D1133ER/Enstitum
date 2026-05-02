import pytest
from django.urls import reverse
from main_app.models import LeaveReportStudent, FeedbackStudent
from tests.factories import (
    StudentUserFactory, StudentFactory, 
    CourseFactory, SessionFactory
)

@pytest.mark.django_db
class TestStudentViews:
    @pytest.fixture
    def client(self, client):
        self.student_user = StudentUserFactory()
        self.course = CourseFactory()
        self.session = SessionFactory()
        self.student_profile = StudentFactory(
            admin=self.student_user, 
            course=self.course, 
            session=self.session
        )
        client.login(username=self.student_user.email, password="testpass123")
        return client

    def test_student_home(self, client):
        response = client.get(reverse('student_home'))
        assert response.status_code == 200
        assert b"Student Homepage" in response.content

    def test_student_view_attendance(self, client):
        # Ensure student has a course (factory should have handled it, but let's be sure)
        assert self.student_profile.course is not None
        response = client.get(reverse('student_view_attendance'))
        assert response.status_code == 200

    def test_student_apply_leave_post(self, client):
        data = {
            'date': '2024-05-01',
            'message': 'Personal reasons'
        }
        response = client.post(reverse('student_apply_leave'), data)
        assert response.status_code in [200, 302]
        assert LeaveReportStudent.objects.filter(
            student=self.student_profile, 
            message='Personal reasons'
        ).exists()

    def test_student_feedback_post(self, client):
        data = {
            'feedback': 'Test feedback'
        }
        response = client.post(reverse('student_feedback'), data)
        assert response.status_code in [200, 302]
        assert FeedbackStudent.objects.filter(
            student=self.student_profile, 
            feedback='Test feedback'
        ).exists()

    def test_student_view_profile(self, client):
        response = client.get(reverse('student_view_profile'))
        assert response.status_code == 200

    def test_student_view_result(self, client):
        response = client.get(reverse('student_view_result'))
        assert response.status_code == 200

    def test_student_fcmtoken(self, client):
        response = client.post(reverse('student_fcmtoken'), {'token': 'stud-token'})
        assert response.content == b"True"
        self.student_user.refresh_from_db()
        assert self.student_user.fcm_token == 'stud-token'

    def test_student_view_notification(self, client):
        response = client.get(reverse('student_view_notification'))
        assert response.status_code == 200

    def test_student_view_profile_get(self, client):
        response = client.get(reverse('student_view_profile'))
        assert response.status_code == 200

    def test_student_view_attendance_post(self, client):
        from tests.factories import SubjectFactory, AttendanceFactory, AttendanceReportFactory
        subject = SubjectFactory(course=self.course)
        attendance = AttendanceFactory(subject=subject, session=self.session)
        AttendanceReportFactory(attendance=attendance, student=self.student_profile, status=True)
        data = {
            'start_date': '2020-01-01',
            'end_date': '2030-12-31',
            'subject': subject.id
        }
        response = client.post(reverse('student_view_attendance'), data)
        assert response.status_code == 200
        # It returns a JSON string inside a JSON response
        import json
        content = json.loads(response.content)
        data = json.loads(content)
        assert len(data) > 0
        assert data[0]['status'] == True

    def test_student_view_profile_post(self, client):
        data = {
            'first_name': 'Updated',
            'last_name': 'Student',
            'email': self.student_user.email,
            'gender': 'M',
            'address': 'New Student Address',
            'password': '',
            'confirm_password': ''
        }
        response = client.post(reverse('student_view_profile'), data)
        assert response.status_code == 302
        self.student_user.refresh_from_db()
        assert self.student_user.first_name == 'Updated'
        assert self.student_user.gender == 'M'
