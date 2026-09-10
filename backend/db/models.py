# ══════════════════════════════════════════════════════════════
# backend/db/models.py
# Modelo relacional:  proyecto (1) ──< archivo (N) ──< detalle (N)
#
#   - Un proyecto tiene muchos archivos.
#   - Un archivo tiene muchos detalles (uno por cada método/función).
#
# ON DELETE CASCADE + cascade="all, delete-orphan": al borrar un
# proyecto se borran sus archivos y con ellos sus detalles.
#
# NOTA de tipos: cce y las penalizaciones son FLOAT (0.5, 4.5),
# porque así los calcula cce_calculator.py. cc sí es entero.
# ══════════════════════════════════════════════════════════════
from datetime import datetime
from sqlalchemy import Column, Integer, Float, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from db.database import Base


class Proyecto(Base):
    __tablename__ = "proyecto"

    id_proyecto    = Column(Integer, primary_key=True, index=True)
    nombre         = Column(String(255), nullable=False)
    descripcion    = Column(Text, nullable=True)
    path           = Column(String(500), nullable=True)
    fecha_analisis = Column(DateTime, default=datetime.utcnow)

    archivos = relationship(
        "Archivo", back_populates="proyecto", cascade="all, delete-orphan"
    )


class Archivo(Base):
    __tablename__ = "archivo"

    id_archivo  = Column(Integer, primary_key=True, index=True)
    id_proyecto = Column(
        Integer, ForeignKey("proyecto.id_proyecto", ondelete="CASCADE"), nullable=False
    )
    nombre   = Column(String(255), nullable=False)
    path     = Column(String(500), nullable=True)
    lenguaje = Column(String(50), nullable=True)

    proyecto = relationship("Proyecto", back_populates="archivos")
    detalles = relationship(
        "Detalle", back_populates="archivo", cascade="all, delete-orphan"
    )


class Detalle(Base):
    """Un registro de complejidad POR MÉTODO/FUNCIÓN del archivo."""
    __tablename__ = "detalle"

    id_detalle = Column(Integer, primary_key=True, index=True)
    id_archivo = Column(
        Integer, ForeignKey("archivo.id_archivo", ondelete="CASCADE"), nullable=False
    )
    nombre_metodo = Column(String(255), nullable=False)
    linea_inicio  = Column(Integer, nullable=True)

    # Métricas principales
    cc  = Column(Integer, nullable=False, default=0)   # CC clásica (entera)
    cce = Column(Float,   nullable=False, default=0.0) # CCE extendida (float)

    # Componentes de la CCE (tu métrica) — floats
    p_anidamiento  = Column(Float, nullable=False, default=0.0)
    p_longitud     = Column(Float, nullable=False, default=0.0)
    p_parametros   = Column(Float, nullable=False, default=0.0)
    p_recursividad = Column(Float, nullable=False, default=0.0)

    # Clasificación SEI (Baja / Moderada / Alta / Muy alta)
    nivel_cc  = Column(String(50), nullable=True)
    nivel_cce = Column(String(50), nullable=True)

    archivo = relationship("Archivo", back_populates="detalles")
