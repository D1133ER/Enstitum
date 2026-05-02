"""
Service layer for core college entities (Course, Subject, Session).
"""

from typing import Any, List, Optional, Union
from django.db import transaction
from main_app.models import Course, Subject, Session, Staff


class CollegeService:
    """Service class for managing courses, subjects, and sessions."""

    # Course operations
    @staticmethod
    def add_course(name: str) -> Course:
        """Add a new course."""
        return Course.objects.create(name=name)

    @staticmethod
    def update_course(course_id: Union[int, str], name: str) -> Course:
        """Update an existing course."""
        course = Course.objects.get(id=course_id)
        course.name = name
        course.save()
        return course

    # Subject operations
    @staticmethod
    def add_subject(name: str, course: Course, staff: Staff) -> Subject:
        """Add a new subject."""
        return Subject.objects.create(name=name, course=course, staff=staff)

    @staticmethod
    def update_subject(subject_id: Union[int, str], name: str, course: Course, staff: Staff) -> Subject:
        """Update an existing subject."""
        subject = Subject.objects.get(id=subject_id)
        subject.name = name
        subject.course = course
        subject.staff = staff
        subject.save()
        return subject

    # Session operations
    @staticmethod
    def add_session(start_year: str, end_year: str) -> Session:
        """Add a new academic session."""
        return Session.objects.create(start_year=start_year, end_year=end_year)

    @staticmethod
    def update_session(session_id: Union[int, str], start_year: str, end_year: str) -> Session:
        """Update an existing session."""
        session = Session.objects.get(id=session_id)
        session.start_year = start_year
        session.end_year = end_year
        session.save()
        return session
