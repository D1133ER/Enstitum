from django.test import TestCase, Client
from django.urls import reverse
from main_app.models import CustomUser, Admin, Staff, Student, Course, Session

class UserAuthTest(TestCase) :
    def setUp(self):
        self.client = Client()
        self.admin_email = "testadmin@test.com"
        self.password = "testpass123"
        self.admin_user = CustomUser.objects.create_superuser(
            email=self.admin_email, 
            password=self.password,
            user_type='1'
        )
        
    def test_admin_profile_signal(self):
        """Test that Admin profile is created via signals"""
        # Re-fetch from DB to be sure
        user = CustomUser.objects.get(email=self.admin_email)
        admin_profile = Admin.objects.filter(admin=user).exists()
        self.assertTrue(admin_profile)

class AccessControlTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.student_email = "student@test.com"
        self.student_user = CustomUser.objects.create_user(
            email=self.student_email,
            password="password",
            user_type='3'
        )
        # Ensure student profile exists
        self.assertTrue(Student.objects.filter(admin=self.student_user).exists())
        
        self.course = Course.objects.create(name="Computer Science")
        self.session = Session.objects.create(start_year="2023-01-01", end_year="2024-01-01")
        self.student_profile = self.student_user.student
        self.student_profile.course = self.course
        self.student_profile.session = self.session
        self.student_profile.save()

    def test_student_restricted_access(self):
        """Test that student cannot access HOD home"""
        login_success = self.client.login(username=self.student_email, password="password")
        self.assertTrue(login_success, "Student login failed")
        
        response = self.client.get(reverse('admin_home'), follow=True)
        # Check the URL instead of just content for redirect verification
        self.assertRedirects(response, reverse('student_home'))
        self.assertContains(response, "Student Hub") # This is the brand-text in sidebar_template.html for students
