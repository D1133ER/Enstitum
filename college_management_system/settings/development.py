"""
Development settings.
DO NOT use in production.
"""

import os
import dj_database_url
from .base import *

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-dev-key-change-in-prod')

# Allowed hosts for development
ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

# Database - PostgreSQL via Docker/Podman container
# Run the container first: docker-compose up -d db   OR   podman compose up -d db
_default_db_url = 'postgres://enstitum:enstitum123@localhost:5432/enstitum'
DATABASES = {
    'default': dj_database_url.config(
        default=os.environ.get('DATABASE_URL', _default_db_url),
        conn_max_age=60,
    )
}

# Password validation - more strict in dev for testing
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Logging - more verbose in development
LOGGING['loggers']['django']['level'] = 'DEBUG'
LOGGING['handlers']['console']['level'] = 'DEBUG'
