from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.pagination import PaginationParams
from app.models.semester import Semester
from app.schemas.semester import SemesterCreate, SemesterUpdate


async def create_semester(db: AsyncSession, data: SemesterCreate) -> Semester:
    existing = await db.execute(
        select(Semester).where(Semester.name == data.name, Semester.year == data.year)
    )
    if existing.scalar_one_or_none():
        raise ConflictException(f"Semester '{data.name}' for year {data.year} already exists")

    semester = Semester(**data.model_dump())
    db.add(semester)
    await db.commit()
    await db.refresh(semester)
    return semester


async def get_semester(db: AsyncSession, semester_id: int) -> Semester:
    result = await db.execute(select(Semester).where(Semester.id == semester_id))
    semester = result.scalar_one_or_none()
    if not semester:
        raise NotFoundException(f"Semester with id {semester_id} not found")
    return semester


async def list_semesters(db: AsyncSession, pagination: PaginationParams) -> tuple[list[Semester], int]:
    total_result = await db.execute(select(func.count()).select_from(Semester))
    total = total_result.scalar_one()

    result = await db.execute(
        select(Semester).offset(pagination.offset).limit(pagination.size)
    )
    semesters = list(result.scalars().all())
    return semesters, total


async def update_semester(db: AsyncSession, semester_id: int, data: SemesterUpdate) -> Semester:
    semester = await get_semester(db, semester_id)
    update_data = data.model_dump(exclude_unset=True)

    # Validate final dates using current values as fallback
    final_start = update_data.get("start_date", semester.start_date)
    final_end = update_data.get("end_date", semester.end_date)
    if final_end <= final_start:
        raise BadRequestException("end_date must be after start_date")

    # Check unique constraint only if name or year changed
    final_name = update_data.get("name", semester.name)
    final_year = update_data.get("year", semester.year)
    if final_name != semester.name or final_year != semester.year:
        existing = await db.execute(
            select(Semester).where(Semester.name == final_name, Semester.year == final_year)
        )
        if existing.scalar_one_or_none():
            raise ConflictException(f"Semester '{final_name}' for year {final_year} already exists")

    for key, value in update_data.items():
        setattr(semester, key, value)

    await db.commit()
    await db.refresh(semester)
    return semester


async def activate_semester(db: AsyncSession, semester_id: int) -> Semester:
    semester = await get_semester(db, semester_id)

    # Deactivate all semesters, then activate the target
    await db.execute(update(Semester).values(is_active=False))
    semester.is_active = True

    await db.commit()
    await db.refresh(semester)
    return semester


async def deactivate_semester(db: AsyncSession, semester_id: int) -> Semester:
    semester = await get_semester(db, semester_id)

    if not semester.is_active:
        raise BadRequestException(f"Semester {semester_id} is not currently active")

    semester.is_active = False
    await db.commit()
    await db.refresh(semester)
    return semester


async def delete_semester(db: AsyncSession, semester_id: int) -> None:
    # TODO: block delete if semester has enrolled courses or students
    semester = await get_semester(db, semester_id)
    await db.delete(semester)
    await db.commit()
