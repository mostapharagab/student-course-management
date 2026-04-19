from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator


class HeadInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    rank: str

    @computed_field
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


class AssignHeadRequest(BaseModel):
    instructor_id: int


class DepartmentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    code: str = Field(..., min_length=1, max_length=10)
    head_id: int | None = None

    @field_validator("code")
    @classmethod
    def uppercase_code(cls, v: str) -> str:
        return v.upper()


class DepartmentUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=200)
    code: str | None = Field(None, min_length=1, max_length=10)
    head_id: int | None = None

    @field_validator("code")
    @classmethod
    def uppercase_code(cls, v: str | None) -> str | None:
        return v.upper() if v is not None else None


class DepartmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    head_id: int | None
    head: HeadInfo | None = None
    created_at: datetime
    updated_at: datetime
    created_by: int | None
    updated_by: int | None
