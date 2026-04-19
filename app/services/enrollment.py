from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import (
    GPA_HIGH_THRESHOLD,
    MAX_CREDITS_HIGH_GPA,
    MAX_CREDITS_STANDARD,
    PASSING_GRADES,
)
from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.pagination import PaginationParams
from app.models.course import Course
from app.models.course_allowed_department import CourseAllowedDepartment
from app.models.course_prerequisite import CoursePrerequisite
from app.models.enrollment import Enrollment
from app.models.section import Section
from app.models.section_enrollment import SectionEnrollment
from app.models.semester import Semester
from app.models.student import Student
from app.schemas.enrollment import (
    AssignGradeRequest,
    BulkEnrollmentRequest,
    BulkEnrollmentResponse,
    EnrollmentCreate,
)
from app.services.gpa import calculate_cumulative_gpa


# ── Private helpers ───────────────────────────────────────────────────────────

async def _get_enrollment(db: AsyncSession, enrollment_id: int) -> Enrollment:
    result = await db.execute(
        select(Enrollment).where(Enrollment.id == enrollment_id)
    )
    enrollment = result.scalar_one_or_none()
    if not enrollment:
        raise NotFoundException(f"Enrollment with id {enrollment_id} not found")
    return enrollment


async def _attach_sections(
    db: AsyncSession, enrollment: Enrollment, section_ids: list[int]
) -> None:
    """Validate and attach section records to an enrollment (already flushed, so enrollment.id exists)."""
    if not section_ids:
        return

    for section_id in section_ids:
        sec_result = await db.execute(
            select(Section).where(Section.id == section_id, Section.is_active.is_(True))
        )
        section = sec_result.scalar_one_or_none()
        if not section:
            raise NotFoundException(f"Section with id {section_id} not found")
        if section.course_id != enrollment.course_id:
            raise BadRequestException(
                f"Section {section_id} belongs to course {section.course_id}, "
                f"not course {enrollment.course_id}"
            )
        if section.semester_id != enrollment.semester_id:
            raise BadRequestException(
                f"Section {section_id} belongs to semester {section.semester_id}, "
                f"not semester {enrollment.semester_id}"
            )

        db.add(SectionEnrollment(
            enrollment_id=enrollment.id,
            section_id=section_id,
        ))


async def _validate_and_create(
    db: AsyncSession, data: EnrollmentCreate, commit: bool = True
) -> Enrollment:
    """Full 12-validation pipeline. When commit=False, caller handles commit (bulk)."""

    # 1. Student exists and is active
    stu_result = await db.execute(
        select(Student).where(Student.id == data.student_id)
    )
    student = stu_result.scalar_one_or_none()
    if not student:
        raise NotFoundException(f"Student with id {data.student_id} not found")
    if student.enrollment_status != "active":
        raise BadRequestException(
            f"Student {data.student_id} is not active (status: {student.enrollment_status})"
        )

    # 2. Course exists and is active
    course_result = await db.execute(
        select(Course).where(Course.id == data.course_id, Course.is_active.is_(True))
    )
    course = course_result.scalar_one_or_none()
    if not course:
        raise NotFoundException(f"Course with id {data.course_id} not found")

    # 3. Semester exists
    sem_result = await db.execute(
        select(Semester).where(Semester.id == data.semester_id)
    )
    if not sem_result.scalar_one_or_none():
        raise NotFoundException(f"Semester with id {data.semester_id} not found")

    # 4. Course allowed for student's department
    allowed_result = await db.execute(
        select(CourseAllowedDepartment).where(
            CourseAllowedDepartment.course_id == data.course_id,
            CourseAllowedDepartment.department_id == student.department_id,
        )
    )
    if not allowed_result.scalar_one_or_none():
        raise BadRequestException(
            f"Course {data.course_id} is not offered to department {student.department_id}"
        )

    # 5. Not already enrolled in same course+semester
    dup_result = await db.execute(
        select(Enrollment).where(
            Enrollment.student_id == data.student_id,
            Enrollment.course_id == data.course_id,
            Enrollment.semester_id == data.semester_id,
        )
    )
    if dup_result.scalar_one_or_none():
        raise ConflictException(
            f"Student {data.student_id} is already enrolled in course {data.course_id} "
            f"for semester {data.semester_id}"
        )

    # 6. Prerequisites satisfied — all direct prerequisites must have a passing grade
    prereqs_result = await db.execute(
        select(CoursePrerequisite.prerequisite_id).where(
            CoursePrerequisite.course_id == data.course_id
        )
    )
    prereq_ids = [row[0] for row in prereqs_result.all()]
    if prereq_ids:
        passed_result = await db.execute(
            select(Enrollment.course_id).where(
                Enrollment.student_id == data.student_id,
                Enrollment.course_id.in_(prereq_ids),
                Enrollment.grade.in_(PASSING_GRADES),
            )
        )
        passed_ids = {row[0] for row in passed_result.all()}
        missing = set(prereq_ids) - passed_ids
        if missing:
            raise BadRequestException(
                f"Prerequisites not satisfied. Missing course ids: {sorted(missing)}"
            )

    # 7. Credit load limit for this semester (depends on cumulative GPA)
    cum_gpa = await calculate_cumulative_gpa(db, data.student_id)
    max_credits = MAX_CREDITS_HIGH_GPA if cum_gpa >= GPA_HIGH_THRESHOLD else MAX_CREDITS_STANDARD

    current_credits_result = await db.execute(
        select(func.sum(Course.credits))
        .join(Enrollment, Enrollment.course_id == Course.id)
        .where(
            Enrollment.student_id == data.student_id,
            Enrollment.semester_id == data.semester_id,
            Enrollment.status.in_(["active", "completed"]),
        )
    )
    current_credits = current_credits_result.scalar_one() or 0
    if current_credits + course.credits > max_credits:
        raise BadRequestException(
            f"Adding {course.credits} credits would exceed the semester limit "
            f"({current_credits + course.credits} > {max_credits}). "
            f"Current cumulative GPA: {cum_gpa}"
        )

    # 8. Create enrollment
    enrollment = Enrollment(
        student_id=data.student_id,
        course_id=data.course_id,
        semester_id=data.semester_id,
        enrollment_date=data.enrollment_date,
        status="active",
    )
    db.add(enrollment)
    await db.flush()  # get enrollment.id before creating section_enrollments

    # 9. Attach sections (validates each section belongs to this course+semester)
    await _attach_sections(db, enrollment, data.section_ids)

    if commit:
        await db.commit()
        await db.refresh(enrollment)

    return enrollment


# ── CRUD ──────────────────────────────────────────────────────────────────────

async def create_enrollment(db: AsyncSession, data: EnrollmentCreate) -> Enrollment:
    return await _validate_and_create(db, data, commit=True)


async def get_enrollment(db: AsyncSession, enrollment_id: int) -> Enrollment:
    return await _get_enrollment(db, enrollment_id)


async def list_enrollments(
    db: AsyncSession,
    pagination: PaginationParams,
    student_id: int | None = None,
    course_id: int | None = None,
    semester_id: int | None = None,
    status: str | None = None,
) -> tuple[list[Enrollment], int]:
    q = select(Enrollment)

    if student_id is not None:
        q = q.where(Enrollment.student_id == student_id)
    if course_id is not None:
        q = q.where(Enrollment.course_id == course_id)
    if semester_id is not None:
        q = q.where(Enrollment.semester_id == semester_id)
    if status is not None:
        q = q.where(Enrollment.status == status)

    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    rows = await db.execute(q.offset(pagination.offset).limit(pagination.size))
    enrollments = list(rows.scalars().all())
    return enrollments, total


async def drop_enrollment(db: AsyncSession, enrollment_id: int) -> None:
    enrollment = await _get_enrollment(db, enrollment_id)
    if enrollment.status != "active":
        raise BadRequestException(
            f"Cannot drop enrollment with status '{enrollment.status}'"
        )
    enrollment.status = "dropped"
    # section_enrollments are deleted via cascade on the relationship
    for se in enrollment.section_enrollments:
        await db.delete(se)
    await db.commit()


async def assign_grade(
    db: AsyncSession, enrollment_id: int, data: AssignGradeRequest
) -> Enrollment:
    enrollment = await _get_enrollment(db, enrollment_id)
    if enrollment.status not in ("active", "completed"):
        raise BadRequestException(
            f"Cannot assign grade to enrollment with status '{enrollment.status}'"
        )

    grade = data.grade
    if grade == "W":
        enrollment.status = "withdrawn"
    elif grade == "F":
        enrollment.status = "failed"
    elif grade == "I":
        enrollment.status = "active"  # incomplete stays active
    else:
        enrollment.status = "completed"

    enrollment.grade = grade
    enrollment.grade_date = datetime.now(tz=timezone.utc)
    await db.commit()
    await db.refresh(enrollment)
    return enrollment


async def bulk_enroll(
    db: AsyncSession, data: BulkEnrollmentRequest
) -> BulkEnrollmentResponse:
    enrolled: list[Enrollment] = []
    skipped: list[int] = []

    for student_id in data.student_ids:
        # Check for existing enrollment first to allow partial success
        dup = await db.execute(
            select(Enrollment).where(
                Enrollment.student_id == student_id,
                Enrollment.course_id == data.course_id,
                Enrollment.semester_id == data.semester_id,
            )
        )
        if dup.scalar_one_or_none():
            skipped.append(student_id)
            continue

        from app.schemas.enrollment import EnrollmentCreate as EC
        single = EC(
            student_id=student_id,
            course_id=data.course_id,
            semester_id=data.semester_id,
            enrollment_date=data.enrollment_date,
            section_ids=data.section_ids,
        )
        enrollment = await _validate_and_create(db, single, commit=False)
        enrolled.append(enrollment)

    # Single commit for the whole batch
    await db.commit()
    for e in enrolled:
        await db.refresh(e)

    from app.schemas.enrollment import EnrollmentResponse
    return BulkEnrollmentResponse(
        enrolled=[EnrollmentResponse.model_validate(e) for e in enrolled],
        skipped=skipped,
    )
