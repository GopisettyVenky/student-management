from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Assessment, Enrollment, Grade, Section, Student


class TeacherCsvImportTests(TestCase):
    def test_teacher_can_preview_and_confirm_a_grade_update(self):
        teacher = get_user_model().objects.create_user(username="math_teacher")
        section = Section.objects.create(
            name="Math A",
            term="Term 1",
            teacher=teacher,
        )
        student = Student.objects.create(student_id="0013", full_name="Ravi Das")
        enrollment = Enrollment.objects.create(student=student, section=section)
        quiz = Assessment.objects.create(
            section=section,
            title="Quiz 1",
            max_points=20,
        )
        grade = Grade.objects.create(
            assessment=quiz,
            enrollment=enrollment,
            points=19,
        )

        self.client.force_login(teacher)
        upload_url = reverse("teacher_upload_grades")
        csv_file = SimpleUploadedFile(
            "grades.csv",
            b"student_id,points\n0013,18\n",
            content_type="text/csv",
        )

        preview = self.client.post(
            upload_url,
            {"assessment": quiz.pk, "csv_file": csv_file},
        )
        self.assertContains(preview, "CSV Preview")
        grade.refresh_from_db()
        self.assertEqual(grade.points, 19)

        confirmation = self.client.post(
            upload_url,
            {
                "action": "confirm",
                "preview_token": preview.context["preview_token"],
            },
            follow=True,
        )
        self.assertContains(confirmation, "Imported 1 grade(s).")
        grade.refresh_from_db()
        self.assertEqual(grade.points, 18)
        self.assertEqual(Grade.objects.filter(assessment=quiz).count(), 1)