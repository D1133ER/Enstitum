import pytest
from main_app.tasks import send_email_async, send_fcm_notification, export_attendance_pdf, bulk_import_results
from tests.factories import UserFactory

@pytest.mark.django_db
class TestTasks:
    def test_send_email_async(self, mailoutbox):
        result = send_email_async("Subject", "Message", ["test@test.com"])
        assert "Email sent" in result
        assert len(mailoutbox) == 1
        assert mailoutbox[0].subject == "Subject"

    def test_send_fcm_notification(self):
        user = UserFactory(fcm_token="some-token")
        result = send_fcm_notification(user.id, "Title", "Body")
        assert f"FCM notification sent to user {user.email}" in result

    def test_send_fcm_notification_no_token(self):
        user = UserFactory(fcm_token="")
        result = send_fcm_notification(user.id, "Title", "Body")
        assert "No FCM token found" in result

    def test_export_attendance_pdf(self):
        result = export_attendance_pdf(1, 1, 1)
        assert "PDF export queued" in result

    def test_bulk_import_results(self):
        result = bulk_import_results("path/to/file", 1)
        assert "Bulk import queued" in result
