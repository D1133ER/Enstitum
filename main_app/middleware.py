from django.utils.deprecation import MiddlewareMixin
from django.urls import reverse
from django.shortcuts import redirect


class LoginCheckMiddleWare(MiddlewareMixin):
    def process_view(self, request, view_func, view_args, view_kwargs):
        modulename = view_func.__module__
        user = request.user # Who is the current user ?
        if user.is_authenticated:
            if str(user.user_type) == '1':  # Is it the HOD/Admin
                if modulename == 'main_app.views.student':
                    return redirect(reverse('admin_home'))
            elif str(user.user_type) == '2':  #  Staff :-/ ?
                if modulename == 'main_app.views.student' or modulename == 'main_app.views.hod':
                    return redirect(reverse('staff_home'))
            elif str(user.user_type) == '3':  # ... or Student ?
                if modulename == 'main_app.views.hod' or modulename == 'main_app.views.staff':
                    return redirect(reverse('student_home'))
            else:  # None of the aforementioned ? Please take the user to login page
                return redirect(reverse('login_page'))
        else:
            if request.path == reverse('login_page') or modulename == 'django.contrib.auth.views' or modulename == 'main_app.views.base': # If the path is login or has anything to do with authentication, pass
                pass
            else:
                return redirect(reverse('login_page'))
