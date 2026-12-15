from sqlalchemy import text
from sqlalchemy.orm import Session

from dependencies.database import SessionLocal


def get_resumen(db: Session = None):
    if db is None:
        db = SessionLocal()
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


def get_horas_por_mes(db: Session = None, user_email: str = None):
    if db is None:
        db = SessionLocal()
    result = db.execute(text("SELECT * FROM public.get_volunteer_hours_by_month()"))
    return [dict(row) for row in result.mappings().all()]


def get_acciones_por_lugar(db: Session = None, user_email: str = None):
    if db is None:
        db = SessionLocal()
    result = db.execute(text("SELECT * FROM public.get_actions_by_location()"))
    return [dict(row) for row in result.mappings().all()]