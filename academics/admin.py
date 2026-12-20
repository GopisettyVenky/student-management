from django.contrib import admin

from .models import Assessment, Attendance, Enrollment, Grade, Section, Student

admin.site.register(Student)
admin.site.register(Section)
admin.site.register(Enrollment)
admin.site.register(Assessment)
admin.site.register(Grade)
admin.site.register(Attendance)

admin.site.login_template = "academics/staff_login.html"
