"""
Service layer for result operations.
"""

from typing import Optional, Union
from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from main_app.models import StudentResult, Student, Subject, Staff


class ResultService:
    """Service class for student result operations."""

    @staticmethod
    def validate_scores(test: float, exam: float) -> bool:
        """Validate test and exam scores."""
        if not (0 <= test <= 100):
            raise ValueError("Test score must be between 0 and 100")
        if not (0 <= exam <= 100):
            raise ValueError("Exam score must be between 0 and 100")
        return True

    @staticmethod
    def get_student_result(student_id: int, subject_id: Optional[int] = None) -> QuerySet[StudentResult]:
        """Get results for a student."""
        student = get_object_or_404(Student, id=student_id)
        qs = StudentResult.objects.filter(student=student).select_related('subject')

        if subject_id:
            qs = qs.filter(subject_id=subject_id)

        return qs

    @staticmethod
    def update_result(student_id: Union[int, str], subject_id: Union[int, str], test: float, exam: float) -> StudentResult:
        """Update or create a student result."""
        ResultService.validate_scores(test, exam)

        student = get_object_or_404(Student, id=student_id)
        subject = get_object_or_404(Subject, id=subject_id)

        result, created = StudentResult.objects.update_or_create(
            student=student,
            subject=subject,
            defaults={'test': test, 'exam': exam}
        )
        return result

    @staticmethod
    def get_results_for_staff(staff: Staff) -> QuerySet[StudentResult]:
        """Get all results for subjects taught by staff."""
        subjects = Subject.objects.filter(staff=staff)
        return StudentResult.objects.filter(
            subject__in=subjects
        ).select_related('student__admin', 'subject')
