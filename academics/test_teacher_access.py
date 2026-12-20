from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Section


class TeacherAccessTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.teacher = users.create_user(username="math_teacher")
        self.other_teacher = users.create_user(username="science_teacher")

        section = Section.objects.create(
            name="Math A",
            term="Term 1",
            teacher=self.teacher,
        )
        self.class_url = reverse(
            "teacher_section",
            kwargs={"section_id": section.pk},
        )

    def test_assigned_teacher_can_open_class(self):
        self.client.force_login(self.teacher)

        response = self.client.get(self.class_url)

        self.assertContains(response, "Math A (Term 1)")

    def test_unassigned_teacher_gets_404(self):
        self.client.force_login(self.other_teacher)

        response = self.client.get(self.class_url)

        self.assertEqual(response.status_code, 404)