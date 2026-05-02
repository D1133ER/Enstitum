"""
Service layer for staff operations.
"""

from typing import Any, Dict, Optional
from django.db import transaction
from django.core.files.storage import FileSystemStorage
from main_app.models import CustomUser, Staff, Course


class StaffService:
    """Service class for staff management operations."""

    @staticmethod
    @transaction.atomic
    def add_staff(email: str, password: str, first_name: str, last_name: str, 
                  address: str, gender: str, course: Course, 
                  profile_pic: Optional[Any] = None) -> Staff:
        """Add a new staff member with a user account."""
        passport_url = ""
        if profile_pic:
            fs = FileSystemStorage()
            filename = fs.save(profile_pic.name, profile_pic)
            passport_url = fs.url(filename)

        user = CustomUser.objects.create_user(
            email=email, 
            password=password, 
            user_type="2", 
            first_name=first_name, 
            last_name=last_name, 
            profile_pic=passport_url
        )
        user.gender = gender
        user.address = address
        user.save()

        # Update staff record created by signal
        staff = Staff.objects.get(admin=user)
        staff.course = course
        staff.save()
        
        return staff

    @staticmethod
    @transaction.atomic
    def update_staff_profile(staff: Staff, first_name: str, last_name: str, 
                             address: str, gender: str, password: Optional[str] = None, 
                             profile_pic: Optional[Any] = None) -> Staff:
        """Update staff profile and associated user account."""
        admin = staff.admin
        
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
        
        staff.save()
        return staff
