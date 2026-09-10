# ══════════════════════════════════════════════════════════════
# backend/routers/analisis.py
# Endpoint principal: recibe archivos (ZIP o individuales) y
# devuelve el resultado del análisis CC + CCE en formato JSON.
# ══════════════════════════════════════════════════════════════

import os
import tempfile
import shutil
from fastapi import APIRouter, UploadFile, File, Depends
from fastapi.responses import JSONResponse
from typing import List
from sqlalchemy.orm import Session

from core.auditor import auditar
from db.database import get_db
from db import repository

router = APIRouter()


def _persistir(db: Session, nombre_proyecto: str, path: str, resultado: dict) -> dict:
    """
    Guarda el resultado en la BD y adjunta el id_proyecto generado.
    Si algo falla al guardar, NO rompe la respuesta del análisis:
    devuelve el resultado igual y registra el error en 'errores'.
    """
    try:
        id_proyecto = repository.guardar_desde_auditor(
            db, nombre_proyecto, path, resultado
        )
        resultado["id_proyecto"] = id_proyecto
    except Exception as e:
        resultado.setdefault("errores", []).append(f"Error al guardar en BD: {e}")
    return resultado


@router.post("/analizar/zip")
async def analizar_zip(
    archivo: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Recibe un archivo ZIP, lo guarda temporalmente,
    ejecuta el pipeline de auditoría, PERSISTE el resultado en la BD
    y lo devuelve. El archivo temporal se elimina al finalizar.
    """
    # Crear archivo temporal para el ZIP subido
    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmp:
        contenido = await archivo.read()
        tmp.write(contenido)
        ruta_temporal = tmp.name

    try:
        resultado = auditar(ruta_temporal)
        nombre_proyecto = archivo.filename or "Proyecto (ZIP)"
        resultado = _persistir(db, nombre_proyecto, nombre_proyecto, resultado)
        return JSONResponse(content=resultado)
    finally:
        # Siempre limpiamos el archivo temporal, incluso si falla
        if os.path.exists(ruta_temporal):
            os.remove(ruta_temporal)


@router.post("/analizar/archivos")
async def analizar_archivos(
    archivos: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    """
    Recibe uno o varios archivos de código individuales,
    los guarda en una carpeta temporal, ejecuta el análisis,
    PERSISTE el resultado en la BD y lo devuelve. La carpeta
    temporal se elimina al finalizar, incluso si ocurre un error.
    """
    carpeta_temporal = tempfile.mkdtemp(prefix="cc_auditor_")

    try:
        nombres = []
        for archivo in archivos:
            ruta_destino = os.path.join(carpeta_temporal, archivo.filename)
            contenido = await archivo.read()
            with open(ruta_destino, "wb") as f:
                f.write(contenido)
            nombres.append(archivo.filename)

        resultado = auditar(carpeta_temporal)
        # Nombre del proyecto: si es 1 archivo usa su nombre, si son varios lo indica
        nombre_proyecto = (
            nombres[0] if len(nombres) == 1
            else f"Proyecto ({len(nombres)} archivos)"
        )
        resultado = _persistir(db, nombre_proyecto, ", ".join(nombres), resultado)
        return JSONResponse(content=resultado)
    finally:
        shutil.rmtree(carpeta_temporal, ignore_errors=True)


@router.get("/salud")
async def verificar_salud():
    """Endpoint simple para verificar que el backend está activo."""
    return {"estado": "activo", "servicio": "cc_auditor_backend"}
