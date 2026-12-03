"""Pruebas del extra 1: estado de la mecánica Niveles en el reporte web del docente."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.db import obtener_sesion
from app.main import app
from app.modelos import Actividad, Clase, Intento, Nino
from app.servicios.docentes import crear_docente


@pytest.fixture
def sesion():
    motor = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(motor)
    with Session(motor) as sesion:
        yield sesion


@pytest.fixture
def cliente_docente(sesion):
    app.dependency_overrides[obtener_sesion] = lambda: sesion
    crear_docente(sesion, "docente", "clave-extra-123")
    cliente = TestClient(app)
    resp = cliente.post(
        "/api/docente/ingreso",
        json={"usuario": "docente", "contrasena": "clave-extra-123"},
    )
    assert resp.status_code == 200
    yield cliente
    app.dependency_overrides.clear()


def test_reporte_web_muestra_mecanica_niveles_y_mejor_porcentaje(cliente_docente, sesion):
    clase = Clase(nombre="Lectura 3A", codigo="LEC999")
    sesion.add(clase)
    sesion.flush()
    nino = Nino(alias="Colibrí", avatar="colibri", clase_id=clase.id)
    sesion.add(nino)
    act1 = Actividad(titulo="Nivel 1", orden=1)
    act2 = Actividad(titulo="Nivel 2", orden=2)
    sesion.add(act1)
    sesion.add(act2)
    sesion.flush()
    sesion.add(
        Intento(
            nino_id=nino.id,
            actividad_id=act1.id,
            aciertos=4,
            total=5,
            duracion_segundos=40,
            fecha=datetime(2026, 12, 3, 10, 0),
        )
    )
    sesion.add(
        Intento(
            nino_id=nino.id,
            actividad_id=act1.id,
            aciertos=2,
            total=5,
            duracion_segundos=30,
            fecha=datetime(2026, 12, 3, 10, 5),
        )
    )
    sesion.commit()

    resp = cliente_docente.get("/docente/reporte")
    assert resp.status_code == 200
    assert "Niveles abiertos: 1, 2" in resp.text
    assert "80%" in resp.text

    # Verifica que /api/reporte no cambió su contrato
    api_resp = cliente_docente.get("/api/reporte")
    assert api_resp.status_code == 200
    assert "estado_mecanica" not in api_resp.json()[0]
