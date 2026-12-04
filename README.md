# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Backend (FastAPI y PostgreSQL)

Configura `DATABASE_URL` en `.env` con la URL de conexión PostgreSQL. Si el certificado TLS de la base no está en la lista de confianza del sistema, configura también `DATABASE_SSL_ROOT_CERT` con la ruta al certificado CA descargado del proveedor:

```env
DATABASE_URL=postgresql://usuario:contraseña@host:5432/base
DATABASE_SSL_ROOT_CERT=C:\ruta\al\certificado.pem
```

Inicia la API desde PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Con el servidor en marcha, abre `http://127.0.0.1:8000/docs`. La base de datos debe tener la tabla `volunteers`.

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.
