"""
Service layer for attendance operations.
"""

from typing import List, Dict, Any, Union
from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_date
from main_app.models import Attendance, AttendanceReport, Student, Subject, Session


class AttendanceService:
    """Service class for attendance operations."""

    @staticmethod
    def save_attendance(student_data: List[Dict[str, Any]], date_str: str, subject_id: Union[int, str], session_id: Union[int, str]) -> bool:
        """Save a new attendance record and associated student reports."""
        try:
            date = parse_date(date_str)
            if not date:
                raise ValueError("Invalid date format")

            session = get_object_or_404(Session, id=session_id)
            subject = get_object_or_404(Subject, id=subject_id)
            
            attendance = Attendance(session=session, subject=subject, date=date)
            attendance.save()

            for student_dict in student_data:
                student = get_object_or_404(Student, id=student_dict.get('id'))
                AttendanceReport.objects.create(
                    student=student, 
                    attendance=attendance, 
                    status=student_dict.get('status')
                )
            return True
        except Exception:
            return False

    @staticmethod
    def update_attendance(student_data: List[Dict[str, Any]], attendance_id: Union[int, str]) -> bool:
        """Update existing attendance reports."""
        try:
            attendance = get_object_or_404(Attendance, id=attendance_id)

            for student_dict in student_data:
                student = get_object_or_404(Student, admin_id=student_dict.get('id'))
                attendance_report = get_object_or_404(
                    AttendanceReport, 
                    student=student, 
                    attendance=attendance
                )
                attendance_report.status = student_dict.get('status')
                attendance_report.save()
            return True
        except Exception:
            return False

    @staticmethod
    def get_student_attendance_data(attendance_id: Union[int, str]) -> List[Dict[str, Any]]:
        """Get attendance data for students for a specific attendance record."""
        attendance = get_object_or_404(Attendance, id=attendance_id)
        reports = AttendanceReport.objects.filter(attendance=attendance).select_related('student__admin')
        
        return [
            {
                "id": report.student.admin.id,
                "name": f"{report.student.admin.last_name} {report.student.admin.first_name}",
                "status": report.status
            }
            for report in reports
        ]
