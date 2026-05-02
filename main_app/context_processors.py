import os

def context_env(request):
    return {
        'FCM_API_KEY': os.environ.get('FCM_API_KEY'),
        'FCM_AUTH_DOMAIN': os.environ.get('FCM_AUTH_DOMAIN'),
        'FCM_DATABASE_URL': os.environ.get('FCM_DATABASE_URL'),
        'FCM_PROJECT_ID': os.environ.get('FCM_PROJECT_ID'),
        'FCM_STORAGE_BUCKET': os.environ.get('FCM_STORAGE_BUCKET'),
        'FCM_MESSAGING_SENDER_ID': os.environ.get('FCM_MESSAGING_SENDER_ID'),
        'FCM_APP_ID': os.environ.get('FCM_APP_ID'),
        'FCM_MEASUREMENT_ID': os.environ.get('FCM_MEASUREMENT_ID'),
        'RECAPTCHA_SITE_KEY': os.environ.get('RECAPTCHA_SITE_KEY'),
    }
