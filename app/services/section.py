from datetime import time

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import SECTION_TYPE_ABBREV, SECTION_TYPE_ALLOWED_RANKS
from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.pagination import PaginationParams
from app.models.course import Course
from app.models.instructor import Instructor
from app.models.section import Section
from app.models.semester import Semester
from app.schemas.section import SectionCreate, SectionUpdate


# ── Private helpers ───────────────────────────────────────────────────────────

async def get_section(db: AsyncSession, section_id: int) -> Section:
    result = await db.execute(
        select(Section).where(Section.id == section_id, Section.is_active.is_(True))
    )
    section = result.scalar_one_or_none()
    if not section:
        raise NotFoundException(f"Section with id {section_id} not found")
    return section


def _validate_rank(instructor: Instructor, section_type: str) -> None:
    allowed = SECTION_TYPE_ALLOWED_RANKS[section_type]
    if instructor.rank not in allowed:
        raise BadRequestException(
            f"Rank '{instructor.rank}' cannot teach {section_type} sections. "
            f"Allowed: {', '.join(sorted(allowed))}"
        )


async def _check_schedule_conflict(
    db: AsyncSession,
    instructor_id: int,
    semester_id: int,
    day_of_week: str,
    start_time: time,
    end_time: time,
    exclude_section_id: int | None = None,
) -> None:
    """Standard interval overlap: existing.start < new.end AND existing.end > new.start"""
    q = select(Section).where(
        Section.instructor_id == instructor_id,
        Section.semester_id == semester_id,
        Section.day_of_week == day_of_week,
        Section.start_time < end_time,
        Section.end_time > start_time,
        Section.is_active.is_(True),
    )
    if exclude_section_id is not None:
        q = q.where(Section.id != exclude_section_id)

    conflict = await db.execute(q)
    row = conflict.scalar_one_or_none()
    if row:
        raise BadRequestException(
            f"Instructor {instructor_id} already has a section on {day_of_week} "
            f"({row.start_time.strftime('%H:%M')}–{row.end_time.strftime('%H:%M')}) "
            f"that overlaps with {start_time.strftime('%H:%M')}–{end_time.strftime('%H:%M')}"
        )


# ── CRUD ──────────────────────────────────────────────────────────────────────

async def create_section(db: AsyncSession, data: SectionCreate) -> Section:
    course_result = await db.execute(
        select(Course).where(Course.id == data.course_id, Course.is_active.is_(True))
    )
    course = course_result.scalar_one_or_none()
    if not course:
        raise NotFoundException(f"Course with id {data.course_id} not found")

    flag = f"has_{data.section_type}"
    if not getattr(course, flag):
        raise BadRequestException(
            f"Course '{course.code}' does not support {data.section_type} sections "
            f"({flag}=False)"
        )

    sem_result = await db.execute(select(Semester).where(Semester.id == data.semester_id))
    if not sem_result.scalar_one_or_none():
        raise NotFoundException(f"Semester with id {data.semester_id} not found")

    instr_result = await db.execute(
        select(Instructor).where(
            Instructor.id == data.instructor_id,
            Instructor.is_active.is_(True),
        )
    )
    instructor = instr_result.scalar_one_or_none()
    if not instructor:
        raise NotFoundException(f"Instructor with id {data.instructor_id} not found")

    _validate_rank(instructor, data.section_type)

    abbrev = SECTION_TYPE_ABBREV[data.section_type]
    section_code = f"{course.code}-{abbrev}-{data.section_number:02d}"

    dup = await db.execute(
        select(Section).where(
            Section.section_code == section_code,
            Section.semester_id == data.semester_id,
        )
    )
    if dup.scalar_one_or_none():
        raise ConflictException(
            f"Section '{section_code}' already exists for semester {data.semester_id}"
        )

    await _check_schedule_conflict(
        db,
        data.instructor_id,
        data.semester_id,
        data.day_of_week,
        data.start_time,
        data.end_time,
    )

    section = Section(**data.model_dump(), section_code=section_code)
    db.add(section)
    await db.commit()
    await db.refresh(section)
    return section


async def list_sections(
    db: AsyncSession,
    pagination: PaginationParams,
    course_id: int | None = None,
    semester_id: int | None = None,
    instructor_id: int | None = None,
    section_type: str | None = None,
) -> tuple[list[Section], int]:
    q = select(Section).where(Section.is_active.is_(True))

    if course_id is not None:
        q = q.where(Section.course_id == course_id)
    if semester_id is not None:
        q = q.where(Section.semester_id == semester_id)
    if instructor_id is not None:
        q = q.where(Section.instructor_id == instructor_id)
    if section_type is not None:
        q = q.where(Section.section_type == section_type)

    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    rows = await db.execute(q.offset(pagination.offset).limit(pagination.size))
    sections = list(rows.scalars().all())
    return sections, total


async def update_section(
    db: AsyncSession, section_id: int, data: SectionUpdate
) -> Section:
    section = await get_section(db, section_id)
    update_data = data.model_dump(exclude_unset=True)

    # Resolve effective values after partial update
    new_instructor_id = update_data.get("instructor_id", section.instructor_id)
    new_day          = update_data.get("day_of_week",   section.day_of_week)
    new_start        = update_data.get("start_time",    section.start_time)
    new_end          = update_data.get("end_time",      section.end_time)

    # Re-validate rank if instructor changed
    if "instructor_id" in update_data:
        instr_result = await db.execute(
            select(Instructor).where(
                Instructor.id == new_instructor_id,
                Instructor.is_active.is_(True),
            )
        )
        instructor = instr_result.scalar_one_or_none()
        if not instructor:
            raise NotFoundException(f"Instructor with id {new_instructor_id} not found")
        _validate_rank(instructor, section.section_type)

    # Re-validate schedule if time/day/instructor changed
    schedule_fields = {"instructor_id", "day_of_week", "start_time", "end_time"}
    if update_data.keys() & schedule_fields:
        await _check_schedule_conflict(
            db,
            new_instructor_id,
            section.semester_id,
            new_day,
            new_start,
            new_end,
            exclude_section_id=section_id,
        )

    for key, value in update_data.items():
        setattr(section, key, value)

    await db.commit()
    await db.refresh(section)
    return section


async def delete_section(db: AsyncSession, section_id: int) -> None:
    section = await get_section(db, section_id)
    section.is_active = False
    await db.commit()


# ── Instructor schedule ───────────────────────────────────────────────────────

async def get_instructor_schedule(
    db: AsyncSession, instructor_id: int, semester_id: int
) -> list[Section]:
    instr = await db.execute(
        select(Instructor).where(
            Instructor.id == instructor_id,
            Instructor.is_active.is_(True),
        )
    )
    if not instr.scalar_one_or_none():
        raise NotFoundException(f"Instructor with id {instructor_id} not found")

    result = await db.execute(
        select(Section).where(
            Section.instructor_id == instructor_id,
            Section.semester_id == semester_id,
            Section.is_active.is_(True),
        ).order_by(Section.day_of_week, Section.start_time)
    )
    schedule = list(result.scalars().all())
    return schedule
