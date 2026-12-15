from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from pydantic import BaseModel
from dependencies.database import get_db
from services.statistics_service import get_resumen, get_horas_por_mes, get_acciones_por_lugar

router = APIRouter(prefix="/estadisticas", tags=["Estadísticas"])


@router.get("/resumen", response_model=dict)
def obtener_resumen(db: Session = Depends(get_db)):
    return get_resumen(db)


@router.get("/horas-por-mes")
def obtener_horas_por_mes(user_email: str = Header(...), db: Session = Depends(get_db)):
    from services.statistics_service import get_horas_por_mes as _get_horas_por_mes
    return _get_horas_por_mes(db, user_email)


@router.get("/acciones-por-lugar")
def obtener_acciones_por_lugar(user_email: str = Header(...), db: Session = Depends(get_db)):
    from services.statistics_service import get_acciones_por_lugar as _get_acciones_por_lugar
    return _get_acciones_por_lugar(db, user_email)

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
