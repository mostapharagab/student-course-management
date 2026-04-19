from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.core.pagination import PaginationParams
from app.models.department import Department
from app.models.student import Student
from app.schemas.student import StudentCreate, StudentUpdate


async def _get_department_or_404(db: AsyncSession, department_id: int) -> None:
    result = await db.execute(select(Department).where(Department.id == department_id))
    if not result.scalar_one_or_none():
        raise NotFoundException(f"Department with id {department_id} not found")


async def create_student(db: AsyncSession, data: StudentCreate) -> Student:
    existing = await db.execute(
        select(Student).where(Student.enrollment_no == data.enrollment_no)
    )
    if existing.scalar_one_or_none():
        raise ConflictException(
            f"Student with enrollment_no '{data.enrollment_no}' already exists"
        )

    await _get_department_or_404(db, data.department_id)

    student = Student(**data.model_dump())
    db.add(student)
    await db.commit()
    await db.refresh(student)
    return student


async def get_student(db: AsyncSession, student_id: int) -> Student:
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise NotFoundException(f"Student with id {student_id} not found")
    return student


async def list_students(
    db: AsyncSession,
    pagination: PaginationParams,
    search: str | None = None,
    department_id: int | None = None,
    class_year: int | None = None,
) -> tuple[list[Student], int]:
    query = select(Student)

    if search:
        term = f"%{search}%"
        query = query.where(
            or_(Student.first_name.ilike(term), Student.last_name.ilike(term))
        )
    if department_id is not None:
        query = query.where(Student.department_id == department_id)
    if class_year is not None:
        query = query.where(Student.class_year == class_year)

    total_result = await db.execute(
        select(func.count()).select_from(query.subquery())
    )
    total = total_result.scalar_one()

    result = await db.execute(query.offset(pagination.offset).limit(pagination.size))
    students = list(result.scalars().all())
    return students, total


async def update_student(
    db: AsyncSession, student_id: int, data: StudentUpdate
) -> Student:
    student = await get_student(db, student_id)

    update_data = data.model_dump(exclude_unset=True)

    if "department_id" in update_data:
        await _get_department_or_404(db, update_data["department_id"])

    for key, value in update_data.items():
        setattr(student, key, value)

    await db.commit()
    await db.refresh(student)
    return student


async def delete_student(db: AsyncSession, student_id: int) -> None:
    student = await get_student(db, student_id)
    await db.delete(student)
    await db.commit()
