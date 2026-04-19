from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SemesterCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    year: int = Field(..., ge=2000, le=2100)
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_dates(self) -> "SemesterCreate":
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class SemesterUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=50)
    year: int | None = Field(None, ge=2000, le=2100)
    start_date: date | None = None
    end_date: date | None = None
    # is_active is intentionally excluded — use PATCH /activate endpoint


class SemesterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    year: int
    start_date: date
    end_date: date
    is_active: bool
    created_at: datetime
    updated_at: datetime
    created_by: int | None
    updated_by: int | None
