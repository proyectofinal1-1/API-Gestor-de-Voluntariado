from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import text
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import SessionLocal

router = APIRouter(prefix="/estadisticas", tags=["Estadísticas"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/resumen")
def obtener_resumen(db: Session = Depends(get_db)):

    resultado = db.execute(text("""
            SELECT
                v.id,
                v.name AS nombre,
                v.email,
                COUNT(e.id) AS actividades,
                COALESCE(SUM(e.hours), 0) AS horas
            FROM public.volunteers v
            INNER JOIN public.enrollments e
                ON e.volunteer_id = v.id
            WHERE e.attended = TRUE
              AND e.attendance_status = 'attended'
            GROUP BY v.id, v.name, v.email
            ORDER BY horas DESC, v.name ASC
        """)).mappings().all()

    voluntarios = [
        {
            "id": row["id"],
            "nombre": row["nombre"],
            "email": row["email"],
            "actividades": row["actividades"],
            "horas": float(row["horas"]),
        }
        for row in resultado
    ]

    total_voluntarios = len(voluntarios)
    total_horas = sum(v["horas"] for v in voluntarios)
    total_participaciones = sum(v["actividades"] for v in voluntarios)

    media_horas = total_horas / total_voluntarios if total_voluntarios else 0

    return {
        "resumen": {
            "voluntarios_participantes": total_voluntarios,
            "horas_realizadas": round(total_horas, 2),
            "participaciones_completadas": total_participaciones,
            "media_horas": round(media_horas, 2),
        },
        "voluntarios": voluntarios,
    }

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