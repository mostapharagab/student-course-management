from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

EnrollmentStatus = Literal["active", "completed", "dropped", "withdrawn", "failed"]
Grade = Literal[
    "A+", "A", "A-",
    "B+", "B", "B-",
    "C+", "C", "C-",
    "D+", "D", "D-",
    "F", "W", "I",
]


class SectionEnrollmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    enrollment_id: int
    section_id: int
    created_at: datetime
    created_by: int | None


class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int
    semester_id: int
    enrollment_date: date
    # Optional list of specific section IDs to assign at enrollment time
    section_ids: list[int] = Field(default_factory=list)


class EnrollmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    course_id: int
    semester_id: int
    enrollment_date: date
    status: EnrollmentStatus
    grade: Grade | None
    grade_date: datetime | None
    created_at: datetime
    updated_at: datetime
    created_by: int | None
    updated_by: int | None
    section_enrollments: list[SectionEnrollmentResponse]


class AssignGradeRequest(BaseModel):
    grade: Grade


class BulkEnrollmentRequest(BaseModel):
    student_ids: list[int] = Field(..., min_length=1)
    course_id: int
    semester_id: int
    enrollment_date: date
    section_ids: list[int] = Field(default_factory=list)


class BulkEnrollmentResponse(BaseModel):
    enrolled: list[EnrollmentResponse]
    skipped: list[int]  # student_ids already enrolled
