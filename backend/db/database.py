# ══════════════════════════════════════════════════════════════
# backend/db/database.py
# Configuración de la conexión a la base de datos con SQLAlchemy.
#
# El motor se lee de la variable de entorno DATABASE_URL, de modo
# que el MISMO código sirve para PostgreSQL (docker-compose, tesis)
# o SQLite (pruebas locales rápidas) cambiando solo esa variable.
# ══════════════════════════════════════════════════════════════
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# URL por defecto: PostgreSQL dentro de docker-compose.
# El host "db" es el NOMBRE DEL SERVICIO definido en docker-compose.yml
# (dentro de la red de Docker los contenedores se ven por su nombre).
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://cc_user:cc_pass@db:5432/cc_auditor",
)

connect_args = (
    {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependencia de FastAPI: entrega una sesión y la cierra al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
