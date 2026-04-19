from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict, Field


# ── Department brief (nested in AllowedDepartmentResponse) ──────────────────

class DepartmentBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str


# ── Course ───────────────────────────────────────────────────────────────────

class CourseCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    credits: int = Field(..., ge=1)
    has_lecture: bool = True
    has_tutorial: bool = False
    has_lab: bool = False


class CourseUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = None
    credits: int | None = Field(None, ge=1)
    has_lecture: bool | None = None
    has_tutorial: bool | None = None
    has_lab: bool | None = None


class CourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    description: str | None
    credits: int
    has_lecture: bool
    has_tutorial: bool
    has_lab: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by: int | None
    updated_by: int | None


# ── Prerequisites ────────────────────────────────────────────────────────────

class PrerequisiteAddRequest(BaseModel):
    prerequisite_id: int


class PrerequisiteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    credits: int


# ── Allowed departments ──────────────────────────────────────────────────────

class AllowedDepartmentAddRequest(BaseModel):
    department_id: int
    credits_override: int | None = Field(None, ge=1)


class AllowedDepartmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    course_id: int
    department_id: int
    credits_override: int | None
    department: DepartmentBrief


# ── Course graph ─────────────────────────────────────────────────────────────

class CourseNode(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    credits: int


class TopoLevel(BaseModel):
    """
    All courses in the same level have no dependency on each other within this
    department — they can be taken concurrently once every lower level is done.
    """
    level: int
    courses: List[CourseNode]


class CourseGraphResponse(BaseModel):
    department_id: int
    department_name: str
    department_code: str
    graph_string: str
    topological_order: List[TopoLevel]
