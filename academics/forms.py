from django import forms

from .models import Assessment, Attendance, Enrollment


class GradeUploadForm(forms.Form):
    assessment = forms.ModelChoiceField(
        queryset=Assessment.objects.none(),
        label="Assessment",
    )
    csv_file = forms.FileField(label="Grade CSV file")

    def __init__(self, *args, teacher=None, **kwargs):
        super().__init__(*args, **kwargs)

        assessments = Assessment.objects.select_related("section").order_by("title")

        if teacher is not None:
            assessments = assessments.filter(section__teacher=teacher)

        self.fields["assessment"].queryset = assessments

class TeacherAttendanceForm(forms.Form):
    enrollment = forms.ModelChoiceField(
        queryset=Enrollment.objects.none(),
        label="Student",
    )
    date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    status = forms.ChoiceField(choices=Attendance.Status.choices)

    def __init__(self, *args, section, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["enrollment"].queryset = (
            Enrollment.objects.filter(section=section)
            .select_related("student", "section")
            .order_by("student__full_name")
        )


class TeacherGradeForm(forms.Form):
    enrollment = forms.ModelChoiceField(
        queryset=Enrollment.objects.none(),
        label="Student",
    )
    points = forms.IntegerField(min_value=0, label="Points")

    def __init__(self, *args, assessment, **kwargs):
        super().__init__(*args, **kwargs)
        self.assessment = assessment
        self.fields["enrollment"].queryset = (
            Enrollment.objects.filter(section=assessment.section)
            .select_related("student", "section")
            .order_by("student__full_name")
        )

    def clean_points(self):
        points = self.cleaned_data["points"]
        if points > self.assessment.max_points:
            raise forms.ValidationError(
                f"Enter a score from 0 to {self.assessment.max_points}."
            )
        return points