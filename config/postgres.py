from .settings import *

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "student_management",
        "USER": "student_app",
        "HOST": "127.0.0.1",
        "PORT": "5432",
    }
}
