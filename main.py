from fastapi import FastAPI

app = FastAPI(title="API Gestor de Voluntariado", version="1.0")

@app.get("/")
def root():
    return {"mensaje": "API de Gestor de Voluntariado funcionando"}

@app.get("/salud")
def salud():
    return {"status": "ok"}
