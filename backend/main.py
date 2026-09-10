# ══════════════════════════════════════════════════════════════
# backend/main.py
# Punto de entrada del backend. Levanta el servidor FastAPI,
# habilita CORS para que el frontend pueda hacer peticiones,
# y registra las rutas de análisis.
#
# Ejecución local:
#   uvicorn main:app --reload --port 8000
#
# Ejecución en Docker: ver Dockerfile
# ══════════════════════════════════════════════════════════════

import sys
import os

# Asegura que Python encuentre los módulos del proyecto
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routers import analisis, consultas

# ── Base de datos ────────────────────────────────────────────
from db.database import Base, engine
from db import models  # noqa: F401  (registra las tablas)

# Crea las 3 tablas si no existen (para 3 tablas no hace falta Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CC Auditor API",
    description="API de auditoría automatizada de Complejidad Ciclomática (CC) y Complejidad Ciclomática Extendida (CCE)",
    version="2.0.0"
)

# ── CORS ─────────────────────────────────────────────────────
# Permite que el frontend (servido desde otro origen/puerto)
# pueda hacer peticiones a este backend sin ser bloqueado
# por la política de mismo origen del navegador.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # en producción, restringir al dominio real
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Rutas de la API ──────────────────────────────────────────
app.include_router(analisis.router, prefix="/api")
app.include_router(consultas.router, prefix="/api")


@app.get("/")
async def raiz():
    """Ruta raíz — confirma que el backend está corriendo."""
    return {
        "servicio": "CC Auditor API",
        "version": "2.0.0",
        "endpoints": [
            "POST /api/analizar/zip",
            "POST /api/analizar/archivos",
            "GET  /api/proyectos",
            "GET  /api/proyectos/{id}",
            "GET  /api/salud",
            "GET  /docs (documentación interactiva Swagger)"
        ]
    }
