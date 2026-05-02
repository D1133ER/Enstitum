"""
Settings module that imports the appropriate configuration based on ENVIRONMENT variable.
Defaults to 'development' if not set.
"""

import os

environment = os.environ.get('ENVIRONMENT', 'development').lower()

if environment == 'production':
    from .production import *
else:
    from .development import *

