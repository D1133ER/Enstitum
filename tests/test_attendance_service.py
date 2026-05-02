import pytest
from django.utils import timezone
from main_app.services.attendance_service import AttendanceService
from main_app.models import Attendance, AttendanceReport
from tests.factories import StudentFactory, SubjectFactory, SessionFactory

@pytest.mark.django_db
class TestAttendanceService:
    def test_save_attendance_success(self):
        subject = SubjectFactory()
        session = SessionFactory()
        student1 = StudentFactory()
        student2 = StudentFactory()
        
        student_data = [
            {'id': student1.id, 'status': True},
            {'id': student2.id, 'status': False}
        ]
        date_str = '2024-05-01'
        
        success = AttendanceService.save_attendance(student_data, date_str, subject.id, session.id)
        
        assert success is True
        assert Attendance.objects.count() == 1
        assert AttendanceReport.objects.count() == 2
        
        attendance = Attendance.objects.first()
        assert str(attendance.date) == date_str
        
        report1 = AttendanceReport.objects.get(student=student1)
        assert report1.status is True
        
        report2 = AttendanceReport.objects.get(student=student2)
        assert report2.status is False

    def test_save_attendance_invalid_date(self):
        subject = SubjectFactory()
        session = SessionFactory()
        success = AttendanceService.save_attendance([], 'invalid-date', subject.id, session.id)
        assert success is False

    def test_update_attendance_success(self):
        subject = SubjectFactory()
        session = SessionFactory()
        student = StudentFactory()
        attendance = Attendance.objects.create(session=session, subject=subject, date=timezone.now().date())
        report = AttendanceReport.objects.create(student=student, attendance=attendance, status=False)
        
        student_data = [
            {'id': student.admin.id, 'status': True}
        ]
        
        success = AttendanceService.update_attendance(student_data, attendance.id)
        
        assert success is True
        report.refresh_from_db()
        assert report.status is True

    def test_get_student_attendance_data(self):
        subject = SubjectFactory()
        session = SessionFactory()
        student = StudentFactory()
        attendance = Attendance.objects.create(session=session, subject=subject, date=timezone.now().date())
        AttendanceReport.objects.create(student=student, attendance=attendance, status=True)
        
        data = AttendanceService.get_student_attendance_data(attendance.id)
        
        assert len(data) == 1
        assert data[0]['id'] == student.admin.id
        assert data[0]['status'] is True
