import os
import logging
from typing import Optional, Literal

from fastapi import APIRouter, FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from database import SessionLocal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from database import SessionLocal
from chatbot_backend import chatbot
import statistics  # <--- Importa tu archivo estadisticas.py
from chatbot_backend import chatbot
import logging


# ==========================================
# CONFIGURACIÓN DE FASTAPI
# ==========================================

app = FastAPI(title="API Gestor de Voluntariado", version="1.3")




# ==========================================
# CONEXIÓN A LA BASE DE DATOS
# ==========================================

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# ==========================================
# CONFIGURACIÓN CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://frontend-gestor-de-voluntariado.vercel.app",
        "http://localhost:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Conectar las rutas del chatbot
app.include_router(chatbot.router)
app.include_router(statistics.router)


# ==========================================
# MODELOS PYDANTIC
# ==========================================

class Activity(BaseModel):
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    date: str
    start_time: str
    location: str = Field(min_length=1)
    spots: int = Field(ge=1)
    category: str = Field(min_length=1)
    modality: str = Field(min_length=1)
    image: str = Field(min_length=1)

    class_ids: list[int] = Field(default_factory=list)


class ClassCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)

class VolunteerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: Optional[str] = None
    empresa: str = Field(min_length=1, max_length=150)
    description: Optional[str] = None
    disponibilidad: str = Field(min_length=1)
    privacidad: bool
    activities: list[int] = Field(min_length=1, max_length=3)


class VolunteerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    empresa: Optional[str] = None
    description: Optional[str] = None
    disponibilidad: Optional[str] = None
    privacidad: Optional[bool] = None


class EnrollmentStatusUpdate(BaseModel):
    status: Literal["pending", "accepted", "denied"]


class AttendanceUpdate(BaseModel):
    attendance_status: Literal["pending", "attended", "absent"]
    hours: float = Field(default=0, ge=0, le=24)

# ==========================================
# FUNCIONES AUXILIARES DE CLASES
# ==========================================

def obtener_clases_actividad(db: Session, activity_id: int):

    result = db.execute(
        text("""
            SELECT
                c.id,
                c.name
            FROM public.activity_classes ac
            INNER JOIN public.classes c
                ON c.id = ac.class_id
            WHERE ac.activity_id = :activity_id
            ORDER BY c.name
        """),
        {"activity_id": activity_id}
    )

    clases = [dict(row) for row in result.mappings().all()]

    return {
        "clases": clases,
        "class_ids": [clase["id"] for clase in clases]
    }


def guardar_clases_actividad(
    db: Session,
    activity_id: int,
    class_ids: list[int]
):
    class_ids = list(dict.fromkeys(class_ids))

    if class_ids:
        for class_id in class_ids:
            existe = db.execute(
                text("""
                    SELECT id
                    FROM public.classes
                    WHERE id = :class_id
                """),
                {"class_id": class_id}
            ).first()

            if existe is None:
                raise HTTPException(
                    status_code=400,
                    detail=f"La clase con ID {class_id} no existe."
                )

    db.execute(
        text("""
            DELETE FROM public.activity_classes
            WHERE activity_id = :activity_id
        """),
        {"activity_id": activity_id}
    )

    for class_id in class_ids:
        db.execute(
            text("""
                INSERT INTO public.activity_classes
                    (activity_id, class_id)
                VALUES
                    (:activity_id, :class_id)
            """),
            {
                "activity_id": activity_id,
                "class_id": class_id
            }
        )
# ==========================================
# RUTAS GENERALES
# ==========================================

@app.get("/")
def root():
    return {"mensaje": "API de Gestor de Voluntariado funcionando"}


@app.get("/salud")
def salud():
    return {"status": "ok"}

# ==========================================
# CLASES
# ==========================================

# Obtener todas las clases

@app.get("/classes")
def get_classes(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT id, name
        FROM public.classes
        ORDER BY name
    """))

    return [dict(row) for row in result.mappings().all()]


# Crear una clase

@app.post("/classes")
def create_class(data: ClassCreate, db: Session = Depends(get_db)):

    name = data.name.strip().upper()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="El nombre de la clase no puede estar vacío."
        )

    try:
        result = db.execute(
            text("""
                INSERT INTO public.classes (name)
                VALUES (:name)
                RETURNING id, name
            """),
            {"name": name}
        )

        new_class = dict(result.mappings().one())

        db.commit()

        return new_class

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Esta clase ya existe."
        )

    except Exception:
        db.rollback()

        logging.exception("Error creando una clase")

        raise HTTPException(
            status_code=500,
            detail="Error al crear la clase."
        )

# ==========================================
# ACTIVIDADES
# ==========================================

# Obtener todas las actividades

@app.get("/activities")
def get_activities(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT
            a.*,
            s.plazas_ocupadas,
            s.plazas_totales,
            s.plazas_disponibles
        FROM public.activities a
        INNER JOIN public.activity_spots s
            ON a.id = s.activity_id
        ORDER BY a.id
    """))

    actividades = []

    for row in result.mappings().all():

        actividad = dict(row)

        actividad.update(
            obtener_clases_actividad(db, actividad["id"])
        )

        actividades.append(actividad)

    return actividades


# Obtener una actividad por ID

@app.get("/activities/{activity_id}")
def get_activity(activity_id: int, db: Session = Depends(get_db)):

    result = db.execute(
        text("""
            SELECT
                a.*,
                s.plazas_ocupadas,
                s.plazas_totales,
                s.plazas_disponibles
            FROM public.activities a
            INNER JOIN public.activity_spots s
                ON a.id = s.activity_id
            WHERE a.id = :id
        """),
        {"id": activity_id}
    )

    activity = result.mappings().first()

    if activity is None:
        raise HTTPException(
            status_code=404,
            detail="Actividad no encontrada"
        )

    actividad = dict(activity)

    actividad.update(
        obtener_clases_actividad(db, activity_id)
    )

    return actividad


# Crear actividad

@app.post("/activities")
def create_activity(activity: Activity, db: Session = Depends(get_db)):

    try:
        datos = activity.model_dump(exclude={"class_ids"})

        result = db.execute(
            text("""
                INSERT INTO public.activities
                (
                    title,
                    description,
                    date,
                    start_time,
                    location,
                    spots,
                    category,
                    modality,
                    image
                )
                VALUES
                (
                    :title,
                    :description,
                    :date,
                    :start_time,
                    :location,
                    :spots,
                    :category,
                    :modality,
                    :image
                )
                RETURNING *
            """),
            datos
        )

        new_activity = dict(result.mappings().one())

        # Guardar las clases asignadas
        guardar_clases_actividad(
            db,
            new_activity["id"],
            activity.class_ids
        )

        new_activity.update(
            obtener_clases_actividad(db, new_activity["id"])
        )

        db.commit()

        return new_activity

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()

        logging.exception("Error creando actividad")

        raise HTTPException(
            status_code=500,
            detail="Error al crear la actividad"
        )


# Editar actividad

@app.put("/activities/{activity_id}")
def update_activity(
    activity_id: int,
    activity: Activity,
    db: Session = Depends(get_db)
):

    try:
        existing = (
            db.execute(
                text("""
                    SELECT id
                    FROM public.activities
                    WHERE id = :id
                    FOR UPDATE
                """),
                {"id": activity_id},
            )
            .mappings()
            .first()
        )

        if existing is None:
            raise HTTPException(
                status_code=404,
                detail="Actividad no encontrada"
            )

        occupied = db.execute(
            text("""
                SELECT COUNT(*)
                FROM public.enrollments
                WHERE activity_id = :id
                AND status IN ('pending', 'accepted')
            """),
            {"id": activity_id}
        ).scalar_one()

        if activity.spots < occupied:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"No puedes establecer {activity.spots} plazas. "
                    f"Actualmente hay {occupied} plazas ocupadas."
                )
            )

        datos = activity.model_dump(exclude={"class_ids"})

        result = db.execute(
            text("""
                UPDATE public.activities
                SET
                    title = :title,
                    description = :description,
                    date = :date,
                    start_time = :start_time,
                    location = :location,
                    spots = :spots,
                    category = :category,
                    modality = :modality,
                    image = :image
                WHERE id = :id
                RETURNING *
            """),
            {
                **datos,
                "id": activity_id
            }
        )

        updated = dict(result.mappings().one())

        # Actualizar las clases asignadas
        guardar_clases_actividad(
            db,
            activity_id,
            activity.class_ids
        )

        updated.update(
            obtener_clases_actividad(db, activity_id)
        )

        db.commit()

        return updated

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()

        logging.exception(
            "Error actualizando actividad ID %s",
            activity_id
        )

        raise HTTPException(
            status_code=500,
            detail="Error al actualizar la actividad"
        )


# Eliminar actividad

@app.delete("/activities/{activity_id}")
def delete_activity(activity_id: int, db: Session = Depends(get_db)):

    try:
        activity = (
            db.execute(
                text("""
                    SELECT id
                    FROM public.activities
                    WHERE id = :id
                    FOR UPDATE
                """),
                {"id": activity_id},
            )
            .mappings()
            .first()
        )

        if activity is None:
            raise HTTPException(
                status_code=404,
                detail="Actividad no encontrada"
            )

        enrollments = db.execute(
            text("""
                SELECT COUNT(*)
                FROM public.enrollments
                WHERE activity_id = :id
            """),
            {"id": activity_id}
        ).scalar_one()

        if enrollments > 0:
            raise HTTPException(
                status_code=409,
                detail=(
                    "No se puede eliminar una actividad "
                    "que tiene solicitudes o inscripciones asociadas."
                )
            )

        db.execute(
            text("""
                DELETE FROM public.activities
                WHERE id = :id
            """),
            {"id": activity_id}
        )

        db.commit()

        return {
            "mensaje": "Actividad eliminada correctamente",
            "id": activity_id
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()

        logging.exception(
            "Error eliminando actividad ID %s",
            activity_id
        )

        raise HTTPException(
            status_code=500,
            detail="Error al eliminar la actividad"
        )
# ==========================================
# VOLUNTARIOS
# ==========================================

# Obtener todos los voluntarios

@app.get("/volunteers")
def get_volunteers(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT
            id,
            name,
            email,
            phone,
            empresa,
            description,
            disponibilidad,
            privacidad
        FROM public.volunteers
        ORDER BY id
    """))

    return [dict(row) for row in result.mappings().all()]


# Obtener un voluntario por ID

@app.get("/volunteers/{volunteer_id}")
def get_volunteer(volunteer_id: int, db: Session = Depends(get_db)):

    result = db.execute(
        text("""
            SELECT
                id,
                name,
                email,
                phone,
                empresa,
                description,
                disponibilidad,
                privacidad
            FROM public.volunteers
            WHERE id = :id
        """),
        {"id": volunteer_id},
    )

    volunteer = result.mappings().first()

    if volunteer is None:
        raise HTTPException(status_code=404, detail="Voluntario no encontrado")

    return dict(volunteer)


# ==========================================
# SOLICITUDES / INSCRIPCIONES
# ==========================================

# Obtener todas las solicitudes

@app.get("/admin/requests")
def get_requests(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT
            e.id AS id,
            e.volunteer_id,
            e.activity_id,
            e.status,
            e.attended,
            e.attendance_status,
            e.hours,

            v.name,
            v.email,
            v.phone,
            v.empresa,
            v.description,
            v.disponibilidad,
            v.privacidad,

            a.title AS activity_title,
            a.date AS activity_date,
            a.start_time AS activity_start_time,
            a.location AS activity_location

        FROM public.enrollments e

        INNER JOIN public.volunteers v
            ON v.id = e.volunteer_id

        INNER JOIN public.activities a
            ON a.id = e.activity_id

        ORDER BY e.id DESC
    """))

    return [dict(row) for row in result.mappings().all()]


# Cambiar el estado de una solicitud

@app.patch("/enrollments/{enrollment_id}/status")
def update_enrollment_status(
    enrollment_id: int,
    data: EnrollmentStatusUpdate,
    db: Session = Depends(get_db)
):
    try:
        enrollment = (
            db.execute(
                text("""
                    SELECT
                        e.id,
                        e.activity_id,
                        e.status,
                        a.spots
                    FROM public.enrollments e
                    INNER JOIN public.activities a
                        ON a.id = e.activity_id
                    WHERE e.id = :id
                    FOR UPDATE OF a, e
                """),
                {"id": enrollment_id},
            )
            .mappings()
            .first()
        )

        if enrollment is None:
            raise HTTPException(
                status_code=404,
                detail="Solicitud no encontrada"
            )

        new_status = data.status

        # Pending y accepted reservan plaza.
        # Denied no reserva plaza.

        if new_status in ("pending", "accepted"):

            occupied = db.execute(
                text("""
                    SELECT COUNT(*)
                    FROM public.enrollments
                    WHERE activity_id = :activity_id
                    AND status IN ('pending', 'accepted')
                    AND id != :enrollment_id
                """),
                {
                    "activity_id": enrollment["activity_id"],
                    "enrollment_id": enrollment_id,
                },
            ).scalar_one()

            if occupied >= enrollment["spots"]:
                raise HTTPException(
                    status_code=409,
                    detail="No hay plazas disponibles para esta actividad",
                )

        # Actualizar estado de la solicitud

        result = db.execute(
            text("""
                UPDATE public.enrollments
                SET
                    status = CAST(:status AS VARCHAR),
                    attendance_status = CASE
                        WHEN CAST(:status AS VARCHAR) = 'accepted'
                        THEN attendance_status
                        ELSE 'pending'
                    END,
                    attended = CASE
                        WHEN CAST(:status AS VARCHAR) = 'accepted'
                        THEN attended
                        ELSE FALSE
                    END,
                    hours = CASE
                        WHEN CAST(:status AS VARCHAR) = 'accepted'
                        THEN hours
                        ELSE 0
                    END
                WHERE id = :id
                RETURNING *
            """),
            {
                "status": new_status,
                "id": enrollment_id
            }
        )

        updated = result.mappings().one()

        db.commit()

        return {
            "mensaje": "Estado de la solicitud actualizado correctamente",
            "enrollment": dict(updated),
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()

        logger.exception(
            "Error al actualizar la solicitud con ID %s",
            enrollment_id
        )

        raise HTTPException(
            status_code=500,
            detail="Error al actualizar la solicitud"
        )

        logging.exception(
            "ERROR ACTUALIZANDO ENROLLMENT ID %s",
            enrollment_id
        )

        raise HTTPException(
            status_code=500,
            detail="No se ha podido actualizar la solicitud. Inténtalo de nuevo más tarde."
        )


# Registrar asistencia y horas

@app.patch("/enrollments/{enrollment_id}/attendance")
def update_attendance(
    enrollment_id: int, data: AttendanceUpdate, db: Session = Depends(get_db)
):

    try:
        enrollment = (
            db.execute(
                text("""
                    SELECT id, status
                    FROM public.enrollments
                    WHERE id = :id
                    FOR UPDATE
                """),
                {"id": enrollment_id},
            )
            .mappings()
            .first()
        )

        if enrollment is None:
            raise HTTPException(status_code=404, detail="Inscripción no encontrada")

        if enrollment["status"] != "accepted":
            raise HTTPException(
                status_code=409,
                detail="Solo se puede registrar asistencia en solicitudes aceptadas"
            )

        horas_registradas = (
            data.hours if data.attendance_status == "attended" else 0
        )

        result = db.execute(
            text("""
                UPDATE public.enrollments
                SET
                    attendance_status = :attendance_status,
                    attended = :attended,
                    hours = :hours
                WHERE id = :id
                RETURNING *
            """),
            {
                "attendance_status": data.attendance_status,
                "attended": data.attendance_status == "attended",
                "hours": horas_registradas,
                "id": enrollment_id,
            },
        )

        updated = result.mappings().one()

        db.commit()

        return {
            "mensaje": "Asistencia y horas actualizadas correctamente",
            "enrollment": dict(updated),
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al registrar la asistencia")


# ==========================================
# REGISTRAR VOLUNTARIO E INSCRIPCIONES
# ==========================================

@app.post("/volunteers")
def create_volunteer(volunteer: VolunteerCreate, db: Session = Depends(get_db)):

    if not volunteer.privacidad:
        raise HTTPException(
            status_code=400, detail="Debes aceptar la política de privacidad"
        )

    if len(set(volunteer.activities)) != len(volunteer.activities):
        raise HTTPException(
            status_code=400,
            detail="No puedes seleccionar la misma actividad varias veces",
        )

    try:
        activity_ids = sorted(volunteer.activities)

        # Comprobar disponibilidad

        for activity_id in activity_ids:

            result = db.execute(
                text("""
                    SELECT id, spots
                    FROM public.activities
                    WHERE id = :id
                    FOR UPDATE
                """),
                {"id": activity_id},
            )

            activity = result.mappings().first()

            if activity is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"La actividad {activity_id} no existe"
                )

            occupied = db.execute(
                text("""
                    SELECT COUNT(*)
                    FROM public.enrollments
                    WHERE activity_id = :activity_id
                    AND status IN ('pending', 'accepted')
                """),
                {"activity_id": activity_id},
            ).scalar_one()

            if occupied >= activity["spots"]:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        f"La actividad {activity_id} "
                        "no tiene plazas disponibles"
                    ),
                )

        # Crear voluntario.
        # Ya no se utiliza volunteers.status.

        result = db.execute(
            text("""
                INSERT INTO public.volunteers
                (
                    name,
                    email,
                    phone,
                    empresa,
                    description,
                    disponibilidad,
                    privacidad
                )
                VALUES
                (
                    :name,
                    :email,
                    :phone,
                    :empresa,
                    :description,
                    :disponibilidad,
                    :privacidad
                )
                RETURNING
                    id,
                    name,
                    email,
                    phone,
                    empresa,
                    description,
                    disponibilidad,
                    privacidad
            """),
            {
                "name": volunteer.name,
                "email": volunteer.email,
                "phone": volunteer.phone,
                "empresa": volunteer.empresa,
                "description": volunteer.description,
                "disponibilidad": volunteer.disponibilidad,
                "privacidad": volunteer.privacidad,
            },
        )

        new_volunteer = dict(result.mappings().one())

        # Crear inscripciones pendientes.
        # Cada inscripción reserva una plaza.

        for activity_id in activity_ids:

            db.execute(
                text("""
                    INSERT INTO public.enrollments
                    (
                        volunteer_id,
                        activity_id,
                        attended,
                        hours,
                        status
                    )
                    VALUES
                    (
                        :volunteer_id,
                        :activity_id,
                        FALSE,
                        0,
                        'pending'
                    )
                """),
                {
                    "volunteer_id": new_volunteer["id"],
                    "activity_id": activity_id
                },
            )

        db.commit()

        return {
            "mensaje": "Voluntario registrado correctamente",
            "volunteer": new_volunteer,
            "activities": activity_ids,
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()

        error_message = str(error)

        if "volunteers_email_key" in error_message:
            raise HTTPException(
                status_code=409,
                detail="Ya existe un voluntario con ese correo electrónico",
            )

        raise HTTPException(
            status_code=500,
            detail="Error al registrar el voluntario"
        )


# ==========================================
# ACTUALIZAR VOLUNTARIO
# ==========================================

@app.put("/volunteers/{volunteer_id}")
def update_volunteer(
    volunteer_id: int,
    volunteer: VolunteerUpdate,
    db: Session = Depends(get_db)
):

    datos = {
        key: value
        for key, value in volunteer.model_dump().items()
        if value is not None
    }

    if not datos:
        raise HTTPException(
            status_code=400,
            detail="No se enviaron datos para actualizar"
        )

    campos_permitidos = {
        "name",
        "email",
        "phone",
        "empresa",
        "description",
        "disponibilidad",
        "privacidad",
    }

    if not set(datos).issubset(campos_permitidos):
        raise HTTPException(status_code=400, detail="Campos no permitidos")

    campos = ", ".join(f"{campo} = :{campo}" for campo in datos)

    datos["volunteer_id"] = volunteer_id

    try:
        result = db.execute(
            text(f"""
                UPDATE public.volunteers
                SET {campos}
                WHERE id = :volunteer_id
                RETURNING
                    id,
                    name,
                    email,
                    phone,
                    empresa,
                    description,
                    disponibilidad,
                    privacidad
            """),
            datos,
        )

        updated = result.mappings().first()

        if updated is None:
            db.rollback()
            raise HTTPException(status_code=404, detail="Voluntario no encontrado")

        db.commit()

        return dict(updated)

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar el voluntario"
        )


# ==========================================
# ELIMINAR VOLUNTARIO
# ==========================================

@app.delete("/volunteers/{volunteer_id}")
def delete_volunteer(volunteer_id: int, db: Session = Depends(get_db)):

    try:
        enrollments = db.execute(
            text("""
                SELECT COUNT(*)
                FROM public.enrollments
                WHERE volunteer_id = :id
            """),
            {"id": volunteer_id},
        ).scalar_one()

        if enrollments > 0:
            raise HTTPException(
                status_code=409,
                detail=(
                    "No se puede eliminar un voluntario "
                    "que tiene solicitudes o inscripciones asociadas."
                ),
            )

        result = db.execute(
            text("""
                DELETE FROM public.volunteers
                WHERE id = :id
                RETURNING id
            """),
            {"id": volunteer_id},
        )

        deleted = result.mappings().first()

        if deleted is None:
            raise HTTPException(status_code=404, detail="Voluntario no encontrado")

        db.commit()

        return {
            "mensaje": "Voluntario eliminado correctamente",
            "id": deleted["id"]
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al eliminar el voluntario"
        )