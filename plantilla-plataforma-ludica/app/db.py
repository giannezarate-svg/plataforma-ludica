"""Configuración del motor y sesiones de base de datos."""

import os

from sqlmodel import Session, SQLModel, create_engine

URL_BASE_DATOS = os.getenv("DATABASE_URL", "sqlite:///./plataforma.db")

argumentos_conexion = (
    {"check_same_thread": False} if URL_BASE_DATOS.startswith("sqlite") else {}
)

motor = create_engine(URL_BASE_DATOS, connect_args=argumentos_conexion)


def crear_tablas() -> None:
    """Importa los modelos y crea las tablas definidas en SQLModel."""
    import app.modelos  # noqa: F401

    SQLModel.metadata.create_all(motor)


def obtener_sesion():
    """Entrega una sesión de base de datos por cada petición."""
    with Session(motor) as sesion:
        yield sesion
