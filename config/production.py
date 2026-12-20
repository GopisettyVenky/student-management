import os

import dj_database_url

from .settings import *

DEBUG = False
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
domain = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
ALLOWED_HOSTS = [domain] if domain else []
CSRF_TRUSTED_ORIGINS = [f"https://{domain}"] if domain else []
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
DATABASES = {
    "default": dj_database_url.parse(
        os.environ.get("NEON_DATABASE_URL") or os.environ["DATABASE_URL"]
    )
}
STATIC_ROOT = BASE_DIR / "staticfiles"
MIDDLEWARE = [
    *MIDDLEWARE[:1],
    "whitenoise.middleware.WhiteNoiseMiddleware",
    *MIDDLEWARE[1:],
]
