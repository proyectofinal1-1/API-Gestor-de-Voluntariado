import logging
from typing import Optional, Literal

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from config.settings import CORS_ORIGINS
from dependencies.database import get_db, SessionLocal
from routers.activities import router as activities_router
from routers.volunteers import router as volunteers_router
from routers.classes import router as classes_router
from routers.enrollments import router as enrollments_router
from routers.statistics import router as statistics_router
from chatbot_backend import chatbot
import statistics

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
# ==========================================
# CONFIGURACIÓN DE FASTAPI
# ==========================================

app = FastAPI(title="API Gestor de Voluntariado", version="1.3")


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"mensaje": "API de Gestor de Voluntariado funcionando"}


@app.get("/salud")
def salud():
    return {"status": "ok"}


app.include_router(activities_router)
app.include_router(volunteers_router)
app.include_router(classes_router)
app.include_router(enrollments_router)
app.include_router(statistics_router)
app.include_router(chatbot.router)