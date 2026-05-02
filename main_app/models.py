from __future__ import annotations

from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import UserManager
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from typing import TYPE_CHECKING, Any, Optional

if TYPE_CHECKING:
    from django.contrib.auth.models import _UserManagerT


class CustomUserManager(UserManager["CustomUser"]):
    """Custom manager for CustomUser with email-based authentication."""

    def _create_user(self, email: str, password: Optional[str], **extra_fields: Any) -> CustomUser:  # type: ignore[override]
        email = self.normalize_email(email)
        user = CustomUser(email=email, **extra_fields)
        user.password = make_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: Optional[str] = None, **extra_fields: Any) -> CustomUser:  # type: ignore[override]
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email: str, password: Optional[str] = None, **extra_fields: Any) -> CustomUser:  # type: ignore[override]
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        assert extra_fields["is_staff"]
        assert extra_fields["is_superuser"]
        return self._create_user(email, password, **extra_fields)


class Session(models.Model):
    """Academic session with start and end dates."""

    start_year = models.DateField()
    end_year = models.DateField()

    def __str__(self) -> str:
        return f"From {self.start_year} to {self.end_year}"


class CustomUser(AbstractUser):
    """Custom User model with email-based authentication."""

    USER_TYPE_CHOICES = [("1", "HOD"), ("2", "Staff"), ("3", "Student")]
    GENDER_CHOICES = [("M", "Male"), ("F", "Female")]

    username = None  # type: ignore[assignment]
    email = models.EmailField(unique=True, db_index=True)
    user_type = models.CharField(default="1", choices=USER_TYPE_CHOICES, max_length=1)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    address = models.TextField(blank=True)
    fcm_token = models.TextField(default="")  # For firebase notifications
    fcm_token_rotated_at = models.DateTimeField(null=True, blank=True)
    privacy_consent = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []
    objects = CustomUserManager()

    def __str__(self) -> str:
        return f"{self.last_name}, {self.first_name}"

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        """Soft delete - mark as inactive instead of actual deletion."""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at', 'updated_at'])
        return 0, {}


class Admin(models.Model):
    """Admin profile linked to CustomUser."""

    admin = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"Admin: {self.admin.last_name}, {self.admin.first_name}"

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        """Soft delete - mark as inactive."""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at'])
        return 0, {}


class Course(models.Model):
    """Course model representing academic programs."""

    name = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return str(self.name)

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        """Soft delete - mark as inactive."""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at', 'updated_at'])
        return 0, {}


class Student(models.Model):
    """Student profile linked to CustomUser."""

    admin = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=False)
    session: models.ForeignKey = models.ForeignKey(Session, on_delete=models.SET_NULL, null=True)
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.admin.last_name}, {self.admin.first_name}"

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        """Soft delete - mark as inactive."""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at'])
        return 0, {}


class Staff(models.Model):
    """Staff profile linked to CustomUser."""

    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=False)
    admin = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.admin.last_name} {self.admin.first_name}"

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        """Soft delete - mark as inactive."""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at'])
        return 0, {}


class Subject(models.Model):
    """Subject taught by a staff member in a course."""

    name = models.CharField(max_length=120)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    updated_at: models.DateTimeField = models.DateTimeField(auto_now=True)
    created_at: models.DateTimeField = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return str(self.name)

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        """Soft delete - mark as inactive."""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at', 'updated_at'])
        return 0, {}


class Attendance(models.Model):
    """Attendance record for a session and subject on a specific date."""

    session: models.ForeignKey = models.ForeignKey(Session, on_delete=models.CASCADE)
    subject: models.ForeignKey = models.ForeignKey(Subject, on_delete=models.CASCADE)
    date: models.DateField = models.DateField(db_index=True)
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.subject.name} - {self.date}"

    class Meta:
        indexes = [
            models.Index(fields=['session', 'subject', 'date']),
            models.Index(fields=['date']),
        ]

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        """Soft delete - mark as inactive."""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at', 'updated_at'])
        return 0, {}


class AttendanceReport(models.Model):
    """Individual student attendance status for an attendance session."""

    student: models.ForeignKey = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_reports')
    attendance: models.ForeignKey = models.ForeignKey(Attendance, on_delete=models.CASCADE)
    status: models.BooleanField = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['student', 'attendance']
        indexes = [
            models.Index(fields=['student', 'attendance']),
        ]

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        """Soft delete - mark as inactive."""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=['is_active', 'deleted_at', 'updated_at'])
        return 0, {}


class LeaveReportStudent(models.Model):
    """Leave application from a student."""

    STATUS_CHOICES = [(0, 'Pending'), (1, 'Approved'), (2, 'Rejected')]

    student: models.ForeignKey = models.ForeignKey(Student, on_delete=models.CASCADE)
    date: models.CharField = models.CharField(max_length=60)
    message: models.TextField = models.TextField()
    status: models.SmallIntegerField = models.SmallIntegerField(choices=STATUS_CHOICES, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['status']),
        ]


class LeaveReportStaff(models.Model):
    """Leave application from a staff member."""

    STATUS_CHOICES = [(0, 'Pending'), (1, 'Approved'), (2, 'Rejected')]

    staff: models.ForeignKey = models.ForeignKey(Staff, on_delete=models.CASCADE)
    date: models.CharField = models.CharField(max_length=60)
    message: models.TextField = models.TextField()
    status: models.SmallIntegerField = models.SmallIntegerField(choices=STATUS_CHOICES, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['staff', 'status']),
            models.Index(fields=['status']),
        ]


class FeedbackStudent(models.Model):
    """Feedback from a student with optional reply."""

    student: models.ForeignKey = models.ForeignKey(Student, on_delete=models.CASCADE)
    feedback: models.TextField = models.TextField()
    reply: models.TextField = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['student']),
        ]


class FeedbackStaff(models.Model):
    """Feedback from a staff member with optional reply."""

    staff: models.ForeignKey = models.ForeignKey(Staff, on_delete=models.CASCADE)
    feedback: models.TextField = models.TextField()
    reply: models.TextField = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['staff']),
        ]


class NotificationStaff(models.Model):
    """Notification sent to a staff member."""

    staff: models.ForeignKey = models.ForeignKey(Staff, on_delete=models.CASCADE)
    message: models.TextField = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['staff']),
        ]


class NotificationStudent(models.Model):
    """Notification sent to a student."""

    student: models.ForeignKey = models.ForeignKey(Student, on_delete=models.CASCADE)
    message: models.TextField = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['student']),
        ]


class StudentResult(models.Model):
    """Student's test and exam results for a subject."""

    student: models.ForeignKey = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject: models.ForeignKey = models.ForeignKey(Subject, on_delete=models.CASCADE)
    test: models.FloatField = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    exam: models.FloatField = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['student', 'subject']
        indexes = [
            models.Index(fields=['student', 'subject']),
            models.Index(fields=['subject']),
        ]

    def __str__(self) -> str:
        return f"{self.student.admin.last_name}: {self.subject.name} (Test: {self.test}, Exam: {self.exam})"
