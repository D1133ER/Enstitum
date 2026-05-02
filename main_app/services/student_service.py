"""
Service layer for student operations.
"""

from typing import Any, Dict, Optional
from django.db import transaction
from django.core.files.storage import FileSystemStorage
from main_app.models import CustomUser, Student, Course, Session


class StudentService:
    """Service class for student management operations."""

    @staticmethod
    @transaction.atomic
    def add_student(email: str, password: str, first_name: str, last_name: str, 
                    address: str, gender: str, course: Course, session: Session,
                    profile_pic: Optional[Any] = None) -> Student:
        """Add a new student with a user account."""
        passport_url = ""
        if profile_pic:
            fs = FileSystemStorage()
            filename = fs.save(profile_pic.name, profile_pic)
            passport_url = fs.url(filename)

        user = CustomUser.objects.create_user(
            email=email, 
            password=password, 
            user_type="3", 
            first_name=first_name, 
            last_name=last_name, 
            profile_pic=passport_url
        )
        user.gender = gender
        user.address = address
        user.save()

        # Update student record created by signal
        student = Student.objects.get(admin=user)
        student.course = course
        student.session = session
        student.save()
        
        return student

    @staticmethod
    @transaction.atomic
    def update_student_profile(student: Student, first_name: str, last_name: str, 
                               address: str, gender: str, password: Optional[str] = None, 
                               profile_pic: Optional[Any] = None) -> Student:
        """Update student profile and associated user account."""
        admin = student.admin
        
        if password:
            admin.set_password(password)
            
        if profile_pic:
            fs = FileSystemStorage()
            filename = fs.save(profile_pic.name, profile_pic)
            passport_url = fs.url(filename)
            admin.profile_pic = passport_url
            
        admin.first_name = first_name
        admin.last_name = last_name
        admin.address = address
        admin.gender = gender
        admin.save()
        
        student.save()
        return student
