from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Assessment, Enrollment, Grade, Section, Student


class StudentPortalTests(TestCase):
    def test_student_sees_grade_only_after_publication(self):
        account = get_user_model().objects.create_user(username="asha_test")
        student = Student.objects.create(
            user=account,
            student_id="0012",
            full_name="Asha Rao",
        )
        section = Section.objects.create(name="Math A", term="Term 1")
        enrollment = Enrollment.objects.create(student=student, section=section)
        quiz = Assessment.objects.create(
            section=section,
            title="Quiz 1",
            max_points=20,
            published=False,
        )
        Grade.objects.create(assessment=quiz, enrollment=enrollment, points=17)

        self.client.force_login(account)
        dashboard_url = reverse("student_dashboard")

        response = self.client.get(dashboard_url)
        self.assertContains(response, "No grades have been published yet.")
        self.assertNotContains(response, "17 / 20")

        quiz.published = True
        quiz.save(update_fields=["published"])

        response = self.client.get(dashboard_url)
        self.assertContains(response, "Quiz 1")
        self.assertContains(response, "17 / 20")