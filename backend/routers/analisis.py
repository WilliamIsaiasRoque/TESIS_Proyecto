# ══════════════════════════════════════════════════════════════
# backend/routers/analisis.py
# Endpoint principal: recibe archivos (ZIP o individuales) y
# devuelve el resultado del análisis CC + CCE en formato JSON.
# ══════════════════════════════════════════════════════════════

import os
import tempfile
import shutil
from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse
from typing import List

from core.auditor import auditar

router = APIRouter()


@router.post("/analizar/zip")
async def analizar_zip(archivo: UploadFile = File(...)):
    """
    Recibe un archivo ZIP, lo guarda temporalmente,
    ejecuta el pipeline de auditoría y devuelve el resultado.
    El archivo temporal se elimina al finalizar.
    """
    # Crear archivo temporal para el ZIP subido
    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tmp:
        contenido = await archivo.read()
        tmp.write(contenido)
        ruta_temporal = tmp.name

    try:
        resultado = auditar(ruta_temporal)
        return JSONResponse(content=resultado)
    finally:
        # Siempre limpiamos el archivo temporal, incluso si falla
        if os.path.exists(ruta_temporal):
            os.remove(ruta_temporal)


@router.post("/analizar/archivos")
async def analizar_archivos(archivos: List[UploadFile] = File(...)):
    """
    Recibe uno o varios archivos de código individuales,
    los guarda en una carpeta temporal, ejecuta el análisis
    y devuelve el resultado. La carpeta temporal se elimina
    al finalizar, incluso si ocurre un error.
    """
    carpeta_temporal = tempfile.mkdtemp(prefix="cc_auditor_")

    try:
        for archivo in archivos:
            ruta_destino = os.path.join(carpeta_temporal, archivo.filename)
            contenido = await archivo.read()
            with open(ruta_destino, "wb") as f:
                f.write(contenido)

        resultado = auditar(carpeta_temporal)
        return JSONResponse(content=resultado)
    finally:
        shutil.rmtree(carpeta_temporal, ignore_errors=True)


@router.get("/salud")
async def verificar_salud():
    """Endpoint simple para verificar que el backend está activo."""
    return {"estado": "activo", "servicio": "cc_auditor_backend"}
