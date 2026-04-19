from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.database import get_db
from app.schemas.base import PaginatedResponse, SuccessResponse
from app.schemas.instructor import InstructorCreate, InstructorResponse, InstructorUpdate
from app.schemas.section import SectionResponse
from app.services import instructor as instructor_service
from app.services import section as section_service

router = APIRouter(prefix="/instructors", tags=["Instructors"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SuccessResponse[InstructorResponse])
async def create_instructor(data: InstructorCreate, db: AsyncSession = Depends(get_db)):
    instructor = await instructor_service.create_instructor(db, data)
    return SuccessResponse(data=InstructorResponse.model_validate(instructor))


@router.get("", response_model=PaginatedResponse[InstructorResponse])
async def list_instructors(pagination: PaginationParams = Depends(), db: AsyncSession = Depends(get_db)):
    instructors, total = await instructor_service.list_instructors(db, pagination)
    return PaginatedResponse(
        data=[InstructorResponse.model_validate(i) for i in instructors],
        pagination=pagination.meta(total),
    )


@router.get("/{instructor_id}", response_model=SuccessResponse[InstructorResponse])
async def get_instructor(instructor_id: int, db: AsyncSession = Depends(get_db)):
    instructor = await instructor_service.get_instructor(db, instructor_id)
    return SuccessResponse(data=InstructorResponse.model_validate(instructor))


@router.put("/{instructor_id}", response_model=SuccessResponse[InstructorResponse])
async def update_instructor(instructor_id: int, data: InstructorUpdate, db: AsyncSession = Depends(get_db)):
    instructor = await instructor_service.update_instructor(db, instructor_id, data)
    return SuccessResponse(data=InstructorResponse.model_validate(instructor))


@router.delete("/{instructor_id}", response_model=SuccessResponse[dict])
async def delete_instructor(instructor_id: int, db: AsyncSession = Depends(get_db)):
    await instructor_service.delete_instructor(db, instructor_id)
    return SuccessResponse(data={"message": f"Instructor {instructor_id} deleted successfully"})


@router.get("/{instructor_id}/schedule", response_model=SuccessResponse[list[SectionResponse]])
async def get_instructor_schedule(
    instructor_id: int,
    semester_id: int = Query(..., description="Semester to retrieve schedule for"),
    db: AsyncSession = Depends(get_db),
):
    sections = await section_service.get_instructor_schedule(db, instructor_id, semester_id)
    return SuccessResponse(data=[SectionResponse.model_validate(s) for s in sections])
