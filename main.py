import os
from contextlib import contextmanager
from typing import Optional
from urllib.parse import unquote, urlparse

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pg8000.dbapi
from pydantic import BaseModel
from dotenv import load_dotenv

# Cargar variables de entorno (.env)
load_dotenv()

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

# Configurar CORS para permitir peticiones desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("Falta DATABASE_URL en el archivo .env")

DATABASE_SSL_ROOT_CERT = os.getenv("DATABASE_SSL_ROOT_CERT")
database_url = urlparse(DATABASE_URL)
if database_url.scheme not in ("postgres", "postgresql") or not database_url.hostname:
    raise ValueError("DATABASE_URL debe ser una URL válida de PostgreSQL")

database_name = unquote(database_url.path.lstrip("/"))
database_user = unquote(database_url.username or "")
database_password = unquote(database_url.password or "")
if not database_name or not database_user:
    raise ValueError("DATABASE_URL debe incluir el usuario y el nombre de la base de datos")


@contextmanager
def database_connection():
    connection = pg8000.dbapi.connect(
        host=database_url.hostname,
        port=database_url.port or 5432,
        database=database_name,
        user=database_user,
        password=database_password,
        ssl_context=None,
    )

    try:
        yield connection
    finally:
        connection.close()

def rows_as_dicts(cursor):
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]

# Modelos de datos
class VolunteerCreate(BaseModel):
    name: str
    email: str
    phone: int
    status: str = "pending"

class VolunteerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = None

# Rutas base de tu nuevo código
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
# 1. LEER (Read): Obtener todos los voluntarios
@app.get("/volunteers")
# --- Métodos CRUD de Voluntarios ---

# 1. LEER: Obtener todos los voluntarios
@app.get("/volunteers")
def get_volunteers():
    with database_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM volunteers ORDER BY id")
        return rows_as_dicts(cursor)

# 2. CREAR: Añadir un nuevo voluntario
@app.post("/volunteers")
def create_volunteer(volunteer: VolunteerCreate):
    with database_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO volunteers (name, email, phone, status) "
            "VALUES (%s, %s, %s, %s) RETURNING *",
            (volunteer.name, volunteer.email, volunteer.phone, volunteer.status),
        )
        data = rows_as_dicts(cursor)
        connection.commit()
        return data

# 3. ACTUALIZAR: Modificar un voluntario por su ID
@app.put("/volunteers/{volunteer_id}")
def update_volunteer(volunteer_id: int, volunteer: VolunteerUpdate):
    datos_actualizar = {k: v for k, v in volunteer.model_dump().items() if v is not None}
    
    if not datos_actualizar:
        raise HTTPException(status_code=400, detail="No se enviaron datos para actualizar")
        
    campos = ", ".join(f"{campo} = %s" for campo in datos_actualizar)
    with database_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            f"UPDATE volunteers SET {campos} WHERE id = %s RETURNING *",
            (*datos_actualizar.values(), volunteer_id),
        )
        data = rows_as_dicts(cursor)
        connection.commit()
        return data

# 4. ELIMINAR: Borrar un voluntario por su ID
@app.delete("/volunteers/{volunteer_id}")
def delete_volunteer(volunteer_id: int):
    with database_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM volunteers WHERE id = %s RETURNING *",
            (volunteer_id,),
        )
        data = rows_as_dicts(cursor)
        connection.commit()
        return {"mensaje": f"Voluntario con ID {volunteer_id} eliminado", "data": data}
