from collections.abc import Sequence
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import GRADE_POINTS
from app.models.course import Course
from app.models.course_allowed_department import CourseAllowedDepartment
from app.models.enrollment import Enrollment
from app.models.semester import Semester
from app.models.student import Student


def _gpa_from_rows(rows: Sequence[Any]) -> float:
    """Compute GPA from (grade, effective_credits) pairs. Returns 0.0 if no graded courses."""
    total_points = 0.0
    total_credits = 0
    for grade, credits in rows:
        if grade in GRADE_POINTS:
            total_points += GRADE_POINTS[grade] * credits
            total_credits += credits
    return round(total_points / total_credits, 2) if total_credits else 0.0


def _effective_credits():
    """SQLAlchemy expression: credits_override if set, otherwise course default."""
    return func.coalesce(CourseAllowedDepartment.credits_override, Course.credits)


def _base_query(student_id: int):
    """Enrollment rows joined with course, dept override, filtered to this student."""
    return (
        select(Enrollment.grade, _effective_credits().label("credits"))
        .join(Course, Course.id == Enrollment.course_id)
        .join(
            CourseAllowedDepartment,
            (CourseAllowedDepartment.course_id == Enrollment.course_id)
            & (
                CourseAllowedDepartment.department_id
                == select(Student.department_id)
                .where(Student.id == student_id)
                .scalar_subquery()
            ),
        )
        .where(
            Enrollment.student_id == student_id,
            Enrollment.grade.isnot(None),
            Enrollment.grade.notin_(["W", "I"]),
        )
    )


async def calculate_cumulative_gpa(db: AsyncSession, student_id: int) -> float:
    """GPA across all graded, non-withdrawn/incomplete enrollments."""
    result = await db.execute(_base_query(student_id))
    return _gpa_from_rows(result.all())


async def calculate_semester_gpa(
    db: AsyncSession, student_id: int, semester_id: int
) -> float:
    """GPA for a specific semester."""
    result = await db.execute(
        _base_query(student_id).where(Enrollment.semester_id == semester_id)
    )
    return _gpa_from_rows(result.all())


async def get_transcript(db: AsyncSession, student_id: int) -> dict[str, Any]:
    """Full academic transcript grouped by semester."""
    dept_sq = select(Student.department_id).where(Student.id == student_id).scalar_subquery()

    result = await db.execute(
        select(Enrollment, Course, Semester, _effective_credits().label("eff_credits"))
        .join(Course, Course.id == Enrollment.course_id)
        .join(Semester, Semester.id == Enrollment.semester_id)
        .join(
            CourseAllowedDepartment,
            (CourseAllowedDepartment.course_id == Enrollment.course_id)
            & (CourseAllowedDepartment.department_id == dept_sq),
        )
        .where(Enrollment.student_id == student_id)
        .order_by(Semester.start_date, Course.code)
    )
    rows = result.all()

    semesters: dict[int, dict[str, Any]] = {}
    for enrollment, course, semester, eff_credits in rows:
        if semester.id not in semesters:
            semesters[semester.id] = {
                "semester_id": semester.id,
                "semester_name": semester.name,
                "courses": [],
            }
        semesters[semester.id]["courses"].append(
            {
                "enrollment_id": enrollment.id,
                "course_id": course.id,
                "course_code": course.code,
                "course_name": course.name,
                "credits": eff_credits,
                "status": enrollment.status,
                "grade": enrollment.grade,
                "grade_date": enrollment.grade_date,
            }
        )

    semester_list = list(semesters.values())
    for sem in semester_list:
        graded = [
            (c["grade"], c["credits"])
            for c in sem["courses"]
            if c["grade"] and c["grade"] not in ("W", "I")
        ]
        sem["semester_gpa"] = _gpa_from_rows(graded)
        sem["semester_credits"] = sum(
            c["credits"] for c in sem["courses"] if c["grade"] in GRADE_POINTS
        )

    cumulative_gpa = await calculate_cumulative_gpa(db, student_id)
    total_credits_earned = sum(
        c["credits"]
        for sem in semester_list
        for c in sem["courses"]
        if c["grade"] in GRADE_POINTS
    )

    return {
        "student_id": student_id,
        "cumulative_gpa": cumulative_gpa,
        "total_credits_earned": total_credits_earned,
        "semesters": semester_list,
    }
