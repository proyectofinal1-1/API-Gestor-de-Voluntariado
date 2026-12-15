from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from dependencies.database import get_db
from models.volunteers import VolunteerCreate, VolunteerUpdate
from services.volunteer_service import (
    get_volunteers,
    get_volunteer,
    create_volunteer,
    update_volunteer,
    delete_volunteer,
)

router = APIRouter(prefix="/volunteers", tags=["Voluntarios"])


@router.get("", response_model=list)
def get_volunteers_endpoint(db: Session = Depends(get_db)):
    return get_volunteers(db)


@router.get("/{volunteer_id}", response_model=dict)
def get_volunteer_endpoint(volunteer_id: int, db: Session = Depends(get_db)):
    volunteer = get_volunteer(db, volunteer_id)
    if volunteer is None:
        raise HTTPException(status_code=404, detail="Voluntario no encontrado")
    return volunteer


@router.post("", response_model=dict)
def create_volunteer_endpoint(volunteer: VolunteerCreate, db: Session = Depends(get_db)):
    return create_volunteer(db, volunteer)


@router.put("/{volunteer_id}", response_model=dict)
def update_volunteer_endpoint(volunteer_id: int, volunteer: VolunteerUpdate, db: Session = Depends(get_db)):
    return update_volunteer(db, volunteer_id, volunteer)


@router.delete("/{volunteer_id}", response_model=dict)
def delete_volunteer_endpoint(volunteer_id: int, db: Session = Depends(get_db)):
    return delete_volunteer(db, volunteer_id)