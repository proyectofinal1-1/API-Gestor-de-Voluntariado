<<<<<<< HEAD
=======
import os
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from dotenv import load_dotenv

# Cargar variables del archivo .env
load_dotenv()
>>>>>>> 805daff091cb21f8f1c1716a762ad528353057bc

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

# Configurar CORS para permitir peticiones desde tu frontend (React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # En producción puedes poner la URL de tu frontend en Render
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Conexión a la base de datos de Supabase
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Faltan SUPABASE_URL o SUPABASE_KEY en el archivo .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Modelos de datos (esquemas para crear y actualizar)
class VolunteerCreate(BaseModel):
    name: str
    email: str
    phone: str
    status: str = "pending"

class VolunteerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[str] = None

# Rutas de comprobación
@app.get("/")
def root():
    return {
        "mensaje": "API de Gestor de Voluntariado funcionando"
    }

@app.get("/salud")
def salud():
    return {"status": "ok"}

<<<<<<< HEAD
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
=======
# 1. LEER (Read): Obtener todos los voluntarios
@app.get("/volunteers")
def get_volunteers():
    response = supabase.table("volunteers").select("*").order("id").execute()
    return response.data

# 2. CREAR (Create): Añadir un nuevo voluntario
@app.post("/volunteers")
def create_volunteer(volunteer: VolunteerCreate):
    response = supabase.table("volunteers").insert(volunteer.model_dump()).execute()
    return response.data

# 3. ACTUALIZAR (Update): Modificar un voluntario por su ID
@app.put("/volunteers/{volunteer_id}")
def update_volunteer(volunteer_id: int, volunteer: VolunteerUpdate):
    # Filtramos solo los campos que el usuario envió para actualizar
    datos_actualizar = {k: v for k, v in volunteer.model_dump().items() if v is not None}
    
    if not datos_actualizar:
        raise HTTPException(status_code=400, detail="No se enviaron datos para actualizar")
        
    response = supabase.table("volunteers").update(datos_actualizar).eq("id", volunteer_id).execute()
    return response.data

# 4. ELIMINAR (Delete): Borrar un voluntario por su ID
@app.delete("/volunteers/{volunteer_id}")
def delete_volunteer(volunteer_id: int):
    response = supabase.table("volunteers").delete().eq("id", volunteer_id).execute()
    return {"mensaje": f"Voluntario con ID {volunteer_id} eliminado", "data": response.data}
>>>>>>> 805daff091cb21f8f1c1716a762ad528353057bc
