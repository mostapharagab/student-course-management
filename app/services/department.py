from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.pagination import PaginationParams
from app.models.department import Department
from app.models.instructor import Instructor
from app.schemas.department import DepartmentCreate, DepartmentUpdate


async def create_department(db: AsyncSession, data: DepartmentCreate) -> Department:
    existing = await db.execute(select(Department).where(Department.code == data.code))
    if existing.scalar_one_or_none():
        raise ConflictException(f"Department with code '{data.code}' already exists")

    dept = Department(**data.model_dump())
    db.add(dept)
    await db.commit()
    await db.refresh(dept)
    return dept


async def get_department(db: AsyncSession, dept_id: int) -> Department:
    result = await db.execute(select(Department).where(Department.id == dept_id))
    dept = result.scalar_one_or_none()
    if not dept:
        raise NotFoundException(f"Department with id {dept_id} not found")
    return dept


async def list_departments(db: AsyncSession, pagination: PaginationParams) -> tuple[list[Department], int]:
    total_result = await db.execute(select(func.count()).select_from(Department))
    total = total_result.scalar_one()

    result = await db.execute(
        select(Department).offset(pagination.offset).limit(pagination.size)
    )
    departments = list(result.scalars().all())
    return departments, total


async def update_department(db: AsyncSession, dept_id: int, data: DepartmentUpdate) -> Department:
    dept = await get_department(db, dept_id)

    update_data = data.model_dump(exclude_unset=True)

    if "code" in update_data and update_data["code"] != dept.code:
        existing = await db.execute(select(Department).where(Department.code == update_data["code"]))
        if existing.scalar_one_or_none():
            raise ConflictException(f"Department with code '{update_data['code']}' already exists")

    for key, value in update_data.items():
        setattr(dept, key, value)

    await db.commit()
    await db.refresh(dept)
    return dept


async def delete_department(db: AsyncSession, dept_id: int) -> None:
    # TODO: block delete if department has enrolled students
    dept = await get_department(db, dept_id)
    await db.delete(dept)
    await db.commit()


async def assign_head(db: AsyncSession, dept_id: int, instructor_id: int) -> Department:
    dept = await get_department(db, dept_id)

    result = await db.execute(select(Instructor).where(Instructor.id == instructor_id))
    instructor = result.scalar_one_or_none()
    if not instructor:
        raise NotFoundException(f"Instructor with id {instructor_id} not found")

    if not instructor.is_active:
        raise BadRequestException(f"Instructor {instructor_id} is not active")

    if instructor.department_id != dept_id:
        raise BadRequestException(
            f"Instructor {instructor_id} does not belong to department {dept_id}"
        )

    if instructor.rank != "professor":
        raise BadRequestException(
            f"Only instructors with rank 'professor' can be department heads "
            f"(instructor rank is '{instructor.rank}')"
        )

    dept.head_id = instructor_id
    await db.commit()
    await db.refresh(dept)
    return dept
