# API — Gestor de Voluntariado

FastAPI + PostgreSQL/Supabase + **Cloudinary**.

## Instalar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Rellena en `.env`:
- `DATABASE_URL`
- `CLOUDINARY_CLOUD_NAME`
- `CLOUDINARY_API_KEY`
- `CLOUDINARY_API_SECRET`

```bash
uvicorn main:app --reload
```

Docs: http://127.0.0.1:8000/docs

## Cloudinary

`POST /upload` (multipart, campo `file`) → devuelve `{ url, public_id, filename }`.

Las actividades aceptan `image_url` al crear/editar.

## Endpoints principales

| Método | Ruta | Acción |
|--------|------|--------|
| GET | `/activities` | Listar actividades |
| POST | `/activities` | Crear (incluye `image_url`) |
| PUT | `/activities/{id}` | Actualizar |
| DELETE | `/activities/{id}` | Eliminar |
| POST | `/upload` | Subir imagen a Cloudinary |
| GET/POST | `/volunteers` | Voluntarios |
