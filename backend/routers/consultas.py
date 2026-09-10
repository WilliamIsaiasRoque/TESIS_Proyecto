# ══════════════════════════════════════════════════════════════
# backend/routers/consultas.py
# Endpoints para consultar el historial de auditorías guardadas.
# Útil para demostrar en la sustentación que los datos persisten.
#   GET /api/proyectos          → lista de proyectos analizados
#   GET /api/proyectos/{id}     → detalle con archivos y métodos
# ══════════════════════════════════════════════════════════════
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from db.database import get_db
from db import repository

router = APIRouter()


@router.get("/proyectos")
def listar_proyectos(db: Session = Depends(get_db)):
    proyectos = repository.listar_proyectos(db)
    return [
        {
            "id_proyecto": p.id_proyecto,
            "nombre": p.nombre,
            "descripcion": p.descripcion,
            "fecha_analisis": p.fecha_analisis.isoformat() if p.fecha_analisis else None,
            "total_archivos": len(p.archivos),
        }
        for p in proyectos
    ]


@router.get("/proyectos/{id_proyecto}")
def detalle_proyecto(id_proyecto: int, db: Session = Depends(get_db)):
    p = repository.obtener_proyecto(db, id_proyecto)
    if not p:
        return JSONResponse(status_code=404, content={"error": "Proyecto no encontrado"})
    return {
        "id_proyecto": p.id_proyecto,
        "nombre": p.nombre,
        "descripcion": p.descripcion,
        "path": p.path,
        "fecha_analisis": p.fecha_analisis.isoformat() if p.fecha_analisis else None,
        "archivos": [
            {
                "id_archivo": a.id_archivo,
                "nombre": a.nombre,
                "path": a.path,
                "lenguaje": a.lenguaje,
                "metodos": [
                    {
                        "nombre_metodo": d.nombre_metodo,
                        "linea_inicio": d.linea_inicio,
                        "cc": d.cc,
                        "cce": d.cce,
                        "p_anidamiento": d.p_anidamiento,
                        "p_longitud": d.p_longitud,
                        "p_parametros": d.p_parametros,
                        "p_recursividad": d.p_recursividad,
                        "nivel_cc": d.nivel_cc,
                        "nivel_cce": d.nivel_cce,
                    }
                    for d in a.detalles
                ],
            }
            for a in p.archivos
        ],
    }


@router.delete("/proyectos/{id_proyecto}")
def eliminar_proyecto(id_proyecto: int, db: Session = Depends(get_db)):
    """
    Elimina un proyecto del historial.
    El ON DELETE CASCADE borra automáticamente sus archivos y detalles.
    """
    eliminado = repository.eliminar_proyecto(db, id_proyecto)
    if not eliminado:
        return JSONResponse(status_code=404, content={"error": "Proyecto no encontrado"})
    return {"mensaje": "Proyecto eliminado correctamente", "id_proyecto": id_proyecto}
