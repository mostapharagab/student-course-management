from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.database import get_db
from app.schemas.base import PaginatedResponse, SuccessResponse
from app.schemas.semester import SemesterCreate, SemesterResponse, SemesterUpdate
from app.services import semester as semester_service

router = APIRouter(prefix="/semesters", tags=["Semesters"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SuccessResponse[SemesterResponse])
async def create_semester(data: SemesterCreate, db: AsyncSession = Depends(get_db)):
    semester = await semester_service.create_semester(db, data)
    return SuccessResponse(data=SemesterResponse.model_validate(semester))


@router.get("", response_model=PaginatedResponse[SemesterResponse])
async def list_semesters(pagination: PaginationParams = Depends(), db: AsyncSession = Depends(get_db)):
    semesters, total = await semester_service.list_semesters(db, pagination)
    return PaginatedResponse(
        data=[SemesterResponse.model_validate(s) for s in semesters],
        pagination=pagination.meta(total),
    )


@router.get("/{semester_id}", response_model=SuccessResponse[SemesterResponse])
async def get_semester(semester_id: int, db: AsyncSession = Depends(get_db)):
    semester = await semester_service.get_semester(db, semester_id)
    return SuccessResponse(data=SemesterResponse.model_validate(semester))


@router.put("/{semester_id}", response_model=SuccessResponse[SemesterResponse])
async def update_semester(semester_id: int, data: SemesterUpdate, db: AsyncSession = Depends(get_db)):
    semester = await semester_service.update_semester(db, semester_id, data)
    return SuccessResponse(data=SemesterResponse.model_validate(semester))


@router.patch("/{semester_id}/activate", response_model=SuccessResponse[SemesterResponse])
async def activate_semester(semester_id: int, db: AsyncSession = Depends(get_db)):
    semester = await semester_service.activate_semester(db, semester_id)
    return SuccessResponse(data=SemesterResponse.model_validate(semester))


@router.patch("/{semester_id}/deactivate", response_model=SuccessResponse[SemesterResponse])
async def deactivate_semester(semester_id: int, db: AsyncSession = Depends(get_db)):
    semester = await semester_service.deactivate_semester(db, semester_id)
    return SuccessResponse(data=SemesterResponse.model_validate(semester))


@router.delete("/{semester_id}", response_model=SuccessResponse[dict])
async def delete_semester(semester_id: int, db: AsyncSession = Depends(get_db)):
    await semester_service.delete_semester(db, semester_id)
    return SuccessResponse(data={"message": f"Semester {semester_id} deleted successfully"})
