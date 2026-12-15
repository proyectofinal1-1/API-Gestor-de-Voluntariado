from sqlalchemy import text
from sqlalchemy.orm import Session

from fastapi import HTTPException


def obtener_clases_actividad(db: Session, activity_id: int):
    result = db.execute(
        text("""SELECT c.id, c.name FROM public.activity_classes ac INNER JOIN public.classes c ON c.id = ac.class_id WHERE ac.activity_id = :activity_id ORDER BY c.name"""),
        {"activity_id": activity_id},
    )
    clases = [dict(row) for row in result.mappings().all()]
    class_ids = [clase["id"] for clase in clases]
    return {"clases": clases, "class_ids": class_ids}


def guardar_clases_actividad(db: Session, activity_id: int, class_ids: list[int]):
    class_ids = list(dict.fromkeys(class_ids))
    if class_ids:
        for class_id in class_ids:
            existe = db.execute(
                text("SELECT id FROM public.classes WHERE id = :class_id"),
                {"class_id": class_id},
            ).first()
            if existe is None:
                raise HTTPException(status_code=400, detail=f"La clase con ID {class_id} no existe.")
    db.execute(
        text("DELETE FROM public.activity_classes WHERE activity_id = :activity_id"),
        {"activity_id": activity_id},
    )
    for class_id in class_ids:
        db.execute(
            text("INSERT INTO public.activity_classes (activity_id, class_id) VALUES (:activity_id, :class_id)"),
            {"activity_id": activity_id, "class_id": class_id},
        )