import os
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from dotenv import load_dotenv

# Cargar variables de entorno (.env)
load_dotenv()

app = FastAPI(title="API Gestor de Voluntariado", version="1.0")

# Configurar CORS para permitir peticiones desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Conexión a Supabase
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Faltan SUPABASE_URL o SUPABASE_KEY en el archivo .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Modelos de datos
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

# Rutas base de tu nuevo código
@app.get("/")
def root():
    return {"mensaje": "API de Gestor de Voluntariado funcionando"}

@app.get("/salud")
def salud():
    return {"status": "ok"}

# --- Métodos CRUD de Voluntarios ---

# 1. LEER: Obtener todos los voluntarios
@app.get("/volunteers")
def get_volunteers():
    response = supabase.table("volunteers").select("*").order("id").execute()
    return response.data

# 2. CREAR: Añadir un nuevo voluntario
@app.post("/volunteers")
def create_volunteer(volunteer: VolunteerCreate):
    response = supabase.table("volunteers").insert(volunteer.model_dump()).execute()
    return response.data

# 3. ACTUALIZAR: Modificar un voluntario por su ID
@app.put("/volunteers/{volunteer_id}")
def update_volunteer(volunteer_id: int, volunteer: VolunteerUpdate):
    datos_actualizar = {k: v for k, v in volunteer.model_dump().items() if v is not None}
    
    if not datos_actualizar:
        raise HTTPException(status_code=400, detail="No se enviaron datos para actualizar")
        
    response = supabase.table("volunteers").update(datos_actualizar).eq("id", volunteer_id).execute()
    return response.data

# 4. ELIMINAR: Borrar un voluntario por su ID
@app.delete("/volunteers/{volunteer_id}")
def delete_volunteer(volunteer_id: int):
    response = supabase.table("volunteers").delete().eq("id", volunteer_id).execute()
    return {"mensaje": f"Voluntario con ID {volunteer_id} eliminado", "data": response.data}
