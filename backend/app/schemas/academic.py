from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ProgramStatus = Literal["active", "for_review", "archived"]


class CollegeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    code: str = Field(min_length=2, max_length=40)


class CollegeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    code: str | None = Field(default=None, min_length=2, max_length=40)


class CollegeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    institution_id: UUID
    name: str
    code: str
    created_at: datetime
    updated_at: datetime


class ProgramCreate(BaseModel):
    college_id: UUID
    name: str = Field(min_length=2, max_length=200)
    code: str = Field(min_length=2, max_length=40)
    degree_level: str | None = Field(default=None, max_length=50)
    status: ProgramStatus = "active"


class ProgramUpdate(BaseModel):
    college_id: UUID | None = None
    name: str | None = Field(default=None, min_length=2, max_length=200)
    code: str | None = Field(default=None, min_length=2, max_length=40)
    degree_level: str | None = Field(default=None, max_length=50)
    status: ProgramStatus | None = None


class ProgramResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    college_id: UUID
    name: str
    code: str
    degree_level: str | None
    status: ProgramStatus
    created_at: datetime
    updated_at: datetime
