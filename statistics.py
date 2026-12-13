from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session
from database import SessionLocal

router = APIRouter(prefix="/estadisticas", tags=["Estadísticas"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class AdminLogin(BaseModel):
    email: str
    password: str

def verificar_admin(email: str, db: Session):
    result = db.execute(
        text("SELECT role FROM public.volunteers WHERE email = :email"),
        {"email": email}
    ).mappings().first()

    if not result or result["role"] != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado: solo administradores")

# --- AQUÍ SE REEMPLAZÓ EL BLOQUE DE LOGIN ---
@router.post("/login")
def login_admin(credenciales: AdminLogin, db: Session = Depends(get_db)):
    user = db.execute(
        text("""
            SELECT email, role 
            FROM public.volunteers 
            WHERE email = :email 
            AND password = crypt(:password, password)
        """),
        {"email": credenciales.email, "password": credenciales.password}
    ).mappings().first()

    if not user:
        raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos")

    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado: no eres administrador")

    return {"mensaje": "Login exitoso", "email": user["email"]}
# --------------------------------------------

@router.get("/horas-por-mes")
def obtener_horas_por_mes(
    user_email: str = Header(...), 
    db: Session = Depends(get_db)
):
    verificar_admin(user_email, db)
    result = db.execute(text("SELECT * FROM public.get_volunteer_hours_by_month()"))
    return [dict(row) for row in result.mappings().all()]

@router.get("/acciones-por-lugar")
def obtener_acciones_por_lugar(
    user_email: str = Header(...), 
    db: Session = Depends(get_db)
):
    verificar_admin(user_email, db)
    result = db.execute(text("SELECT * FROM public.get_actions_by_location()"))
    return [dict(row) for row in result.mappings().all()]
