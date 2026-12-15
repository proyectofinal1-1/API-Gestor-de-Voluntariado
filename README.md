# 🤝 API - Gestor de Voluntariado (Backend)

API RESTful desarrollada con **FastAPI** para la gestión integral de actividades, clases, inscripciones y participantes de voluntariado. Incluye un módulo de **estadísticas** y un **chatbot integrado** basado en preguntas frecuentes (FAQs) e IA/procesamiento de lenguaje para asistir a los usuarios.

---

## 🛠️ Tecnologías Utilizadas

* **Lenguaje:** Python 3.10+
* **Framework:** FastAPI
* **Servidor ASGI:** Uvicorn
* **Base de datos:** [Ej. PostgreSQL / MySQL / SQLite] *(configurada en `database.py` y `dependencies/database.py`)*
* **Módulos extra:** Chatbot integrado (`chatbot_backend/`) y generación de métricas (`statistics.py` y `routers/statistics.py`)

---

## 📋 Requisitos Previos

* [Python](https://python.org) (v3.10 o superior)
* Gestor de paquetes `pip`

---

## ⚙️ Instalación y Configuración

1. **Clona el repositorio:**
   ```bash
   git clone https://github.com
   cd API-Gestor-de-Voluntariado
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
* **Gestión de Voluntariado (`routers/` y `models/`):** Endpoints y esquemas para administrar actividades, clases, voluntarios e inscripciones.
* **Chatbot Asistente (`chatbot_backend/`):** Módulo conversacional apoyado en `faqs.json` para resolver dudas frecuentes de los voluntarios.
* **Estadísticas (`statistics.py` y `routers/statistics.py`):** Cálculo y exposición de métricas sobre participación, actividades y estado de las inscripciones.

---

## 📁 Estructura del Proyecto

```text
API-Gestor-de-Voluntariado/
├── chatbot_backend/          # Lógica y recursos del asistente virtual
│   ├── __init__.py
│   ├── chatbot.py            # Procesamiento y respuestas del chatbot
│   └── faqs.json             # Base de conocimiento de preguntas frecuentes
├── config/                   # Configuración general de la aplicación
│   ├── __init__.py
│   └── settings.py           # Variables y ajustes del proyecto
├── dependencies/             # Inyección de dependencias
│   ├── __init__.py
│   └── database.py           # Gestión de sesiones y dependencias de BD
├── models/                   # Modelos y esquemas de datos
│   ├── __init__.py
│   ├── activities.py         # Esquemas de actividades
│   ├── enrollments.py        # Esquemas de inscripciones
│   ├── statistics.py         # Esquemas de estadísticas
│   └── volunteers.py         # Esquemas de voluntarios
├── routers/                  # Endpoints y rutas de la API
│   ├── __init__.py
│   ├── activities.py         # Rutas de actividades
│   ├── classes.py            # Rutas de clases
│   ├── enrollments.py        # Rutas de inscripciones
│   ├── statistics.py         # Rutas de estadísticas
│   └── volunteers.py         # Rutas de voluntarios
├── services/                 # Lógica de negocio y servicios auxiliares
├── utils/                    # Utilidades y funciones de apoyo
│   ├── __init__.py
│   └── activity_classes.py   # Utilidades para gestión de clases y actividades
├── .env                      # Variables de entorno (no subir a Git)
├── .gitignore                # Archivos y carpetas ignorados por Git
├── database.py               # Configuración principal de la base de datos
├── main.py                   # Punto de entrada de la aplicación FastAPI
├── package-lock.json         # Bloqueo de dependencias de Node.js (si aplica)
├── package.json              # Configuración/dependencias de Node.js (si aplica)
├── README.md                 # Documentación del proyecto
├── requirements.txt          # Dependencias de Python
└── statistics.py             # Cálculo y lógica de métricas/estadísticas
```

---

## 👥 Participantes

Este proyecto fue desarrollado gracias a la colaboración de:

* **Emiliano**
* **Oscar**
* **Paula**
* **Kritzia**
* **Jonatan**

---

## 📄 Licencia

Este proyecto está bajo la Licencia [MIT](LICENSE).

