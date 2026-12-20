import os

import django

django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

password = os.environ.get("DEMO_ADMIN_PASSWORD")
if password:
    users = get_user_model().objects
    username = "demo_admin"
    if not users.filter(username=username).exists():
        validate_password(password, user=get_user_model()(username=username))
        users.create_superuser(username=username, password=password)
