from typing import Any
from django import forms
from django.forms.widgets import DateInput

from .models import (
    Admin, Course, CustomUser, FeedbackStaff, FeedbackStudent,
    LeaveReportStaff, LeaveReportStudent, Session, Staff,
    Student, StudentResult, Subject
)


class FormSettings(forms.ModelForm):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(FormSettings, self).__init__(*args, **kwargs)
        # Here make some changes such as:
        for field in self.visible_fields():
            field.field.widget.attrs['class'] = 'form-control'


class CustomUserForm(FormSettings):
    email = forms.EmailField(required=True)
    gender = forms.ChoiceField(choices=[('M', 'Male'), ('F', 'Female')])
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    address = forms.CharField(widget=forms.Textarea, required=False)
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    profile_pic = forms.ImageField(required=False)

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(CustomUserForm, self).__init__(*args, **kwargs)

        # Handle instance - for Student/Staff/Admin, get the related CustomUser
        instance = kwargs.get('instance')
        if instance:
            # Determine if this is a Student, Staff, Admin or CustomUser
            if hasattr(instance, 'admin'):
                # This is Student, Staff, or Admin - get the related CustomUser
                custom_user = instance.admin
            else:
                # This is CustomUser directly
                custom_user = instance

            self.fields['password'].required = False
            self.fields['confirm_password'].required = False
            for field in ['first_name', 'last_name', 'email', 'gender', 'address', 'profile_pic']:
                self.fields[field].initial = getattr(custom_user, field, None)
            if custom_user.pk is not None:
                self.fields['password'].widget.attrs['placeholder'] = "Fill this only if you wish to update password"

    def clean_email(self) -> str:
        formEmail: str = self.cleaned_data['email'].lower()
        if self.instance.pk is None:  # Insert
            if CustomUser.objects.filter(email=formEmail).exists():
                raise forms.ValidationError(
                    "The given email is already registered")
        else:  # Update
            # If the instance is Staff or Student, we need to check the related CustomUser
            user_pk = self.instance.pk
            if hasattr(self.instance, 'admin'):
                user_pk = self.instance.admin.pk

            if CustomUser.objects.filter(email=formEmail).exclude(pk=user_pk).exists():
                raise forms.ValidationError("The given email is already registered")

        return formEmail

    def clean(self) -> dict[str, Any]:
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password or confirm_password:
            if password != confirm_password:
                raise forms.ValidationError("Passwords do not match")
        
        return cleaned_data

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'gender', 'password', 'confirm_password', 'profile_pic', 'address']


class StudentForm(CustomUserForm):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(StudentForm, self).__init__(*args, **kwargs)

    class Meta(CustomUserForm.Meta):
        model = Student  # type: ignore
        fields = CustomUserForm.Meta.fields + ['course', 'session']


class AdminForm(CustomUserForm):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(AdminForm, self).__init__(*args, **kwargs)

    class Meta(CustomUserForm.Meta):
        model = Admin  # type: ignore
        fields = CustomUserForm.Meta.fields


class StaffForm(CustomUserForm):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(StaffForm, self).__init__(*args, **kwargs)

    class Meta(CustomUserForm.Meta):
        model = Staff  # type: ignore
        fields = CustomUserForm.Meta.fields + ['course']


class CourseForm(FormSettings):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(CourseForm, self).__init__(*args, **kwargs)

    class Meta:
        fields = ['name']
        model = Course


class SubjectForm(FormSettings):

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(
SubjectForm, self).__init__(*args, **kwargs)

    class Meta:
        model = Subject
        fields = ['name', 'staff', 'course']


class SessionForm(FormSettings):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(
SessionForm, self).__init__(*args, **kwargs)

    class Meta:
        model = Session
        fields = '__all__'
        widgets = {
            'start_year': DateInput(attrs={'type': 'date'}),
            'end_year': DateInput(attrs={'type': 'date'}),
        }


class LeaveReportStaffForm(FormSettings):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(
LeaveReportStaffForm, self).__init__(*args, **kwargs)

    class Meta:
        model = LeaveReportStaff
        fields = ['date', 'message']
        widgets = {
            'date': DateInput(attrs={'type': 'date'}),
        }


class FeedbackStaffForm(FormSettings):

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(
FeedbackStaffForm, self).__init__(*args, **kwargs)

    class Meta:
        model = FeedbackStaff
        fields = ['feedback']


class LeaveReportStudentForm(FormSettings):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(
LeaveReportStudentForm, self).__init__(*args, **kwargs)

    class Meta:
        model = LeaveReportStudent
        fields = ['date', 'message']
        widgets = {
            'date': DateInput(attrs={'type': 'date'}),
        }


class FeedbackStudentForm(FormSettings):

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(
FeedbackStudentForm, self).__init__(*args, **kwargs)

    class Meta:
        model = FeedbackStudent
        fields = ['feedback']


class StudentEditForm(CustomUserForm):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(
StudentEditForm, self).__init__(*args, **kwargs)

    class Meta(CustomUserForm.Meta):
        model = Student  # type: ignore
        fields = CustomUserForm.Meta.fields


class StaffEditForm(CustomUserForm):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(
StaffEditForm, self).__init__(*args, **kwargs)

    class Meta(CustomUserForm.Meta):
        model = Staff  # type: ignore
        fields = CustomUserForm.Meta.fields


class EditResultForm(FormSettings):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super(
EditResultForm, self).__init__(*args, **kwargs)

    class Meta:
        model = StudentResult
        fields = ['subject', 'student', 'test', 'exam']
