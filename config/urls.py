"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import TemplateView

from academics.views import (
    dashboard,
    student_dashboard,
    teacher_assessment,
    teacher_dashboard,
    teacher_section,
    upload_grades,
    teacher_upload_grades,
)


urlpatterns = [
    path('', TemplateView.as_view(template_name='academics/home.html'), name='home'),
    path("admin/", admin.site.urls),
    path("dashboard/", dashboard, name="dashboard"),
    path("grades/upload/", upload_grades, name="upload_grades"),
    path(
        "student/login/",
        LoginView.as_view(
            template_name="academics/student_login.html",
            next_page="/student/dashboard/",
        ),
        name="student_login",
    ),
    path("student/dashboard/", student_dashboard, name="student_dashboard"),
    path(
        "student/logout/",
        LogoutView.as_view(next_page="/student/login/"),
        name="student_logout",
    ),
    path(
        "teacher/login/",
        LoginView.as_view(
            template_name="academics/teacher_login.html",
            next_page="/teacher/dashboard/",
        ),
        name="teacher_login",
    ),
    path("teacher/dashboard/", teacher_dashboard, name="teacher_dashboard"),
    path(
        "teacher/sections/<int:section_id>/",
        teacher_section,
        name="teacher_section",
    ),
    path(
        "teacher/assessments/<int:assessment_id>/",
        teacher_assessment,
        name="teacher_assessment",
    ),
    path(
        "teacher/logout/",
        LogoutView.as_view(next_page="/teacher/login/"),
        name="teacher_logout",
    ),
    path(
        "teacher/grades/upload/",
        teacher_upload_grades,
        name="teacher_upload_grades",
    ),
]