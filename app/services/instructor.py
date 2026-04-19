from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestException, NotFoundException
from app.core.pagination import PaginationParams
from app.models.department import Department
from app.models.instructor import Instructor
from app.schemas.instructor import InstructorCreate, InstructorUpdate


async def _get_department_or_404(db: AsyncSession, department_id: int) -> None:
    result = await db.execute(select(Department).where(Department.id == department_id))
    if not result.scalar_one_or_none():
        raise NotFoundException(f"Department with id {department_id} not found")


async def create_instructor(db: AsyncSession, data: InstructorCreate) -> Instructor:
    await _get_department_or_404(db, data.department_id)

    instructor = Instructor(**data.model_dump())
    db.add(instructor)
    await db.commit()
    await db.refresh(instructor)
    return instructor


async def get_instructor(db: AsyncSession, instructor_id: int) -> Instructor:
    result = await db.execute(
        select(Instructor).where(Instructor.id == instructor_id, Instructor.is_active.is_(True))
    )
    instructor = result.scalar_one_or_none()
    if not instructor:
        raise NotFoundException(f"Instructor with id {instructor_id} not found")
    return instructor


async def list_instructors(
    db: AsyncSession, pagination: PaginationParams
) -> tuple[list[Instructor], int]:
    base_filter = Instructor.is_active.is_(True)

    total_result = await db.execute(
        select(func.count()).select_from(Instructor).where(base_filter)
    )

    
    total = total_result.scalar_one()

    result = await db.execute(
        select(Instructor).where(base_filter).offset(pagination.offset).limit(pagination.size)
    )
    instructors = list(result.scalars().all())
    return instructors, total


async def update_instructor(
    db: AsyncSession, instructor_id: int, data: InstructorUpdate
) -> Instructor:
    instructor = await get_instructor(db, instructor_id)

    update_data = data.model_dump(exclude_unset=True)

    if "department_id" in update_data:
        await _get_department_or_404(db, update_data["department_id"])

    for key, value in update_data.items():
        setattr(instructor, key, value)

    await db.commit()
    await db.refresh(instructor)
    return instructor


async def delete_instructor(db: AsyncSession, instructor_id: int) -> None:
    instructor = await get_instructor(db, instructor_id)

    dept_result = await db.execute(
        select(Department).where(Department.head_id == instructor_id)
    )
    if dept_result.scalar_one_or_none():
        raise BadRequestException(
            f"Instructor {instructor_id} is currently a department head and cannot be deactivated"
        )

    instructor.is_active = False
    await db.commit()
