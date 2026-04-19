from datetime import datetime, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

DayOfWeek = Literal[
    "sunday", "monday", "tuesday", "wednesday",
    "thursday", "friday", "saturday",
]
SectionType = Literal["lecture", "tutorial", "lab"]


class SectionCreate(BaseModel):
    course_id: int
    semester_id: int
    instructor_id: int
    # section_number groups all types of a cohort: LEC-01, TUT-01, LAB-01 share number=1
    section_number: int = Field(..., ge=1)
    section_type: SectionType
    day_of_week: DayOfWeek
    start_time: time
    end_time: time
    location: str | None = Field(None, max_length=100)
    capacity: int = Field(..., gt=0)

    @model_validator(mode="after")
    def check_times(self) -> "SectionCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class SectionUpdate(BaseModel):
    instructor_id: int | None = None
    day_of_week: DayOfWeek | None = None
    start_time: time | None = None
    end_time: time | None = None
    location: str | None = Field(None, max_length=100)
    capacity: int | None = Field(None, gt=0)

    @model_validator(mode="after")
    def check_times(self) -> "SectionUpdate":
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class SectionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    course_id: int
    semester_id: int
    instructor_id: int
    section_number: int
    section_code: str
    section_type: SectionType
    day_of_week: DayOfWeek
    start_time: time
    end_time: time
    location: str | None
    capacity: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by: int | None
    updated_by: int | None
