import pandas as pd
from django.db import transaction

from .models import Assessment, Grade


def read_grade_csv(csv_file):
    if csv_file.size > 256_000:
        raise ValueError("Choose a CSV file of 256 KB or less.")

    try:
        table = pd.read_csv(
            csv_file,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig",
        )
    except (UnicodeDecodeError, pd.errors.EmptyDataError, pd.errors.ParserError):
        raise ValueError("Upload a readable UTF-8 CSV file.") from None

    if list(table.columns) != ["student_id", "points"]:
        raise ValueError("The first line must be student_id,points.")

    if not isinstance(table.index, pd.RangeIndex):
        raise ValueError("Each row must contain just a student ID and points.")

    if not 1 <= len(table) <= 200:
        raise ValueError("Include between 1 and 200 grade rows.")

    return table


def validate_grade_rows(table, assessment):
    enrollments = dict(
        assessment.section.enrollment_set.values_list("student__student_id", "pk")
    )
    seen_ids = set()
    valid_rows = []

    for row_number, row in enumerate(table.itertuples(index=False), start=1):
        student_id = row.student_id.strip()
        raw_points = row.points.strip()

        if student_id not in enrollments:
            raise ValueError(
                f"Data row {row_number}: student is not enrolled in this class."
            )

        if student_id in seen_ids:
            raise ValueError(
                f"Data row {row_number}: student ID {student_id} appears twice."
            )

        if not raw_points.isascii() or not raw_points.isdecimal() or len(raw_points) > 10:
            raise ValueError(f"Data row {row_number}: enter marks as a whole number.")

        points = int(raw_points)
        if points > assessment.max_points:
            raise ValueError(
                f"Data row {row_number}: marks cannot exceed {assessment.max_points}."
            )

        seen_ids.add(student_id)
        valid_rows.append(
            {
                "student_id": student_id,
                "enrollment_id": enrollments[student_id],
                "points": points,
            }
        )

    return valid_rows


@transaction.atomic
def save_grade_import(assessment_id, rows, *, teacher=None):
    assessments = Assessment.objects.select_for_update()

    if teacher is not None:
        assessments = assessments.filter(section__teacher=teacher)

    assessment = assessments.filter(pk=assessment_id).first()

    if assessment is None:
        raise ValueError(
            "This assessment is no longer available to you. Preview the CSV again."
        )

    table = pd.DataFrame(rows, columns=["student_id", "points"]).astype(str)
    checked_rows = validate_grade_rows(table, assessment)

    for row in checked_rows:
        Grade.objects.update_or_create(
            assessment=assessment,
            enrollment_id=row["enrollment_id"],
            defaults={"points": row["points"]},
        )

    return len(checked_rows)