from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

def get_requests(db: Session):
    result = db.execute(text("""
        SELECT
            e.id AS id,
            e.volunteer_id,
            e.activity_id,
            e.status,
            e.attended,
            e.attendance_status,
            e.hours,

            v.name,
            v.email,
            v.phone,
            v.empresa,
            v.description,
            v.disponibilidad,
            v.privacidad,

            a.title AS activity_title,
            a.date AS activity_date,
            a.start_time AS activity_start_time,
            a.location AS activity_location
        FROM public.enrollments e

        INNER JOIN public.volunteers v
            ON v.id = e.volunteer_id

        INNER JOIN public.activities a
            ON a.id = e.activity_id
        ORDER BY e.id DESC
    """))
    return [dict(row) for row in result.mappings().all()]


def update_enrollment_status(db: Session, enrollment_id: int, data: "EnrollmentStatusUpdate") -> dict:
    from models.enrollments import EnrollmentStatusUpdate as EnrollmentStatusUpdateModel
    enrollment = db.execute(
        text("""SELECT e.id, e.activity_id, e.status, a.spots FROM public.enrollments e INNER JOIN public.activities a ON a.id = e.activity_id WHERE e.id = :id FOR UPDATE OF a, e"""),
        {"id": enrollment_id},
    ).mappings().first()
    if enrollment is None:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
    new_status = data.status
    # Pending y accepted reservan plaza. Denied no reserva plaza.
    if new_status in ("pending", "accepted"):
        occupied = db.execute(
            text("""SELECT COUNT(*) FROM public.enrollments WHERE activity_id = :activity_id AND status IN ('pending', 'accepted') AND id != :enrollment_id"""),
            {"activity_id": enrollment["activity_id"], "enrollment_id": enrollment_id},
        ).scalar_one()
        if occupied >= enrollment["spots"]:
            raise HTTPException(status_code=409, detail="No hay plazas disponibles para esta actividad")
    # Actualizar estado de la solicitud
    result = db.execute(
        text("""UPDATE public.enrollments SET status = CAST(:status AS VARCHAR), attendance_status = CASE WHEN CAST(:status AS VARCHAR) = 'accepted' THEN attendance_status ELSE 'pending' END, attended = CASE WHEN CAST(:status AS VARCHAR) = 'accepted' THEN attended ELSE FALSE END, hours = CASE WHEN CAST(:status AS VARCHAR) = 'accepted' THEN hours ELSE 0 END WHERE id = :id RETURNING *"""),
        {"status": new_status, "id": enrollment_id},
    )
    updated = result.mappings().one()
    db.commit()
    return {"mensaje": "Estado de la solicitud actualizado correctamente", "enrollment": dict(updated)}


def update_attendance(db: Session, enrollment_id: int, data: "AttendanceUpdate") -> dict:
    from models.enrollments import AttendanceUpdate as AttendanceUpdateModel
    enrollment = db.execute(
        text("""SELECT id, status FROM public.enrollments WHERE id = :id FOR UPDATE"""),
        {"id": enrollment_id},
    ).mappings().first()
    if enrollment is None:
        raise HTTPException(status_code=404, detail="Inscripción no encontrada")
    if enrollment["status"] != "accepted":
        raise HTTPException(status_code=409, detail="Solo se puede registrar asistencia en solicitudes aceptadas")
    horas_registradas = data.hours if data.attendance_status == "attended" else 0
    result = db.execute(
        text("""UPDATE public.enrollments SET attendance_status = :attendance_status, attended = :attended, hours = :hours WHERE id = :id RETURNING *"""),
        {"attendance_status": data.attendance_status, "attended": data.attendance_status == "attended", "hours": horas_registradas, "id": enrollment_id},
    )
    updated = result.mappings().one()
    db.commit()
    return {"mensaje": "Asistencia y horas actualizadas correctamente", "enrollment": dict(updated)}

def consultar_estado_solicitud(db: Session, email: str, nombre: str):
    result = db.execute(
        text("""
            SELECT
                e.id,
                e.status,
                a.title AS activity_title,
                a.date AS activity_date,
                a.location AS activity_location
            FROM public.enrollments e
            INNER JOIN public.volunteers v
                ON v.id = e.volunteer_id
            INNER JOIN public.activities a
                ON a.id = e.activity_id
            WHERE LOWER(TRIM(v.email)) = LOWER(TRIM(:email))
              AND LOWER(TRIM(v.name)) = LOWER(TRIM(:nombre))
            ORDER BY e.id DESC
        """),
        {
            "email": email,
            "nombre": nombre
        }
    ).mappings().all()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No encontramos ninguna solicitud con esos datos."
        )

    return [
        {
            "id": row["id"],
            "estado": row["status"],
            "actividad": row["activity_title"],
            "fecha": row["activity_date"],
            "lugar": row["activity_location"]
        }
        for row in result
    ]