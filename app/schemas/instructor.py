from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field

EmploymentType = Literal["full_time", "part_time", "adjunct", "visiting"]
Rank = Literal["teaching_assistant", "lecturer", "assistant_professor", "associate_professor", "professor"]


class InstructorCreate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    phone: str | None = Field(None, max_length=20)
    hire_date: date
    employment_type: EmploymentType = "full_time"
    rank: Rank = "lecturer"
    department_id: int


class InstructorUpdate(BaseModel):
    first_name: str | None = Field(None, min_length=1, max_length=100)
    last_name: str | None = Field(None, min_length=1, max_length=100)
    phone: str | None = Field(None, max_length=20)
    hire_date: date | None = None
    employment_type: EmploymentType | None = None
    rank: Rank | None = None
    department_id: int | None = None


class InstructorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    phone: str | None
    hire_date: date
    employment_type: str
    rank: str
    department_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by: int | None
    updated_by: int | None

    @computed_field
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
