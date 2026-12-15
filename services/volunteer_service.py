from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from dependencies.database import SessionLocal


def get_volunteers(db: Session = None):
    if db is None:
        db = SessionLocal()
    result = db.execute(text("""
        SELECT
            id,
            name,
            email,
            phone,
            empresa,
            description,
            disponibilidad,
            privacidad
        FROM public.volunteers
        ORDER BY id
    """))
    return [dict(row) for row in result.mappings().all()]


def get_volunteer(db: Session, volunteer_id: int):
    result = db.execute(
        text("""SELECT id, name, email, phone, empresa, description, disponibilidad, privacidad FROM public.volunteers WHERE id = :id"""),
        {"id": volunteer_id},
    )
    volunteer = result.mappings().first()
    if volunteer is None:
        return None
    return dict(volunteer)


def create_volunteer(db: Session, volunteer: "VolunteerCreate") -> dict:
    if len(set(volunteer.activities)) != len(volunteer.activities):
        raise HTTPException(status_code=400, detail="No puedes seleccionar la misma actividad varias veces")
    activity_ids = sorted(volunteer.activities)
    for activity_id in activity_ids:
        result = db.execute(
            text("SELECT id, spots FROM public.activities WHERE id = :id FOR UPDATE"),
            {"id": activity_id},
        )
        activity = result.mappings().first()
        if activity is None:
            raise HTTPException(status_code=404, detail=f"La actividad {activity_id} no existe")
        occupied = db.execute(
            text("""SELECT COUNT(*) FROM public.enrollments WHERE activity_id = :activity_id AND status IN ('pending', 'accepted')"""),
            {"activity_id": activity_id},
        ).scalar_one()
        if occupied >= activity["spots"]:
            raise HTTPException(
                status_code=409,
                detail=(f"La actividad {activity_id} no tiene plazas disponibles"),
            )
    result = db.execute(
        text("""INSERT INTO public.volunteers (name, email, phone, empresa, description, disponibilidad, privacidad) VALUES (:name, :email, :phone, :empresa, :description, :disponibilidad, :privacidad) RETURNING id, name, email, phone, empresa, description, disponibilidad, privacidad"""),
        {
            "name": volunteer.name,
            "email": volunteer.email,
            "phone": volunteer.phone,
            "empresa": volunteer.empresa,
            "description": volunteer.description,
            "disponibilidad": volunteer.disponibilidad,
            "privacidad": volunteer.privacidad,
        },
    )
    new_volunteer = dict(result.mappings().one())
    for activity_id in activity_ids:
        db.execute(
            text("""INSERT INTO public.enrollments (volunteer_id, activity_id, attended, hours, status) VALUES (:volunteer_id, :activity_id, FALSE, 0, 'pending')"""),
            {"volunteer_id": new_volunteer["id"], "activity_id": activity_id},
        )
    db.commit()
    return {"mensaje": "Voluntario registrado correctamente", "volunteer": new_volunteer, "activities": activity_ids}


def update_volunteer(db: Session, volunteer_id: int, volunteer: "VolunteerUpdate") -> dict:
    datos = {key: value for key, value in volunteer.model_dump().items() if value is not None}
    if not datos:
        raise HTTPException(status_code=400, detail="No se enviaron datos para actualizar")
    campos_permitidos = {"name", "email", "phone", "empresa", "description", "disponibilidad", "privacidad"}
    if not set(datos).issubset(campos_permitidos):
        raise HTTPException(status_code=400, detail="Campos no permitidos")
    campos = ", ".join(f"{campo} = :{campo}" for campo in datos)
    datos["volunteer_id"] = volunteer_id
    result = db.execute(
        text(f"""UPDATE public.volunteers SET {campos} WHERE id = :volunteer_id RETURNING id, name, email, phone, empresa, description, disponibilidad, privacidad"""),
        datos,
    )
    updated = result.mappings().first()
    if updated is None:
        db.rollback()
        raise HTTPException(status_code=404, detail="Voluntario no encontrado")
    db.commit()
    return dict(updated)


def delete_volunteer(db: Session, volunteer_id: int) -> dict:
    enrollments = db.execute(
        text("""SELECT COUNT(*) FROM public.enrollments WHERE volunteer_id = :id"""),
        {"id": volunteer_id},
    ).scalar_one()
    if enrollments > 0:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar un voluntario que tiene solicitudes o inscripciones asociadas.",
        )
    result = db.execute(
        text("""DELETE FROM public.volunteers WHERE id = :id RETURNING id"""),
        {"id": volunteer_id},
    )
    deleted = result.mappings().first()
    if deleted is None:
        raise HTTPException(status_code=404, detail="Voluntario no encontrado")
    db.commit()
    return {"mensaje": "Voluntario eliminado correctamente", "id": deleted["id"]}