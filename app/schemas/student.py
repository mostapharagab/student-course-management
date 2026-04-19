from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field

EnrollmentStatus = Literal["active", "graduated", "suspended", "withdrawn", "on_leave"]


class StudentCreate(BaseModel):
    enrollment_no: str = Field(..., min_length=1, max_length=20)
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    phone: str | None = Field(None, max_length=20)
    date_of_birth: date | None = None
    address: str | None = None
    class_year: int
    department_id: int
    enrollment_status: EnrollmentStatus = "active"


class StudentUpdate(BaseModel):
    first_name: str | None = Field(None, min_length=1, max_length=100)
    last_name: str | None = Field(None, min_length=1, max_length=100)
    phone: str | None = Field(None, max_length=20)
    date_of_birth: date | None = None
    address: str | None = None
    class_year: int | None = None
    department_id: int | None = None
    enrollment_status: EnrollmentStatus | None = None


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    enrollment_no: str
    first_name: str
    last_name: str
    phone: str | None
    date_of_birth: date | None
    address: str | None
    class_year: int
    department_id: int
    enrollment_status: str
    created_at: datetime
    updated_at: datetime
    created_by: int | None
    updated_by: int | None

    @computed_field
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
