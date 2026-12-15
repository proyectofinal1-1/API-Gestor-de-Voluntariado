from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from pydantic import BaseModel
from dependencies.database import get_db
from models.enrollments import EnrollmentStatusUpdate, AttendanceUpdate
from services.enrollment_service import get_requests, update_enrollment_status, update_attendance, consultar_estado_solicitud

router = APIRouter(prefix="/enrollments", tags=["Inscripciones"])

class ConsultarSolicitud(BaseModel):
    email: str
    nombre: str


@router.get("/admin/requests", response_model=list)
def get_requests_endpoint(db: Session = Depends(get_db)):
    return get_requests(db)


@router.patch("/{enrollment_id}/status", response_model=dict)
def update_enrollment_status_endpoint(enrollment_id: int, data: EnrollmentStatusUpdate, db: Session = Depends(get_db)):
    return update_enrollment_status(db, enrollment_id, data)


@router.patch("/{enrollment_id}/attendance", response_model=dict)
def update_attendance_endpoint(enrollment_id: int, data: AttendanceUpdate, db: Session = Depends(get_db)):
    return update_attendance(db, enrollment_id, data)

@router.post("/consultar")
def consultar_solicitud_endpoint(
    data: ConsultarSolicitud,
    db: Session = Depends(get_db)
):
    return consultar_estado_solicitud(
        db,
        data.email,
        data.nombre
    )