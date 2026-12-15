# 🤝 API - Gestor de Voluntariado (Backend)

API RESTful desarrollada con **FastAPI** para la gestión integral de actividades y participantes de voluntariado. Incluye un módulo de **estadísticas** y un **chatbot integrado** basado en preguntas frecuentes (FAQs) e IA/procesamiento de lenguaje para asistir a los usuarios.

---

## 🛠️ Tecnologías Utilizadas

* **Lenguaje:** Python 3.10+
* **Framework:** FastAPI
* **Servidor ASGI:** Uvicorn
* **Base de datos:** [Ej. PostgreSQL / MySQL / SQLite] *(configurada en `database.py`)*
* **Módulos extra:** Chatbot integrado (`chatbot_backend`) y generación de métricas (`statistics.py`)

---

## 📋 Requisitos Previos

* [Python](https://python.org) (v3.10 o superior)
* Gestor de paquetes `pip`

---

## ⚙️ Instalación y Configuración

1. **Clona el repositorio:**
   ```bash
   git clone https://github.com
   cd API-Gestor-de-voluntariado
   ```

2. **Crea y activa un entorno virtual (`.venv`):**
   * En **Windows**:
     ```bash
     python -m venv .venv
     .venv\Scripts\activate
     ```
   * En **Linux/macOS**:
     ```bash
     python -m venv .venv
     source .venv/bin/activate
     ```

3. **Instala las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configura las variables de entorno:**
   Crea un archivo `.env` en la raíz del proyecto con tus credenciales (conexión a la base de datos, claves de API para el chatbot, etc.):
   ```env
   DATABASE_URL="tu_cadena_de_conexion"
   API_KEY="tu_clave_secreta_si_aplica"
   ```

---

## ▶️ Ejecución

Inicia el servidor de desarrollo ejecutando `main.py`:

```bash
fastapi dev main.py
```
*(O alternativamente con Uvicorn: `uvicorn main:app --reload`)*

---

## 📖 Documentación de la API

Una vez levantado el servidor, puedes explorar y probar todos los endpoints desde la documentación interactiva generada automáticamente:

* **Swagger UI:** `http://localhost:8000/docs`
* **ReDoc:** `http://localhost:8000/redoc`

### Funcionalidades principales

* **Gestión de Voluntariado (`main.py`):** Endpoints principales para crear, consultar, actualizar y gestionar voluntarios y proyectos/eventos.
* **Chatbot Asistente (`chatbot_backend/`):** Módulo conversacional apoyado en `faqs.json` para resolver dudas frecuentes de los voluntarios.
* **Estadísticas (`statistics.py`):** Cálculo y exposición de métricas sobre participación, horas de voluntariado o estado de los proyectos.

---

## 📁 Estructura del Proyecto

```text
API-Gestor-de-voluntariado/
├── chatbot_backend/       # Lógica y recursos del asistente virtual
│   ├── chatbot.py         # Procesamiento y respuestas del chatbot
│   └── faqs.json          # Base de conocimiento de preguntas frecuentes
├── .env                   # Variables de entorno (no subir a Git)
├── .gitignore             # Archivos ignorados por Git
├── database.py            # Configuración y conexión a la base de datos
├── main.py                # Punto de entrada de la aplicación FastAPI y rutas
├── README.md              # Documentación del proyecto
├── requirements.txt       # Dependencias de Python
└── statistics.py          # Lógica para el cálculo de estadísticas y métricas
```

---

## 📄 Licencia

Este proyecto está bajo la Licencia [MIT](LICENSE).
