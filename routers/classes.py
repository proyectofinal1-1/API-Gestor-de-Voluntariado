from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from dependencies.database import get_db
from models.volunteers import ClassCreate

router = APIRouter(prefix="/classes", tags=["Clases"])


@router.get("", response_model=list)
def get_classes_endpoint(db: Session = Depends(get_db)):
    result = db.execute(text("""SELECT id, name FROM public.classes ORDER BY name"""))
    return [dict(row) for row in result.mappings().all()]


@router.post("", response_model=dict)
def create_class_endpoint(data: ClassCreate, db: Session = Depends(get_db)):
    name = data.name.strip().upper()
    if not name:
        raise HTTPException(status_code=400, detail="El nombre de la clase no puede estar vacío.")
    try:
        result = db.execute(
            text("""INSERT INTO public.classes (name) VALUES (:name) RETURNING id, name"""),
            {"name": name},
        )
        new_class = dict(result.mappings().one())
        db.commit()
        return new_class
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al crear la clase.")