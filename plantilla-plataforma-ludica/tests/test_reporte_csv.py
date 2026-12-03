"""Pruebas del extra 2: exportación del reporte de progreso en formato CSV."""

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
def cliente(sesion):
    app.dependency_overrides[obtener_sesion] = lambda: sesion
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def cliente_docente(cliente, sesion):
    crear_docente(sesion, "docente", "clave-extra-csv")
    resp = cliente.post(
        "/api/docente/ingreso",
        json={"usuario": "docente", "contrasena": "clave-extra-csv"},
    )
    assert resp.status_code == 200
    return cliente


def test_csv_sin_docente_redirige_al_ingreso(cliente):
    resp = cliente.get("/docente/reporte.csv", follow_redirects=False)
    assert resp.status_code == 303
    assert resp.headers["location"] == "/docente/ingreso"


def test_exportar_reporte_csv_y_filtro_alias(cliente_docente, sesion):
    clase = Clase(nombre="Lectura 3A", codigo="LEC888")
    sesion.add(clase)
    sesion.flush()
    colibri = Nino(alias="Colibrí", avatar="colibri", clase_id=clase.id)
    tortuga = Nino(alias="Tortuga", avatar="tortuga", clase_id=clase.id)
    sesion.add(colibri)
    sesion.add(tortuga)
    act = Actividad(titulo="Nivel 1", orden=1)
    sesion.add(act)
    sesion.flush()
    sesion.add(
        Intento(
            nino_id=colibri.id,
            actividad_id=act.id,
            aciertos=5,
            total=5,
            duracion_segundos=90,
            fecha=datetime(2026, 12, 3, 11, 0),
        )
    )
    sesion.commit()

    resp = cliente_docente.get("/docente/reporte.csv")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/csv")
    assert "reporte.csv" in resp.headers["content-disposition"]
    lineas = [ln.strip() for ln in resp.text.strip().splitlines()]
    assert lineas[0] == "alias,intentos,actividades_completadas,minutos_de_juego"
    assert "Colibrí,1,1,1.5" in lineas
    assert "Tortuga,0,0,0.0" in lineas

    resp_filtrado = cliente_docente.get("/docente/reporte.csv", params={"alias": "tort"})
    lineas_f = [ln.strip() for ln in resp_filtrado.text.strip().splitlines()]
    assert len(lineas_f) == 2
    assert "Tortuga,0,0,0.0" in lineas_f
