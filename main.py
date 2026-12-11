import os
from typing import Annotated, Optional, Literal

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Depends, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import SessionLocal

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True,
)


async def upload_media(file: UploadFile, folder: str = "voluntariado") -> dict:
    try:
        result = cloudinary.uploader.upload(
            file.file,
            folder=folder,
            resource_type="auto",
        )
        return {
            "public_id": result["public_id"],
            "url": result["secure_url"],
        }
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al subir archivo a Cloudinary: {exc}",
        )
    finally:
        await file.close()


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

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.on_event("startup")
def ensure_image_column():
    """Asegura que la tabla activities tenga la columna image_url."""
    db = SessionLocal()
    try:
        db.execute(text("""
            ALTER TABLE public.activities
            ADD COLUMN IF NOT EXISTS image_url TEXT
        """))
        db.commit()
    except Exception as exc:
        db.rollback()
        print(f"Aviso al preparar image_url: {exc}")
    finally:
        db.close()


class Activity(BaseModel):
    title: str
    description: str
    date: str
    start_time: str
    location: str
    spots: int = Field(ge=0)
    image_url: Optional[str] = None


class VolunteerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: Optional[str] = None
    empresa: str = Field(min_length=1, max_length=150)
    disponibilidad: str = Field(min_length=1)
    privacidad: bool
    activities: list[int] = Field(min_length=1, max_length=3)


class VolunteerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    empresa: Optional[str] = None
    disponibilidad: Optional[str] = None
    privacidad: Optional[bool] = None
    status: Optional[Literal["pending", "accepted"]] = None




@app.get("/")
def root():
    return {
        "mensaje": "API de Gestor de Voluntariado funcionando"
    }


@app.get("/salud")
def salud():
    return {"status": "ok"}




# Obtener todas las actividades con sus plazas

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

    return [
        dict(row)
        for row in result.mappings().all()
    ]



@app.get("/activities/{activity_id}")
def get_activity(
    activity_id: int,
    db: Session = Depends(get_db)
):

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

    return dict(activity)


@app.post("/activities")
def create_activity(
    activity: Activity,
    db: Session = Depends(get_db)
):

    payload = activity.model_dump()
    result = db.execute(
        text("""
            INSERT INTO public.activities
            (title, description, date, start_time, location, spots, image_url)
            VALUES
            (:title, :description, :date, :start_time, :location, :spots, :image_url)
            RETURNING *
        """),
        payload
    )

    # Crear fila de plazas si no existe el trigger
    nueva = result.mappings().one()
    try:
        db.execute(
            text("""
                INSERT INTO public.activity_spots (activity_id, plazas_totales, plazas_ocupadas, plazas_disponibles)
                VALUES (:id, :spots, 0, :spots)
                ON CONFLICT DO NOTHING
            """),
            {"id": nueva["id"], "spots": payload["spots"]},
        )
    except Exception:
        pass

    db.commit()

    return dict(nueva)





@app.put("/activities/{activity_id}")
def update_activity(
    activity_id: int,
    activity: Activity,
    db: Session = Depends(get_db)
):
    payload = activity.model_dump()
    payload["activity_id"] = activity_id

    result = db.execute(
        text("""
            UPDATE public.activities
            SET title = :title,
                description = :description,
                date = :date,
                start_time = :start_time,
                location = :location,
                spots = :spots,
                image_url = :image_url
            WHERE id = :activity_id
            RETURNING *
        """),
        payload
    )

    updated = result.mappings().first()
    if updated is None:
        db.rollback()
        raise HTTPException(status_code=404, detail="Actividad no encontrada")

    # Actualizar plazas totales si existe activity_spots
    try:
        db.execute(
            text("""
                UPDATE public.activity_spots
                SET plazas_totales = :spots,
                    plazas_disponibles = GREATEST(:spots - plazas_ocupadas, 0)
                WHERE activity_id = :activity_id
            """),
            {"spots": payload["spots"], "activity_id": activity_id},
        )
    except Exception:
        pass

    db.commit()
    return dict(updated)


@app.delete("/activities/{activity_id}")
def delete_activity(
    activity_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            DELETE FROM public.activities
            WHERE id = :id
            RETURNING id
        """),
        {"id": activity_id}
    )
    deleted = result.mappings().first()
    if deleted is None:
        db.rollback()
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    db.commit()
    return {"mensaje": "Actividad eliminada correctamente", "id": deleted["id"]}


# Obtener todos los voluntarios

@app.get("/volunteers")
def get_volunteers(db: Session = Depends(get_db)):

    result = db.execute(text("""
        SELECT *
        FROM public.volunteers
        ORDER BY id
    """))

    return [
        dict(row)
        for row in result.mappings().all()
    ]




@app.get("/volunteers/{volunteer_id}")
def get_volunteer(
    volunteer_id: int,
    db: Session = Depends(get_db)
):

    result = db.execute(
        text("""
            SELECT *
            FROM public.volunteers
            WHERE id = :id
        """),
        {"id": volunteer_id}
    )

    volunteer = result.mappings().first()

    if volunteer is None:
        raise HTTPException(
            status_code=404,
            detail="Voluntario no encontrado"
        )

    return dict(volunteer)




@app.post("/volunteers")
def create_volunteer(
    volunteer: VolunteerCreate,
    db: Session = Depends(get_db)
):

    # Comprobar aceptación de privacidad

    if not volunteer.privacidad:
        raise HTTPException(
            status_code=400,
            detail="Debes aceptar la política de privacidad"
        )

    # Evitar actividades duplicadas

    if len(set(volunteer.activities)) != len(volunteer.activities):
        raise HTTPException(
            status_code=400,
            detail="No puedes seleccionar la misma actividad varias veces"
        )

    try:

        activity_ids = sorted(volunteer.activities)

   

        for activity_id in activity_ids:

            result = db.execute(
                text("""
                    SELECT id, spots
                    FROM public.activities
                    WHERE id = :id
                    FOR UPDATE
                """),
                {"id": activity_id}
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
                """),
                {"activity_id": activity_id}
            ).scalar_one()

            if occupied >= activity["spots"]:
                raise HTTPException(
                    status_code=409,
                    detail=f"La actividad {activity_id} no tiene plazas disponibles"
                )

      

        result = db.execute(
            text("""
                INSERT INTO public.volunteers
                (
                    name,
                    email,
                    phone,
                    status,
                    empresa,
                    disponibilidad,
                    privacidad
                )
                VALUES
                (
                    :name,
                    :email,
                    :phone,
                    'pending',
                    :empresa,
                    :disponibilidad,
                    :privacidad
                )
                RETURNING *
            """),
            {
                "name": volunteer.name,
                "email": volunteer.email,
                "phone": volunteer.phone,
                "empresa": volunteer.empresa,
                "disponibilidad": volunteer.disponibilidad,
                "privacidad": volunteer.privacidad
            }
        )

        new_volunteer = dict(result.mappings().one())

      

        for activity_id in activity_ids:

            db.execute(
                text("""
                    INSERT INTO public.enrollments
                    (
                        volunteer_id,
                        activity_id,
                        attended,
                        hours
                    )
                    VALUES
                    (
                        :volunteer_id,
                        :activity_id,
                        FALSE,
                        0
                    )
                """),
                {
                    "volunteer_id": new_volunteer["id"],
                    "activity_id": activity_id
                }
            )

  

        db.commit()

        return {
            "mensaje": "Voluntario registrado correctamente",
            "volunteer": new_volunteer,
            "activities": activity_ids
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
                detail="Ya existe un voluntario con ese correo electrónico"
            )

        raise HTTPException(
            status_code=500,
            detail="Error al registrar el voluntario"
        )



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
        "disponibilidad",
        "privacidad",
        "status"
    }

    if not set(datos).issubset(campos_permitidos):
        raise HTTPException(
            status_code=400,
            detail="Campos no permitidos"
        )

    campos = ", ".join(
        f"{campo} = :{campo}"
        for campo in datos
    )

    datos["volunteer_id"] = volunteer_id

    try:

        result = db.execute(
            text(f"""
                UPDATE public.volunteers
                SET {campos}
                WHERE id = :volunteer_id
                RETURNING *
            """),
            datos
        )

        updated = result.mappings().first()

        if updated is None:
            db.rollback()

            raise HTTPException(
                status_code=404,
                detail="Voluntario no encontrado"
            )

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




@app.delete("/volunteers/{volunteer_id}")
def delete_volunteer(
    volunteer_id: int,
    db: Session = Depends(get_db)
):

    result = db.execute(
        text("""
            DELETE FROM public.volunteers
            WHERE id = :id
            RETURNING id
        """),
        {"id": volunteer_id}
    )

    deleted = result.mappings().first()

    if deleted is None:
        db.rollback()

        raise HTTPException(
            status_code=404,
            detail="Voluntario no encontrado"
        )

    db.commit()

    return {
        "mensaje": "Voluntario eliminado correctamente",
        "id": deleted["id"]
    }




@app.post("/upload")
async def upload_file_endpoint(file: Annotated[UploadFile, File()]):
    uploaded = await upload_media(file)
    return {
        "filename": file.filename,
        "public_id": uploaded["public_id"],
        "url": uploaded["url"],
    }