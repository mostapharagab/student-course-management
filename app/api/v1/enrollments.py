from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.database import get_db
from app.schemas.base import PaginatedResponse, SuccessResponse
from app.schemas.enrollment import (
    AssignGradeRequest,
    BulkEnrollmentRequest,
    BulkEnrollmentResponse,
    EnrollmentCreate,
    EnrollmentResponse,
)
from app.services import enrollment as enrollment_service

router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SuccessResponse[EnrollmentResponse])
async def create_enrollment(data: EnrollmentCreate, db: AsyncSession = Depends(get_db)):
    enrollment = await enrollment_service.create_enrollment(db, data)
    return SuccessResponse(data=EnrollmentResponse.model_validate(enrollment))


@router.post("/bulk", status_code=status.HTTP_201_CREATED, response_model=SuccessResponse[BulkEnrollmentResponse])
async def bulk_enroll(data: BulkEnrollmentRequest, db: AsyncSession = Depends(get_db)):
    result = await enrollment_service.bulk_enroll(db, data)
    return SuccessResponse(data=result)


@router.get("", response_model=PaginatedResponse[EnrollmentResponse])
async def list_enrollments(
    pagination: PaginationParams = Depends(),
    student_id: int | None = Query(None),
    course_id: int | None = Query(None),
    semester_id: int | None = Query(None),
    status: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    enrollments, total = await enrollment_service.list_enrollments(
        db, pagination,
        student_id=student_id,
        course_id=course_id,
        semester_id=semester_id,
        status=status,
    )
    return PaginatedResponse(
        data=[EnrollmentResponse.model_validate(e) for e in enrollments],
        pagination=pagination.meta(total),
    )


@router.get("/{enrollment_id}", response_model=SuccessResponse[EnrollmentResponse])
async def get_enrollment(enrollment_id: int, db: AsyncSession = Depends(get_db)):
    enrollment = await enrollment_service.get_enrollment(db, enrollment_id)
    return SuccessResponse(data=EnrollmentResponse.model_validate(enrollment))


@router.patch("/{enrollment_id}/grade", response_model=SuccessResponse[EnrollmentResponse])
async def assign_grade(
    enrollment_id: int, data: AssignGradeRequest, db: AsyncSession = Depends(get_db)
):
    enrollment = await enrollment_service.assign_grade(db, enrollment_id, data)
    return SuccessResponse(data=EnrollmentResponse.model_validate(enrollment))


@router.delete("/{enrollment_id}", response_model=SuccessResponse[dict])
async def drop_enrollment(enrollment_id: int, db: AsyncSession = Depends(get_db)):
    await enrollment_service.drop_enrollment(db, enrollment_id)
    return SuccessResponse(data={"message": f"Enrollment {enrollment_id} dropped successfully"})
