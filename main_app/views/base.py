import json
import os
from typing import Any
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
try:
    from django_ratelimit.decorators import ratelimit
except ImportError:
    # Fallback if ratelimit not available
    def ratelimit(*args, **kwargs):
        def decorator(func):
            return func
        return decorator

from main_app.models import Attendance, Session, Subject


# Create your views here.


def login_page(request: Any) -> HttpResponse:
    if request.user.is_authenticated:
        if request.user.user_type == '1': # type: ignore
            return redirect(reverse("admin_home"))
        elif request.user.user_type == '2': # type: ignore
            return redirect(reverse("staff_home"))
        else:
            return redirect(reverse("student_home"))
    return render(request, 'main_app/login.html')


@ratelimit(key='ip', rate='5/5m', method='POST', block=False)
def doLogin(request: Any, **kwargs: Any) -> HttpResponse:
    if getattr(request, 'limited', False):
        messages.error(request, "Too many login attempts. Please wait 5 minutes.")
        return redirect("/")
    if request.method != 'POST':
        return HttpResponse("<h4>Denied</h4>")
    else:
        #Google recaptcha
        captcha_token = request.POST.get('g-recaptcha-response')
        captcha_url = "https://www.google.com/recaptcha/api/siteverify"
        captcha_key = os.environ.get('RECAPTCHA_SECRET_KEY')
        data = {
            'secret': captcha_key,
            'response': captcha_token
        }
        # Make request
        # try:
        #     captcha_server = requests.post(url=captcha_url, data=data)
        #     response = json.loads(captcha_server.text)
        #     if response['success'] == False:
        #         messages.error(request, 'Invalid Captcha. Try Again')
        #         return redirect('/')
        # except:
        #     messages.error(request, 'Captcha could not be verified. Try Again')
        #     return redirect('/')
        
        #Authenticate
        user = authenticate(request, username=request.POST.get('email'), password=request.POST.get('password'))
        if user is not None:
            login(request, user)
            if user.user_type == '1': # type: ignore
                return redirect(reverse("admin_home"))
            elif user.user_type == '2': # type: ignore
                return redirect(reverse("staff_home"))
            else:
                return redirect(reverse("student_home"))
        else:
            messages.error(request, "Invalid details")
            return redirect("/")



def logout_user(request: Any) -> HttpResponse:
    if request.user is not None:
        logout(request)
    return redirect("/")


@csrf_exempt
def get_attendance(request: Any) -> HttpResponse:
    subject_id = request.POST.get('subject')
    session_id = request.POST.get('session')
    try:
        subject = get_object_or_404(Subject, id=subject_id)
        session = get_object_or_404(Session, id=session_id)
        attendance = Attendance.objects.filter(subject=subject, session=session)
        attendance_list = []
        for attd in attendance:
            data = {
                    "id": attd.id, # type: ignore
                    "attendance_date": str(attd.date),
                    "session": attd.session.id
                    }
            attendance_list.append(data)
        return JsonResponse(json.dumps(attendance_list), safe=False)
    except Exception:
        return HttpResponse("False")


def showFirebaseJS(request: Any) -> HttpResponse:
    data = f"""
    // Give the service worker access to Firebase Messaging.
importScripts('https://www.gstatic.com/firebasejs/7.22.1/firebase-app.js');
importScripts('https://www.gstatic.com/firebasejs/7.22.1/firebase-messaging.js');

firebase.initializeApp({{
    apiKey: "{os.environ.get('FCM_API_KEY')}",
    authDomain: "{os.environ.get('FCM_AUTH_DOMAIN')}",
    databaseURL: "{os.environ.get('FCM_DATABASE_URL')}",
    projectId: "{os.environ.get('FCM_PROJECT_ID')}",
    storageBucket: "{os.environ.get('FCM_STORAGE_BUCKET')}",
    messagingSenderId: "{os.environ.get('FCM_MESSAGING_SENDER_ID')}",
    appId: "{os.environ.get('FCM_APP_ID')}",
    measurementId: "{os.environ.get('FCM_MEASUREMENT_ID')}"
}});

const messaging = firebase.messaging();
messaging.setBackgroundMessageHandler(function (payload) {{
    const notification = JSON.parse(payload);
    const notificationOption = {{
        body: notification.body,
        icon: notification.icon
    }}
    return self.registration.showNotification(payload.notification.title, notificationOption);
}});
    """
    return HttpResponse(data, content_type='application/javascript')
