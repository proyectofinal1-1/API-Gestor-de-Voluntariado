
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from datetime import datetime, time
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import SessionLocal

app = FastAPI(
    title="API Gestor de Voluntariado",
    version="1.0"
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Activity(BaseModel):
    title: str
    description: str
    date: datetime
    start_time: time
    location: str

@app.get("/")
def root():
    return {
        "mensaje": "API de Gestor de Voluntariado funcionando"
    }

@app.get("/salud")
def salud():
    return {"status": "ok"}

@app.get("/activities")
def get_activities(db: Session = Depends(get_db)):
    result = db.execute(
        text("SELECT * FROM public.activities ORDER BY id")
    )
    return [dict(row) for row in result.mappings().all()]

@app.get("/activities/{activity_id}")
def get_activity(
    activity_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("SELECT * FROM public.activities WHERE id = :id"),
        {"id": activity_id}
    )

    activity = result.mappings().first()

    if activity is None:
        return {"mensaje": "Actividad no encontrada"}

    return dict(activity)

@app.post("/activities")
def create_activity(
    activity: Activity,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            INSERT INTO public.activities
            (title, description, date, start_time, location)
            VALUES
            (:title, :description, :date, :start_time, :location)
            RETURNING *
        """),
        activity.model_dump()
    )

    db.commit()
    return dict(result.mappings().one())
