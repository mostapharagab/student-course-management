from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.database import get_db
from app.schemas.base import PaginatedResponse, SuccessResponse
from app.schemas.course import (
    AllowedDepartmentAddRequest,
    AllowedDepartmentResponse,
    CourseCreate,
    CourseResponse,
    CourseUpdate,
    PrerequisiteAddRequest,
    PrerequisiteResponse,
)
from app.services import course as course_service

router = APIRouter(prefix="/courses", tags=["Courses"])


# ── Course CRUD ───────────────────────────────────────────────────────────────

@router.post("", status_code=status.HTTP_201_CREATED, response_model=SuccessResponse[CourseResponse])
async def create_course(data: CourseCreate, db: AsyncSession = Depends(get_db)):
    course = await course_service.create_course(db, data)
    return SuccessResponse(data=CourseResponse.model_validate(course))


@router.get("", response_model=PaginatedResponse[CourseResponse])
async def list_courses(pagination: PaginationParams = Depends(), db: AsyncSession = Depends(get_db)):
    courses, total = await course_service.list_courses(db, pagination)
    return PaginatedResponse(
        data=[CourseResponse.model_validate(c) for c in courses],
        pagination=pagination.meta(total),
    )


@router.get("/{course_id}", response_model=SuccessResponse[CourseResponse])
async def get_course(course_id: int, db: AsyncSession = Depends(get_db)):
    course = await course_service.get_course(db, course_id)
    return SuccessResponse(data=CourseResponse.model_validate(course))


@router.put("/{course_id}", response_model=SuccessResponse[CourseResponse])
async def update_course(course_id: int, data: CourseUpdate, db: AsyncSession = Depends(get_db)):
    course = await course_service.update_course(db, course_id, data)
    return SuccessResponse(data=CourseResponse.model_validate(course))


@router.delete("/{course_id}", response_model=SuccessResponse[dict])
async def delete_course(course_id: int, db: AsyncSession = Depends(get_db)):
    await course_service.delete_course(db, course_id)
    return SuccessResponse(data={"message": f"Course {course_id} deleted successfully"})


# ── Prerequisites ─────────────────────────────────────────────────────────────

@router.post(
    "/{course_id}/prerequisites",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[dict],
)
async def add_prerequisite(
    course_id: int, data: PrerequisiteAddRequest, db: AsyncSession = Depends(get_db)
):
    await course_service.add_prerequisite(db, course_id, data.prerequisite_id)
    return SuccessResponse(data={"message": f"Course {data.prerequisite_id} added as prerequisite of course {course_id}"})


@router.get("/{course_id}/prerequisites", response_model=SuccessResponse[list[PrerequisiteResponse]])
async def list_prerequisites(course_id: int, db: AsyncSession = Depends(get_db)):
    prereqs = await course_service.list_prerequisites(db, course_id)
    return SuccessResponse(data=[PrerequisiteResponse.model_validate(p) for p in prereqs])


@router.delete("/{course_id}/prerequisites/{prerequisite_id}", response_model=SuccessResponse[dict])
async def remove_prerequisite(
    course_id: int, prerequisite_id: int, db: AsyncSession = Depends(get_db)
):
    await course_service.remove_prerequisite(db, course_id, prerequisite_id)
    return SuccessResponse(data={"message": f"Course {prerequisite_id} removed as prerequisite of course {course_id}"})


# ── Allowed departments ───────────────────────────────────────────────────────

@router.post(
    "/{course_id}/allowed-departments",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[AllowedDepartmentResponse],
)
async def add_allowed_department(
    course_id: int, data: AllowedDepartmentAddRequest, db: AsyncSession = Depends(get_db)
):
    row = await course_service.add_allowed_department(
        db, course_id, data.department_id, data.credits_override
    )
    return SuccessResponse(data=AllowedDepartmentResponse.model_validate(row))


@router.get(
    "/{course_id}/allowed-departments",
    response_model=SuccessResponse[list[AllowedDepartmentResponse]],
)
async def list_allowed_departments(course_id: int, db: AsyncSession = Depends(get_db)):
    rows = await course_service.list_allowed_departments(db, course_id)
    return SuccessResponse(data=[AllowedDepartmentResponse.model_validate(r) for r in rows])


@router.delete(
    "/{course_id}/allowed-departments/{department_id}",
    response_model=SuccessResponse[dict],
)
async def remove_allowed_department(
    course_id: int, department_id: int, db: AsyncSession = Depends(get_db)
):
    await course_service.remove_allowed_department(db, course_id, department_id)
    return SuccessResponse(data={"message": f"Department {department_id} removed from course {course_id}"})
