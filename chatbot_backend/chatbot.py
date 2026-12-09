import json
import unicodedata
from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/chat", tags=["Chatbot"])

# Carga el archivo faqs.json ubicado en esta misma carpeta
RUTA_FAQS = Path(__file__).parent / "faqs.json"
with open(RUTA_FAQS, "r", encoding="utf-8") as archivo:
    base_faqs = json.load(archivo)

class MensajeUsuario(BaseModel):
    mensaje: str

def normalizar_texto(texto: str) -> str:
    texto = texto.lower()
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )

@router.post("/")
def responder_faq(datos: MensajeUsuario):
    pregunta_limpia = normalizar_texto(datos.mensaje)
    
    for item in base_faqs:
        for palabra in item["palabras_clave"]:
            if normalizar_texto(palabra) in pregunta_limpia:
                return {"respuesta": item["respuesta"]}
                
    return {
        "respuesta": "Por el momento no dispongo de información suficiente para responder a esa pregunta. Puedes consultar el apartado de Actividades o Sobre nosotros."
    }
