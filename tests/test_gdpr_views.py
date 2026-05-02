import pytest
import json
from django.urls import reverse
from tests.factories import StudentUserFactory

@pytest.mark.django_db
class TestGDPRViews:
    @pytest.fixture
    def client(self, client):
        self.user = StudentUserFactory(privacy_consent=False)
        client.login(username=self.user.email, password="testpass123")
        return client

    def test_gdpr_consent_get_is_405(self, client):
        response = client.get(reverse('gdpr_consent'))
        assert response.status_code == 405

    def test_gdpr_consent_post(self, client):
        data = {'consent': 'on'}
        response = client.post(reverse('gdpr_consent'), data)
        assert response.status_code == 200
        self.user.refresh_from_db()
        assert self.user.privacy_consent == True

    def test_gdpr_export_student(self, client):
        from tests.factories import StudentFactory, StudentResultFactory, AttendanceReportFactory
        student = StudentFactory(admin=self.user)
        result = StudentResultFactory(student=student)
        att_report = AttendanceReportFactory(student=student)
        
        response = client.get(reverse('gdpr_export'))
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['profile']['type'] == 'Student'
        assert len(data['results']) > 0
        assert len(data['attendance']) > 0

    def test_gdpr_export_staff(self, client):
        from tests.factories import StaffFactory, StaffUserFactory
        staff_user = StaffUserFactory()
        StaffFactory(admin=staff_user)
        client.login(username=staff_user.email, password="testpass123")
        
        response = client.get(reverse('gdpr_export'))
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['profile']['type'] == 'Staff'

    def test_gdpr_export_admin(self, client):
        from tests.factories import HodUserFactory, AdminFactory
        admin_user = HodUserFactory()
        AdminFactory(admin=admin_user)
        client.login(username=admin_user.email, password="testpass123")
        
        response = client.get(reverse('gdpr_export'))
        assert response.status_code == 200
        data = json.loads(response.content)
        assert data['profile']['type'] == 'HOD'

    def test_gdpr_delete(self, client):
        response = client.post(reverse('gdpr_delete'))
        assert response.status_code == 302
        self.user.refresh_from_db()
        assert self.user.is_active == False
