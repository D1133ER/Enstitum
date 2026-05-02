import pytest
from django.urls import reverse
from tests.factories import HodUserFactory, UserFactory

@pytest.mark.django_db
class TestBaseViews:
    def test_login_page_get(self, client):
        response = client.get(reverse('login_page'))
        assert response.status_code == 200

    def test_do_login_post(self, client):
        user = HodUserFactory()
        data = {
            'email': user.email,
            'password': 'testpass123'
        }
        # The URL name for doLogin in urls_basic.py is 'doLogin'
        response = client.post(reverse('doLogin'), data)
        assert response.status_code == 302

    def test_logout_user(self, client):
        user = HodUserFactory()
        client.login(username=user.email, password="testpass123")
        response = client.get(reverse('logout_user'))
        assert response.status_code == 302
        assert "_auth_user_id" not in client.session

    def test_login_page_authenticated_staff(self, client):
        from tests.factories import StaffUserFactory
        user = StaffUserFactory()
        client.login(username=user.email, password="testpass123")
        response = client.get(reverse('login_page'))
        assert response.status_code == 302
        assert response.url == reverse('staff_home')

    def test_login_page_authenticated_student(self, client):
        from tests.factories import StudentUserFactory
        user = StudentUserFactory()
        client.login(username=user.email, password="testpass123")
        response = client.get(reverse('login_page'))
        assert response.status_code == 302
        assert response.url == reverse('student_home')

    def test_do_login_post_staff(self, client):
        from tests.factories import StaffUserFactory
        user = StaffUserFactory()
        data = {'email': user.email, 'password': 'testpass123'}
        response = client.post(reverse('doLogin'), data)
        assert response.status_code == 302
        assert response.url == reverse('staff_home')

    def test_do_login_post_student(self, client):
        from tests.factories import StudentUserFactory
        user = StudentUserFactory()
        data = {'email': user.email, 'password': 'testpass123'}
        response = client.post(reverse('doLogin'), data)
        assert response.status_code == 302
        assert response.url == reverse('student_home')

    def test_get_attendance_invalid(self, client):
        response = client.post(reverse('get_attendance'), {'subject': 999, 'session': 999})
        assert response.status_code == 200
        assert response.content == b"False"

    def test_get_attendance_success(self, client):
        from tests.factories import SubjectFactory, SessionFactory, AttendanceFactory
        subject = SubjectFactory()
        session = SessionFactory()
        AttendanceFactory(subject=subject, session=session)
        response = client.post(reverse('get_attendance'), {'subject': subject.id, 'session': session.id})
        assert response.status_code == 200
        import json
        content = json.loads(response.content)
        data = json.loads(content)
        assert len(data) > 0

    def test_show_firebase_js(self, client):
        response = client.get(reverse('firebase_sw'))
        assert response.status_code == 200
        assert response['Content-Type'] == 'application/javascript'
        assert b"firebase.initializeApp" in response.content
