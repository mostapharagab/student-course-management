from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.database import get_db
from app.schemas.base import PaginatedResponse, SuccessResponse
from app.schemas.section import SectionCreate, SectionResponse, SectionUpdate
from app.services import section as section_service

router = APIRouter(prefix="/sections", tags=["Sections"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SuccessResponse[SectionResponse])
async def create_section(data: SectionCreate, db: AsyncSession = Depends(get_db)):
    section = await section_service.create_section(db, data)
    return SuccessResponse(data=SectionResponse.model_validate(section))


@router.get("", response_model=PaginatedResponse[SectionResponse])
async def list_sections(
    pagination: PaginationParams = Depends(),
    course_id: int | None = Query(None),
    semester_id: int | None = Query(None),
    instructor_id: int | None = Query(None),
    section_type: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    sections, total = await section_service.list_sections(
        db, pagination,
        course_id=course_id,
        semester_id=semester_id,
        instructor_id=instructor_id,
        section_type=section_type,
    )
    return PaginatedResponse(
        data=[SectionResponse.model_validate(s) for s in sections],
        pagination=pagination.meta(total),
    )


@router.get("/{section_id}", response_model=SuccessResponse[SectionResponse])
async def get_section(section_id: int, db: AsyncSession = Depends(get_db)):
    section = await section_service.get_section(db, section_id)
    return SuccessResponse(data=SectionResponse.model_validate(section))


@router.put("/{section_id}", response_model=SuccessResponse[SectionResponse])
async def update_section(
    section_id: int, data: SectionUpdate, db: AsyncSession = Depends(get_db)
):
    section = await section_service.update_section(db, section_id, data)
    return SuccessResponse(data=SectionResponse.model_validate(section))


@router.delete("/{section_id}", response_model=SuccessResponse[dict])
async def delete_section(section_id: int, db: AsyncSession = Depends(get_db)):
    await section_service.delete_section(db, section_id)
    return SuccessResponse(data={"message": f"Section {section_id} deleted successfully"})
