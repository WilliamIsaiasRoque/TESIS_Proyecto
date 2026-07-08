# ══════════════════════════════════════════════════════════════
# utils/file_walker.py
# Recorre carpetas y ZIPs devolviendo contenido de texto.
# Sin cambios respecto a v1.
# ══════════════════════════════════════════════════════════════

import os
import zipfile
from utils.language_detector import es_archivo_soportado

CARPETAS_IGNORADAS = {
    ".git", "__pycache__", "node_modules", ".idea",
    "bin", "build", "dist", "target", ".vscode"
}


def leer_archivo_texto(ruta: str) -> str:
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        with open(ruta, "r", encoding="latin-1") as f:
            return f.read()


def recorrer_carpeta(ruta_carpeta: str) -> list:
    archivos = []
    for raiz, carpetas, ficheros in os.walk(ruta_carpeta):
        carpetas[:] = [c for c in carpetas if c not in CARPETAS_IGNORADAS]
        for fichero in ficheros:
            ruta_completa = os.path.join(raiz, fichero)
            if not es_archivo_soportado(ruta_completa):
                continue
            try:
                contenido = leer_archivo_texto(ruta_completa)
                nombre_mostrar = os.path.relpath(ruta_completa, ruta_carpeta)
                archivos.append((ruta_completa, nombre_mostrar, contenido))
            except Exception:
                continue
    return archivos


def recorrer_zip(ruta_zip: str) -> list:
    archivos = []
    with zipfile.ZipFile(ruta_zip, "r") as zf:
        for nombre_interno in zf.namelist():
            partes = nombre_interno.replace("\\", "/").split("/")
            if any(p in CARPETAS_IGNORADAS for p in partes):
                continue
            if nombre_interno.endswith("/"):
                continue
            if not es_archivo_soportado(nombre_interno):
                continue
            try:
                datos = zf.read(nombre_interno)
                try:
                    contenido = datos.decode("utf-8")
                except UnicodeDecodeError:
                    contenido = datos.decode("latin-1")
                archivos.append((nombre_interno, nombre_interno, contenido))
            except Exception:
                continue
    return archivos


def procesar_entrada(ruta: str) -> list:
    if not os.path.exists(ruta):
        raise FileNotFoundError(f"La ruta no existe: {ruta}")
    if os.path.isfile(ruta) and ruta.lower().endswith(".zip"):
        return recorrer_zip(ruta)
    if os.path.isdir(ruta):
        return recorrer_carpeta(ruta)
    if os.path.isfile(ruta) and es_archivo_soportado(ruta):
        contenido = leer_archivo_texto(ruta)
        nombre_mostrar = os.path.basename(ruta)
        return [(ruta, nombre_mostrar, contenido)]
    raise ValueError(f"Archivo no soportado: {ruta}")
