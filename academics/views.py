from secrets import token_urlsafe

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .analytics import summarize_scores
from .forms import GradeUploadForm, TeacherAttendanceForm, TeacherGradeForm
from .grade_import import read_grade_csv, save_grade_import, validate_grade_rows
from .models import Assessment, Attendance, Grade, Section, Student


@staff_member_required
def dashboard(request):
    students = Student.objects.order_by("full_name")
    assessments = Assessment.objects.select_related("section").order_by("title")
    quiz_results = []

    for assessment in assessments:
        points = assessment.grade_set.values_list("points", flat=True)
        quiz_results.append(
            {
                "assessment": assessment,
                "summary": summarize_scores(points, assessment.max_points),
            }
        )

    attendance_records = Attendance.objects.select_related(
        "enrollment__student",
        "enrollment__section",
    ).order_by("-date", "enrollment__student__full_name")

    return render(
        request,
        "academics/dashboard.html",
        {
            "student_count": students.count(),
            "students": students,
            "quiz_results": quiz_results,
            "attendance_records": attendance_records,
        },
    )


@staff_member_required
def upload_grades(request):
    return grade_upload_page(
        request,
        page_name="upload_grades",
        dashboard_name="dashboard",
    )


@login_required(login_url="teacher_login")
def teacher_upload_grades(request):
    return grade_upload_page(
        request,
        page_name="teacher_upload_grades",
        dashboard_name="teacher_dashboard",
        teacher=request.user,
    )


def grade_upload_page(request, *, page_name, dashboard_name, teacher=None):
    session_key = f"pending_grade_import_{page_name}"

    if request.method == "POST" and request.POST.get("action") == "confirm":
        return confirm_grade_import(
            request,
            session_key=session_key,
            page_name=page_name,
            teacher=teacher,
        )

    preview_rows = []
    preview_token = ""
    form = GradeUploadForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
        teacher=teacher,
    )

    if request.method == "POST":
        request.session.pop(session_key, None)

        if form.is_valid():
            assessment = form.cleaned_data["assessment"]

            try:
                table = read_grade_csv(form.cleaned_data["csv_file"])
                preview_rows = validate_grade_rows(table, assessment)
            except ValueError as error:
                form.add_error("csv_file", str(error))
            else:
                preview_token = token_urlsafe(16)
                request.session[session_key] = {
                    "token": preview_token,
                    "assessment_id": assessment.pk,
                    "rows": preview_rows,
                }

    return render(
        request,
        "academics/upload_grades.html",
        {
            "form": form,
            "preview_rows": preview_rows,
            "preview_token": preview_token,
            "dashboard_name": dashboard_name,
        },
    )


def confirm_grade_import(request, *, session_key, page_name, teacher):
    pending = request.session.get(session_key)
    submitted_token = request.POST.get("preview_token", "")

    if not pending or not submitted_token or pending["token"] != submitted_token:
        messages.error(
            request,
            "This preview is no longer current. Preview the CSV again.",
        )
        return redirect(page_name)

    try:
        count = save_grade_import(
            pending["assessment_id"],
            pending["rows"],
            teacher=teacher,
        )
    except ValueError as error:
        messages.error(request, str(error))
    else:
        messages.success(request, f"Imported {count} grade(s).")

    request.session.pop(session_key, None)
    return redirect(page_name)


@login_required(login_url="student_login")
def student_dashboard(request):
    student = get_object_or_404(Student, user=request.user)

    attendance_records = (
        Attendance.objects.filter(enrollment__student=student)
        .select_related("enrollment__section")
        .order_by("-date", "enrollment__section__name")
    )

    published_grades = (
        Grade.objects.filter(
            enrollment__student=student,
            assessment__published=True,
        )
        .select_related("assessment__section")
        .order_by("assessment__section__name", "assessment__title")
    )

    return render(
        request,
        "academics/student_dashboard.html",
        {
            "student": student,
            "attendance_records": attendance_records,
            "published_grades": published_grades,
        },
    )


@login_required(login_url="teacher_login")
def teacher_dashboard(request):
    sections = Section.objects.filter(teacher=request.user).order_by("name")

    return render(
        request,
        "academics/teacher_dashboard.html",
        {"sections": sections},
    )


@login_required(login_url="teacher_login")
def teacher_section(request, section_id):
    section = get_object_or_404(Section, pk=section_id, teacher=request.user)

    if request.method == "POST":
        form = TeacherAttendanceForm(request.POST, section=section)

        if form.is_valid():
            Attendance.objects.update_or_create(
                enrollment=form.cleaned_data["enrollment"],
                date=form.cleaned_data["date"],
                defaults={"status": form.cleaned_data["status"]},
            )
            messages.success(request, "Attendance saved.")
            return redirect("teacher_section", section_id=section.pk)
    else:
        form = TeacherAttendanceForm(section=section)

    enrollments = section.enrollment_set.select_related("student").order_by(
        "student__full_name"
    )

    return render(
        request,
        "academics/teacher_section.html",
        {
            "section": section,
            "enrollments": enrollments,
            "form": form,
        },
    )


@login_required(login_url="teacher_login")
def teacher_assessment(request, assessment_id):
    assessment = get_object_or_404(
        Assessment.objects.select_related("section"),
        pk=assessment_id,
        section__teacher=request.user,
    )

    if request.method == "POST":
        action = request.POST.get("action")

        if action in ("publish", "unpublish"):
            assessment.published = action == "publish"
            assessment.save(update_fields=["published"])

            if assessment.published:
                messages.success(request, "Grades published.")
            else:
                messages.success(request, "Grades unpublished.")

            return redirect("teacher_assessment", assessment_id=assessment.pk)

        form = TeacherGradeForm(request.POST, assessment=assessment)

        if form.is_valid():
            Grade.objects.update_or_create(
                assessment=assessment,
                enrollment=form.cleaned_data["enrollment"],
                defaults={"points": form.cleaned_data["points"]},
            )
            messages.success(request, "Grade saved.")
            return redirect("teacher_assessment", assessment_id=assessment.pk)
    else:
        form = TeacherGradeForm(assessment=assessment)

    grades = assessment.grade_set.select_related("enrollment__student").order_by(
        "enrollment__student__full_name"
    )

    return render(
        request,
        "academics/teacher_assessment.html",
        {"assessment": assessment, "form": form, "grades": grades},
    )