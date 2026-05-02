import pytest
from main_app.services.result_service import ResultService
from main_app.services.staff_service import StaffService
from main_app.services.student_service import StudentService
from main_app.services.college_service import CollegeService
from main_app.models import StudentResult, Staff, Student, Course, Subject, Session
from tests.factories import StudentFactory, SubjectFactory, CourseFactory, StaffFactory, SessionFactory, StaffUserFactory

@pytest.mark.django_db
class TestResultService:
    # ... existing tests ...
    def test_update_result_new(self):
        student = StudentFactory()
        subject = SubjectFactory()
        result = ResultService.update_result(student.id, subject.id, 80.0, 90.0)
        assert result.test == 80.0
        assert result.exam == 90.0
        assert StudentResult.objects.count() == 1

    def test_update_result_existing(self):
        student = StudentFactory()
        subject = SubjectFactory()
        ResultService.update_result(student.id, subject.id, 50.0, 50.0)
        result = ResultService.update_result(student.id, subject.id, 85.0, 95.0)
        assert result.test == 85.0
        assert result.exam == 95.0
        assert StudentResult.objects.count() == 1

    def test_validate_scores_invalid(self):
        with pytest.raises(ValueError, match="Test score must be between 0 and 100"):
            ResultService.validate_scores(-1, 50)
        with pytest.raises(ValueError, match="Exam score must be between 0 and 100"):
            ResultService.validate_scores(50, 101)

    def test_get_student_result_with_subject(self):
        student = StudentFactory()
        subject1 = SubjectFactory()
        subject2 = SubjectFactory()
        ResultService.update_result(student.id, subject1.id, 80, 80)
        ResultService.update_result(student.id, subject2.id, 90, 90)
        
        results = ResultService.get_student_result(student.id, subject1.id)
        assert results.count() == 1
        assert results.first().subject == subject1

    def test_get_results_for_staff(self):
        staff = StaffFactory()
        subject = SubjectFactory(staff=staff)
        student = StudentFactory()
        ResultService.update_result(student.id, subject.id, 70, 70)
        
        results = ResultService.get_results_for_staff(staff)
        assert results.count() == 1
        assert results.first().subject == subject


@pytest.mark.django_db
class TestStaffService:
    def test_add_staff_success(self):
        course = CourseFactory()
        staff = StaffService.add_staff(
            email="staff@test.com",
            password="password123",
            first_name="John",
            last_name="Doe",
            address="123 St",
            gender="M",
            course=course
        )
        assert staff.admin.email == "staff@test.com"
        assert staff.course == course
        assert Staff.objects.count() == 1

    def test_update_staff_profile(self):
        staff = StaffFactory()
        StaffService.update_staff_profile(
            staff=staff,
            first_name="Jane",
            last_name="Smith",
            address="456 Rd",
            gender="F"
        )
        staff.admin.refresh_from_db()
        assert staff.admin.first_name == "Jane"
        assert staff.admin.last_name == "Smith"


@pytest.mark.django_db
class TestStudentService:
    def test_add_student_success(self):
        course = CourseFactory()
        session = SessionFactory()
        student = StudentService.add_student(
            email="student@test.com",
            password="password123",
            first_name="Alice",
            last_name="Wonder",
            address="789 Lane",
            gender="F",
            course=course,
            session=session
        )
        assert student.admin.email == "student@test.com"
        assert student.course == course
        assert student.session == session
        assert Student.objects.count() == 1


@pytest.mark.django_db
class TestCollegeService:
    def test_add_course(self):
        course = CollegeService.add_course(name="Computer Science")
        assert course.name == "Computer Science"
        assert Course.objects.count() == 1

    def test_add_subject(self):
        course = CourseFactory()
        staff = StaffFactory()
        subject = CollegeService.add_subject(name="Python", course=course, staff=staff)
        assert subject.name == "Python"
        assert subject.course == course
        assert subject.staff == staff
        assert Subject.objects.count() == 1

    def test_add_session(self):
        session = CollegeService.add_session(start_year="2024-01-01", end_year="2025-01-01")
        assert str(session.start_year) == "2024-01-01"
        assert str(session.end_year) == "2025-01-01"
        assert Session.objects.count() == 1
