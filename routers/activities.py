
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from dependencies.database import get_db
from models.activities import Activity
from models.volunteers import VolunteerCreate, VolunteerUpdate
from models.enrollments import EnrollmentStatusUpdate, AttendanceUpdate
from services.activity_service import (
    get_activities,
    get_activity,
    create_activity,
    update_activity,
    delete_activity,
    get_activity_classes,
    save_activity_classes,
)
from typing import List

router = APIRouter(prefix="/activities", tags=["Actividades"])


@router.get("", response_model=List[dict])
def get_activities_endpoint(db: Session = Depends(get_db)):
    return get_activities(db)


@router.get("/{activity_id}", response_model=dict)
def get_activity_endpoint(activity_id: int, db: Session = Depends(get_db)):
    return get_activity(db, activity_id)


@router.post("", response_model=dict)
def create_activity_endpoint(activity: Activity, db: Session = Depends(get_db)):
    return create_activity(db, activity)


@router.put("/{activity_id}", response_model=dict)
def update_activity_endpoint(activity_id: int, activity: Activity, db: Session = Depends(get_db)):
    return update_activity(db, activity_id, activity)


@router.delete("/{activity_id}", response_model=dict)
def delete_activity_endpoint(activity_id: int, db: Session = Depends(get_db)):
    return delete_activity(db, activity_id)
