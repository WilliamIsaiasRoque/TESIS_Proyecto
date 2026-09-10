# ══════════════════════════════════════════════════════════════
# backend/db/repository.py
# Capa de acceso a datos: guarda y consulta auditorías.
#
# guardar_desde_auditor() está ajustada a la salida REAL de
# core/auditor.py::auditar(), así el router solo hace UNA llamada.
# ══════════════════════════════════════════════════════════════
from sqlalchemy.orm import Session

from db.models import Proyecto, Archivo, Detalle


def _normalizar_ruta(ruta: str) -> str:
    """
    Unifica los separadores de ruta a "/".

    Es necesario porque el origen varía: los ZIP usan siempre "/", mientras que
    os.path.relpath() en Windows devuelve "\\". Normalizar garantiza que el
    campo path se almacene de forma consistente sea cual sea el sistema
    operativo o el tipo de carga (ZIP, carpeta o archivo suelto).
    """
    return (ruta or "").replace("\\", "/").strip("/")


def guardar_desde_auditor(
    db: Session,
    nombre_proyecto: str,
    path: str,
    salida_auditar: dict,
) -> int:
    """
    Persiste el resultado de core.auditor.auditar() en las 3 tablas.

    Estructura esperada (la que ya produce tu auditor):
        salida_auditar = {
            "archivos": [
                {"nombre": ..., "lenguaje": ...,
                 "resultado": {"metodos": [ {método...}, ... ]}}
            ],
            "sistema": {...}, "errores": [...]
        }

    Devuelve el id_proyecto generado.
    """
    proyecto = Proyecto(
        nombre=nombre_proyecto,
        descripcion="Análisis automático de CC/CCE",
        path=path,
    )
    db.add(proyecto)
    db.flush()  # obtiene id_proyecto sin cerrar la transacción

    for arch in salida_auditar.get("archivos", []):
        # El auditor entrega en "nombre" la RUTA RELATIVA del archivo dentro
        # del proyecto (ej. "src/models/Libro.java" para un ZIP, o el nombre
        # simple si se subió un archivo suelto). Se separa en dos campos:
        #   path   -> ruta relativa completa, normalizada con "/"
        #   nombre -> solo el nombre del archivo, sin carpetas
        ruta_relativa = _normalizar_ruta(arch.get("nombre", ""))
        nombre_archivo = ruta_relativa.split("/")[-1]

        archivo = Archivo(
            id_proyecto=proyecto.id_proyecto,
            nombre=nombre_archivo,
            path=ruta_relativa,
            lenguaje=arch.get("lenguaje"),
        )
        db.add(archivo)
        db.flush()  # obtiene id_archivo

        metodos = arch.get("resultado", {}).get("metodos", [])
        for m in metodos:
            clas_cc  = m.get("clasificacion", {}) or {}
            clas_cce = m.get("clasificacion_cce", {}) or {}
            db.add(
                Detalle(
                    id_archivo=archivo.id_archivo,
                    nombre_metodo=m.get("nombre", ""),
                    linea_inicio=m.get("linea"),
                    cc=m.get("cc", 0),
                    cce=m.get("cce", 0.0),
                    p_anidamiento=m.get("p_anidamiento", 0.0),
                    p_longitud=m.get("p_longitud", 0.0),
                    p_parametros=m.get("p_parametros", 0.0),
                    p_recursividad=m.get("p_recursividad", 0.0),
                    nivel_cc=clas_cc.get("nivel"),
                    nivel_cce=clas_cce.get("nivel"),
                )
            )

    db.commit()  # confirma proyecto + archivos + detalles de una vez
    return proyecto.id_proyecto


# ---------- Consultas (historial / sustentación) ----------

def listar_proyectos(db: Session):
    return db.query(Proyecto).order_by(Proyecto.fecha_analisis.desc()).all()


def obtener_proyecto(db: Session, id_proyecto: int):
    return db.query(Proyecto).filter(Proyecto.id_proyecto == id_proyecto).first()


def eliminar_proyecto(db: Session, id_proyecto: int) -> bool:
    """
    Elimina un proyecto del historial.

    Gracias al ON DELETE CASCADE definido en las claves foráneas,
    al borrar el proyecto se eliminan automáticamente sus archivos
    y, con ellos, todos sus registros de detalle. No quedan
    registros huérfanos en la base de datos.

    Devuelve True si se eliminó, False si el proyecto no existía.
    """
    proyecto = obtener_proyecto(db, id_proyecto)
    if not proyecto:
        return False
    db.delete(proyecto)
    db.commit()
    return True
