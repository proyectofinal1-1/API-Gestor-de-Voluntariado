import os
from typing import List

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("Falta DATABASE_URL en las variables de entorno")

CORS_ORIGINS: List[str] = [
    "https://frontend-gestor-de-voluntariado.vercel.app",
    "http://localhost:5173",
]