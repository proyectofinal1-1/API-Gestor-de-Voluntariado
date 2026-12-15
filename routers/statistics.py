from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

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