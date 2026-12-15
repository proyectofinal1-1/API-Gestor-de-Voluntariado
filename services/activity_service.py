from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from dependencies.database import SessionLocal


def get_activities(db: Session = None):
    if db is None:
        db = SessionLocal()
    result = db.execute(text("""
        SELECT
            a.*,
            s.plazas_ocupadas,
            s.plazas_totales,
            s.plazas_disponibles
        FROM public.activities a
        INNER JOIN public.activity_spots s
            ON a.id = s.activity_id
        ORDER BY a.id
    """))
    actividades = []
    for row in result.mappings().all():
        actividad = dict(row)
        actividad.update(get_activity_classes(db, actividad["id"]))
        actividades.append(actividad)
    return actividades


def get_activity(db: Session, activity_id: int):
    result = db.execute(text("""
        SELECT
            a.*,
            s.plazas_ocupadas,
            s.plazas_totales,
            s.plazas_disponibles
        FROM public.activities a
        INNER JOIN public.activity_spots s
            ON a.id = s.activity_id
        WHERE a.id = :id
    """), {"id": activity_id})
    activity = result.mappings().first()
    if activity is None:
        return None
    actividad = dict(activity)
    actividad.update(get_activity_classes(db, activity_id))
    return actividad


def create_activity(db: Session, activity: "Activity") -> dict:
    from models.activities import Activity as ActivityModel
    datos = activity.model_dump(exclude={"class_ids"})
    result = db.execute(text("""
        INSERT INTO public.activities
        (
            title,
            description,
            date,
            start_time,
            location,
            spots,
            category,
            modality,
            image
        )
        VALUES
        (
            :title,
            :description,
            :date,
            :start_time,
            :location,
            :spots,
            :category,
            :modality,
            :image
        )
        RETURNING *
    """), datos)
    new_activity = dict(result.mappings().one())
    save_activity_classes(db, new_activity["id"], activity.class_ids)
    new_activity.update(get_activity_classes(db, new_activity["id"]))
    db.commit()
    return new_activity


def update_activity(db: Session, activity_id: int, activity: "Activity") -> dict:
    from models.activities import Activity as ActivityModel
    existing = db.execute(
        text("""SELECT id FROM public.activities WHERE id = :id FOR UPDATE"""),
        {"id": activity_id},
    ).mappings().first()
    if existing is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    occupied = db.execute(
        text("""SELECT COUNT(*) FROM public.enrollments WHERE activity_id = :id AND status IN ('pending', 'accepted')"""),
        {"id": activity_id},
    ).scalar_one()
    if activity.spots < occupied:
        raise HTTPException(
            status_code=409,
            detail=(f"No puedes establecer {activity.spots} plazas. Actualmente hay {occupied} plazas ocupadas."),
        )
    datos = activity.model_dump(exclude={"class_ids"})
    result = db.execute(
        text("""UPDATE public.activities SET title = :title, description = :description, date = :date, start_time = :start_time, location = :location, spots = :spots, category = :category, modality = :modality, image = :image WHERE id = :id RETURNING *"""),
        {**datos, "id": activity_id},
    )
    updated = dict(result.mappings().one())
    save_activity_classes(db, activity_id, activity.class_ids)
    updated.update(get_activity_classes(db, activity_id))
    db.commit()
    return updated


def delete_activity(db: Session, activity_id: int) -> dict:
    activity = db.execute(
        text("""SELECT id FROM public.activities WHERE id = :id FOR UPDATE"""),
        {"id": activity_id},
    ).mappings().first()
    if activity is None:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    enrollments = db.execute(
        text("""SELECT COUNT(*) FROM public.enrollments WHERE activity_id = :id"""),
        {"id": activity_id},
    ).scalar_one()
    if enrollments > 0:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar una actividad que tiene solicitudes o inscripciones asociadas.",
        )
    db.execute(text("""DELETE FROM public.activities WHERE id = :id"""), {"id": activity_id})
    db.commit()
    return {"mensaje": "Actividad eliminada correctamente", "id": activity_id}


def get_activity_classes(db: Session, activity_id: int):
    result = db.execute(
        text("""SELECT c.id, c.name FROM public.activity_classes ac INNER JOIN public.classes c ON c.id = ac.class_id WHERE ac.activity_id = :activity_id ORDER BY c.name"""),
        {"activity_id": activity_id},
    )
    clases = [dict(row) for row in result.mappings().all()]
    class_ids = [clase["id"] for clase in clases]
    return {"clases": clases, "class_ids": class_ids}


def save_activity_classes(db: Session, activity_id: int, class_ids: list[int]):
    class_ids = list(dict.fromkeys(class_ids))
    if class_ids:
        for class_id in class_ids:
            existe = db.execute(
                text("""SELECT id FROM public.classes WHERE id = :class_id"""),
                {"class_id": class_id},
            ).first()
            if existe is None:
                from fastapi import HTTPException
                raise HTTPException(status_code=400, detail=f"La clase con ID {class_id} no existe.")
    db.execute(text("""DELETE FROM public.activity_classes WHERE activity_id = :activity_id"""), {"activity_id": activity_id})
    for class_id in class_ids:
        db.execute(
            text("""INSERT INTO public.activity_classes (activity_id, class_id) VALUES (:activity_id, :class_id)"""),
            {"activity_id": activity_id, "class_id": class_id},
        )