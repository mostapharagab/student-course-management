from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams
from app.db.database import get_db
from app.schemas.base import PaginatedResponse, SuccessResponse
from app.schemas.course import CourseGraphResponse, CourseNode, TopoLevel
from app.schemas.department import AssignHeadRequest, DepartmentCreate, DepartmentResponse, DepartmentUpdate
from app.services import department as dept_service
from app.services.graph import build_course_graph

router = APIRouter(prefix="/departments", tags=["Departments"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=SuccessResponse[DepartmentResponse])
async def create_department(data: DepartmentCreate, db: AsyncSession = Depends(get_db)):
    dept = await dept_service.create_department(db, data)
    return SuccessResponse(data=DepartmentResponse.model_validate(dept))


@router.get("", response_model=PaginatedResponse[DepartmentResponse])
async def list_departments(pagination: PaginationParams = Depends(), db: AsyncSession = Depends(get_db)):
    departments, total = await dept_service.list_departments(db, pagination)
    return PaginatedResponse(
        data=[DepartmentResponse.model_validate(d) for d in departments],
        pagination=pagination.meta(total),
    )


@router.get("/{dept_id}", response_model=SuccessResponse[DepartmentResponse])
async def get_department(dept_id: int, db: AsyncSession = Depends(get_db)):
    dept = await dept_service.get_department(db, dept_id)
    return SuccessResponse(data=DepartmentResponse.model_validate(dept))


@router.put("/{dept_id}", response_model=SuccessResponse[DepartmentResponse])
async def update_department(dept_id: int, data: DepartmentUpdate, db: AsyncSession = Depends(get_db)):
    dept = await dept_service.update_department(db, dept_id, data)
    return SuccessResponse(data=DepartmentResponse.model_validate(dept))


@router.patch("/{dept_id}/head", response_model=SuccessResponse[DepartmentResponse])
async def assign_department_head(dept_id: int, data: AssignHeadRequest, db: AsyncSession = Depends(get_db)):
    dept = await dept_service.assign_head(db, dept_id, data.instructor_id)
    return SuccessResponse(data=DepartmentResponse.model_validate(dept))


@router.get("/{dept_id}/course-graph", response_model=SuccessResponse[CourseGraphResponse])
async def get_course_graph(dept_id: int, db: AsyncSession = Depends(get_db)):
    result = await build_course_graph(db, dept_id)
    return SuccessResponse(data=CourseGraphResponse(
        department_id=result["department_id"],
        department_name=result["department_name"],
        department_code=result["department_code"],
        graph_string=result["graph_string"],
        topological_order=[
            TopoLevel(
                level=entry["level"],
                courses=[CourseNode.model_validate(c) for c in entry["courses"]],
            )
            for entry in result["topological_order"]
        ],
    ))


@router.delete("/{dept_id}", response_model=SuccessResponse[dict])
async def delete_department(dept_id: int, db: AsyncSession = Depends(get_db)):
    await dept_service.delete_department(db, dept_id)
    return SuccessResponse(data={"message": f"Department {dept_id} deleted successfully"})
