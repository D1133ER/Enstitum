"""
Factory Boy factories for generating test data.
"""

import factory
from django.db.models.signals import post_save
from django.contrib.auth import get_user_model
from main_app.models import (
    CustomUser, Session, Course, Subject,
    Student, Staff, Admin, StudentResult,
    Attendance, AttendanceReport
)

User = get_user_model()


@factory.django.mute_signals(post_save)
class UserFactory(factory.django.DjangoModelFactory):
    """Factory for CustomUser."""

    class Meta:
        model = CustomUser
        skip_postgeneration_save = True

    email = factory.Sequence(lambda n: f"user{n}@test.com")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    
    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        if not create:
            return
        self.set_password("testpass123")
        self.save()

    gender = factory.Iterator(["M", "F"])
    is_active = True
    privacy_consent = True


@factory.django.mute_signals(post_save)
class HodUserFactory(UserFactory):
    """Factory for HOD users."""

    user_type = "1"


@factory.django.mute_signals(post_save)
class StaffUserFactory(UserFactory):
    """Factory for Staff users."""

    user_type = "2"


@factory.django.mute_signals(post_save)
class StudentUserFactory(UserFactory):
    """Factory for Student users."""

    user_type = "3"


class SessionFactory(factory.django.DjangoModelFactory):
    """Factory for Session."""

    class Meta:
        model = Session

    start_year = factory.Faker("date_between", start_date="-2y", end_date="-1y")
    end_year = factory.Faker("date_between", start_date="-1y", end_date="now")


class CourseFactory(factory.django.DjangoModelFactory):
    """Factory for Course."""

    class Meta:
        model = Course

    name = factory.Iterator(["Computer Science", "Mathematics", "Physics", "Chemistry"])
    is_active = True


class StaffFactory(factory.django.DjangoModelFactory):
    """Factory for Staff profile."""

    class Meta:
        model = Staff

    admin = factory.SubFactory(StaffUserFactory)
    course = factory.SubFactory(CourseFactory)
    is_active = True


class StudentFactory(factory.django.DjangoModelFactory):
    """Factory for Student profile."""

    class Meta:
        model = Student

    admin = factory.SubFactory(StudentUserFactory)
    course = factory.SubFactory(CourseFactory)
    session = factory.SubFactory(SessionFactory)
    is_active = True


class SubjectFactory(factory.django.DjangoModelFactory):
    """Factory for Subject."""

    class Meta:
        model = Subject

    name = factory.Iterator(["Algorithms", "Database Systems", "Networks", "AI"])
    course = factory.SubFactory(CourseFactory)
    staff = factory.SubFactory(StaffFactory)
    is_active = True


class AttendanceFactory(factory.django.DjangoModelFactory):
    """Factory for Attendance."""

    class Meta:
        model = Attendance

    date = factory.Faker("date_this_year")
    session = factory.SubFactory(SessionFactory)
    subject = factory.SubFactory(SubjectFactory)
    is_active = True


class AttendanceReportFactory(factory.django.DjangoModelFactory):
    """Factory for AttendanceReport."""

    class Meta:
        model = AttendanceReport

    student = factory.SubFactory(StudentFactory)
    attendance = factory.SubFactory(AttendanceFactory)
    status = factory.Iterator([True, False])


class AdminFactory(factory.django.DjangoModelFactory):
    """Factory for Admin profile."""

    class Meta:
        model = Admin

    admin = factory.SubFactory(HodUserFactory)
    is_active = True


class StudentResultFactory(factory.django.DjangoModelFactory):
    """Factory for StudentResult."""

    class Meta:
        model = StudentResult

    student = factory.SubFactory(StudentFactory)
    subject = factory.SubFactory(SubjectFactory)
    test = factory.Faker("pyfloat", min_value=0, max_value=100, right_digits=2)
    exam = factory.Faker("pyfloat", min_value=0, max_value=100, right_digits=2)


# Convenience functions
def create_hod():
    """Create a HOD user with profile."""
    user = HodUserFactory()
    Admin.objects.create(admin=user)
    return user


def create_staff_with_subjects(course=None):
    """Create a Staff user with subjects."""
    if course is None:
        course = CourseFactory()
    staff_user = StaffUserFactory()
    staff = StaffFactory(admin=staff_user, course=course)
    SubjectFactory.create_batch(3, staff=staff, course=course)
    return staff


def create_student_with_results(course=None, session=None):
    """Create a Student with results and attendance."""
    if course is None:
        course = CourseFactory()
    if session is None:
        session = SessionFactory()
    student_user = StudentUserFactory()
    student = StudentFactory(admin=student_user, course=course, session=session)

    # Create some results
    subjects = SubjectFactory.create_batch(3, course=course)
    for subject in subjects:
        StudentResultFactory(student=student, subject=subject)

    return student
