from pydantic import BaseModel, Field
from typing import Literal


class EnrollmentStatusUpdate(BaseModel):
    status: Literal["pending", "accepted", "denied"]


class AttendanceUpdate(BaseModel):
    attendance_status: Literal["pending", "attended", "absent"]
    hours: float = Field(default=0, ge=0, le=24)