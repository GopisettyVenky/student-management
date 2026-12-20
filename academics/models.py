from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Student(models.Model):
    student_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=120)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )

    def __str__(self):
        return f"{self.student_id} - {self.full_name}"


class Section(models.Model):
    name = models.CharField(max_length=100)
    term = models.CharField(max_length=30)
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="sections_taught",
    )

    def __str__(self):
        return f"{self.name} ({self.term})"

class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.PROTECT)
    section = models.ForeignKey(Section, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "section"],
                name="unique_student_section",
            )
        ]

    def __str__(self):
        return f"{self.student} in {self.section}"


class Assessment(models.Model):
    section = models.ForeignKey(Section, on_delete=models.PROTECT)
    title = models.CharField(max_length=100)
    max_points = models.PositiveIntegerField(default=100)
    published = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(max_points__gt=0),
                name="assessment_max_points_gt_zero",
            )
        ]

    def __str__(self):
        return f"{self.section} - {self.title}"


class Grade(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.PROTECT)
    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT)
    points = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "enrollment"],
                name="unique_grade_per_assessment",
            )
        ]

    def clean(self):
        super().clean()

        if not self.assessment_id or not self.enrollment_id:
            return

        if self.assessment.section_id != self.enrollment.section_id:
            raise ValidationError(
                {"enrollment": "Choose a student enrolled in the quiz's class."}
            )

        if self.points is not None and self.points > self.assessment.max_points:
            raise ValidationError(
                {"points": "Marks cannot exceed the maximum for this quiz."}
            )

    def __str__(self):
        return f"{self.enrollment.student} - {self.assessment.title}: {self.points}"


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"
        LATE = "late", "Late"

    enrollment = models.ForeignKey(Enrollment, on_delete=models.PROTECT)
    date = models.DateField()
    status = models.CharField(max_length=7, choices=Status.choices)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "date"],
                name="unique_attendance_per_enrollment_date",
            )
        ]

    def __str__(self):
        return f"{self.enrollment} - {self.date} - {self.get_status_display()}"