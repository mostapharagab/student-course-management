from collections import deque

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.pagination import PaginationParams
from app.models.course import Course
from app.models.course_allowed_department import CourseAllowedDepartment
from app.models.course_prerequisite import CoursePrerequisite
from app.models.department import Department
from app.schemas.course import CourseCreate, CourseUpdate


# ── Helpers ──────────────────────────────────────────────────────────────────

async def get_course(db: AsyncSession, course_id: int) -> Course:
    result = await db.execute(
        select(Course).where(Course.id == course_id, Course.is_active.is_(True))
    )
    course = result.scalar_one_or_none()
    if not course:
        raise NotFoundException(f"Course with id {course_id} not found")
    return course


async def _collect_all_prerequisites(db: AsyncSession, course_id: int) -> set[int]:
    """BFS to collect every transitive prerequisite_id reachable from course_id."""
    visited: set[int] = set()
    queue: deque[int] = deque([course_id])
    while queue:
        current = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        result = await db.execute(
            select(CoursePrerequisite.prerequisite_id).where(
                CoursePrerequisite.course_id == current
            )
        )
        queue.extend(result.scalars().all())
    return visited


# ── Course CRUD ───────────────────────────────────────────────────────────────

async def create_course(db: AsyncSession, data: CourseCreate) -> Course:
    existing = await db.execute(select(Course).where(Course.code == data.code))
    if existing.scalar_one_or_none():
        raise ConflictException(f"Course with code '{data.code}' already exists")

    course = Course(**data.model_dump())
    db.add(course)
    await db.commit()
    await db.refresh(course)
    return course


async def list_courses(
    db: AsyncSession, pagination: PaginationParams
) -> tuple[list[Course], int]:
    base_filter = Course.is_active.is_(True)

    total_result = await db.execute(
        select(func.count()).select_from(Course).where(base_filter)
    )
    total = total_result.scalar_one()

    result = await db.execute(
        select(Course).where(base_filter).offset(pagination.offset).limit(pagination.size)
    )

    courses = list(result.scalars().all())
    return courses, total


async def update_course(
    db: AsyncSession, course_id: int, data: CourseUpdate
) -> Course:
    course = await get_course(db, course_id)

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(course, key, value)

    await db.commit()
    await db.refresh(course)
    return course


async def delete_course(db: AsyncSession, course_id: int) -> None:
    course = await get_course(db, course_id)
    course.is_active = False
    await db.commit()


# ── Prerequisites ─────────────────────────────────────────────────────────────

async def add_prerequisite(
    db: AsyncSession, course_id: int, prerequisite_id: int
) -> None:
    await get_course(db, course_id)
    await get_course(db, prerequisite_id)

    if course_id == prerequisite_id:
        raise BadRequestException("A course cannot be its own prerequisite")

    existing = await db.execute(
        select(CoursePrerequisite).where(
            CoursePrerequisite.course_id == course_id,
            CoursePrerequisite.prerequisite_id == prerequisite_id,
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictException(
            f"Course {prerequisite_id} is already a prerequisite of course {course_id}"
        )

    # Circular check: if course_id is reachable from prerequisite_id, adding
    # this edge would create a cycle (e.g. A→B and B→A).
    prereq_ancestors = await _collect_all_prerequisites(db, prerequisite_id)
    if course_id in prereq_ancestors:
        raise BadRequestException(
            f"Adding course {prerequisite_id} as a prerequisite of course {course_id} "
            f"would create a circular dependency"
        )

    db.add(CoursePrerequisite(course_id=course_id, prerequisite_id=prerequisite_id))
    await db.commit()


async def list_prerequisites(
    db: AsyncSession, course_id: int
) -> list[Course]:
    await get_course(db, course_id)

    result = await db.execute(
        select(Course)
        .join(CoursePrerequisite, CoursePrerequisite.prerequisite_id == Course.id)
        .where(CoursePrerequisite.course_id == course_id)
    )
    prerequisites = list(result.scalars().all())
    return prerequisites


async def remove_prerequisite(
    db: AsyncSession, course_id: int, prerequisite_id: int
) -> None:
    await get_course(db, course_id)

    result = await db.execute(
        select(CoursePrerequisite).where(
            CoursePrerequisite.course_id == course_id,
            CoursePrerequisite.prerequisite_id == prerequisite_id,
        )
    )
    row = result.scalar_one_or_none()
    if not row:
        raise NotFoundException(
            f"Course {prerequisite_id} is not a prerequisite of course {course_id}"
        )

    await db.delete(row)
    await db.commit()


# ── Allowed departments ───────────────────────────────────────────────────────

async def add_allowed_department(
    db: AsyncSession, course_id: int, department_id: int, credits_override: int | None
) -> CourseAllowedDepartment:
    await get_course(db, course_id)

    dept_result = await db.execute(
        select(Department).where(Department.id == department_id)
    )
    if not dept_result.scalar_one_or_none():
        raise NotFoundException(f"Department with id {department_id} not found")

    existing = await db.execute(
        select(CourseAllowedDepartment).where(
            CourseAllowedDepartment.course_id == course_id,
            CourseAllowedDepartment.department_id == department_id,
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictException(
            f"Department {department_id} is already allowed for course {course_id}"
        )

    row = CourseAllowedDepartment(
        course_id=course_id,
        department_id=department_id,
        credits_override=credits_override,
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return row


async def list_allowed_departments(
    db: AsyncSession, course_id: int
) -> list[CourseAllowedDepartment]:
    await get_course(db, course_id)

    result = await db.execute(
        select(CourseAllowedDepartment).where(
            CourseAllowedDepartment.course_id == course_id
        )
    )
    allowed_departments = list(result.scalars().all())
    return allowed_departments


async def remove_allowed_department(
    db: AsyncSession, course_id: int, department_id: int
) -> None:
    await get_course(db, course_id)

    result = await db.execute(
        select(CourseAllowedDepartment).where(
            CourseAllowedDepartment.course_id == course_id,
            CourseAllowedDepartment.department_id == department_id,
        )
    )
    row = result.scalar_one_or_none()
    if not row:
        raise NotFoundException(
            f"Department {department_id} is not allowed for course {course_id}"
        )

    await db.delete(row)
    await db.commit()
