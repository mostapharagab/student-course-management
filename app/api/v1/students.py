from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.database import get_db
from app.schemas.base import PaginatedResponse, SuccessResponse
from app.schemas.student import StudentCreate, StudentResponse, StudentUpdate
from app.services import student as student_service
from app.services.gpa import get_transcript

router = APIRouter(prefix="/students", tags=["Students"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SuccessResponse[StudentResponse])
async def create_student(data: StudentCreate, db: AsyncSession = Depends(get_db)):
    student = await student_service.create_student(db, data)
    return SuccessResponse(data=StudentResponse.model_validate(student))


@router.get("", response_model=PaginatedResponse[StudentResponse])
async def list_students(
    pagination: PaginationParams = Depends(),
    search: str | None = Query(None, description="Filter by first or last name"),
    department_id: int | None = Query(None),
    class_year: int | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    students, total = await student_service.list_students(
        db, pagination, search=search, department_id=department_id, class_year=class_year
    )
    return PaginatedResponse(
        data=[StudentResponse.model_validate(s) for s in students],
        pagination=pagination.meta(total),
    )


@router.get("/{student_id}", response_model=SuccessResponse[StudentResponse])
async def get_student(student_id: int, db: AsyncSession = Depends(get_db)):
    student = await student_service.get_student(db, student_id)
    return SuccessResponse(data=StudentResponse.model_validate(student))


@router.put("/{student_id}", response_model=SuccessResponse[StudentResponse])
async def update_student(student_id: int, data: StudentUpdate, db: AsyncSession = Depends(get_db)):
    student = await student_service.update_student(db, student_id, data)
    return SuccessResponse(data=StudentResponse.model_validate(student))


@router.delete("/{student_id}", response_model=SuccessResponse[dict])
async def delete_student(student_id: int, db: AsyncSession = Depends(get_db)):
    await student_service.delete_student(db, student_id)
    return SuccessResponse(data={"message": f"Student {student_id} deleted successfully"})


@router.get("/{student_id}/transcript", response_model=SuccessResponse[dict])
async def get_student_transcript(student_id: int, db: AsyncSession = Depends(get_db)):
    await student_service.get_student(db, student_id)  # ensure student exists
    transcript = await get_transcript(db, student_id)
    return SuccessResponse(data=transcript)
