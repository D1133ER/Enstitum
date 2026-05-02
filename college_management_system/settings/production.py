"""
Production settings.
"""

import os
import dj_database_url
from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    raise ValueError("SECRET_KEY must be set in environment variables")

# Allowed hosts - must be configured properly
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')
if not ALLOWED_HOSTS or ALLOWED_HOSTS == ['']:
    raise ValueError("ALLOWED_HOSTS must be set in production")

# Database - use dj_database_url for production
prod_db = dj_database_url.config(default=os.environ.get('DATABASE_URL'), conn_max_age=60)
if not prod_db:
    raise ValueError("DATABASE_URL must be set in production")
DATABASES = {'default': prod_db}

# Security settings for production
SECURE_SSL_REDIRECT = os.environ.get('SECURE_SSL_REDIRECT', 'true').lower() == 'true'
SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', 'true').lower() == 'true'
CSRF_COOKIE_SECURE = os.environ.get('CSRF_COOKIE_SECURE', 'true').lower() == 'true'
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True

# Enforce CSP in production; disable report-only mode
CONTENT_SECURITY_POLICY = {'DIRECTIVES': _CSP_DIRECTIVES}
CONTENT_SECURITY_POLICY_REPORT_ONLY = None

# Session security
SESSION_COOKIE_AGE = 3600
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_HTTPONLY = True

# Email settings for production
EMAIL_BACKEND = os.environ.get('EMAIL_BACKEND', 'django.core.mail.backends.smtp.EmailBackend')

# Redis cache for production
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/1"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "CONNECTION_POOL_KWARGS": {"max_connections": 100},
        },
    }
}

# Connection pooling is already set in dj_database_url.config()

# Sentry integration (optional - only if SENTRY_DSN is set)
SENTRY_DSN = os.environ.get("SENTRY_DSN")
if SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[DjangoIntegration()],
        environment="production",
        traces_sample_rate=1.0,
        send_default_pii=False
    )

# Celery configuration
CELERY_BROKER_URL = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/2")
CELERY_RESULT_BACKEND = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/2")
CELERY_TIMEZONE = TIME_ZONE

# Prometheus monitoring (optional - only if PROMETHEUS_ENABLED is set)
if os.environ.get('PROMETHEUS_ENABLED') == 'true':
    INSTALLED_APPS += ['django_prometheus']
    MIDDLEWARE = ['django_prometheus.middleware.PrometheusBeforeMiddleware'] + MIDDLEWARE + ['django_prometheus.middleware.PrometheusAfterMiddleware']
    if 'ENGINE' in DATABASES['default']:
        DATABASES['default']['ENGINE'] = 'django_prometheus.db.backends.postgresql'
    CACHES['default']['BACKEND'] = 'django_prometheus.cache.backends.redis.RedisCache'
