
from fastapi import APIRouter, Depends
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


@router.get("/resumen")
def obtener_resumen(db: Session = Depends(get_db)):

    resultado = db.execute(
        text("""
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
        """)
    ).mappings().all()

    voluntarios = [
        {
            "id": row["id"],
            "nombre": row["nombre"],
            "email": row["email"],
            "actividades": row["actividades"],
            "horas": float(row["horas"])
        }
        for row in resultado
    ]

    total_voluntarios = len(voluntarios)
    total_horas = sum(v["horas"] for v in voluntarios)
    total_participaciones = sum(v["actividades"] for v in voluntarios)

    media_horas = (
        total_horas / total_voluntarios
        if total_voluntarios else 0
    )

    return {
        "resumen": {
            "voluntarios_participantes": total_voluntarios,
            "horas_realizadas": round(total_horas, 2),
            "participaciones_completadas": total_participaciones,
            "media_horas": round(media_horas, 2)
        },
        "voluntarios": voluntarios
    }
