"""Pruebas de aceptación: mecánica Niveles (anexo A.1 de las respuestas del cliente).

Este archivo no se modifica. El código del proyecto debe hacer pasar todas las pruebas.
"""

from sqlmodel import select

from app.modelos import Actividad, Intento, Nino
from app.servicios.mecanica import niveles_abiertos


def preparar(sesion):
    sesion.add(Actividad(titulo="Nivel 2", orden=2))
    sesion.add(Actividad(titulo="Nivel 3", orden=3))
    sesion.commit()
    actividades = {a.orden: a.id for a in sesion.exec(select(Actividad)).all()}
    ninos = {n.alias: n.id for n in sesion.exec(select(Nino)).all()}
    return actividades, ninos


def intento(sesion, nino_id, actividad_id, aciertos, total=5):
    sesion.add(
        Intento(
            nino_id=nino_id,
            actividad_id=actividad_id,
            aciertos=aciertos,
            total=total,
            duracion_segundos=30,
        )
    )
    sesion.commit()


def test_sin_intentos_solo_el_nivel_1_esta_abierto(sesion, clase):
    _, ninos = preparar(sesion)
    assert niveles_abiertos(sesion, ninos["Colibrí"]) == [1]


def test_80_por_ciento_abre_el_siguiente_nivel(sesion, clase):
    actividades, ninos = preparar(sesion)
    intento(sesion, ninos["Colibrí"], actividades[1], aciertos=4)
    assert niveles_abiertos(sesion, ninos["Colibrí"]) == [1, 2]


def test_menos_de_80_por_ciento_no_abre_el_siguiente_nivel(sesion, clase):
    actividades, ninos = preparar(sesion)
    intento(sesion, ninos["Colibrí"], actividades[1], aciertos=3)
    assert niveles_abiertos(sesion, ninos["Colibrí"]) == [1]


def test_un_nivel_abierto_no_se_vuelve_a_cerrar(sesion, clase):
    actividades, ninos = preparar(sesion)
    intento(sesion, ninos["Colibrí"], actividades[1], aciertos=5)
    intento(sesion, ninos["Colibrí"], actividades[1], aciertos=1)
    assert niveles_abiertos(sesion, ninos["Colibrí"]) == [1, 2]


def test_superar_dos_niveles_abre_el_tercero(sesion, clase):
    actividades, ninos = preparar(sesion)
    intento(sesion, ninos["Colibrí"], actividades[1], aciertos=4)
    intento(sesion, ninos["Colibrí"], actividades[2], aciertos=8, total=10)
    assert niveles_abiertos(sesion, ninos["Colibrí"]) == [1, 2, 3]


def test_los_intentos_de_otro_nino_no_cuentan(sesion, clase):
    actividades, ninos = preparar(sesion)
    intento(sesion, ninos["Tortuga"], actividades[1], aciertos=5)
    assert niveles_abiertos(sesion, ninos["Colibrí"]) == [1]


def test_progreso_en_la_api(cliente_nino, sesion):
    actividades, _ = preparar(sesion)
    assert cliente_nino.get("/api/progreso").json() == {"niveles_abiertos": [1]}
    cliente_nino.post(
        "/api/intentos",
        json={"actividad_id": actividades[1], "aciertos": 4, "total": 5, "duracion_segundos": 30},
    )
    assert cliente_nino.get("/api/progreso").json() == {"niveles_abiertos": [1, 2]}


def test_progreso_sin_ingreso_responde_401(cliente, clase):
    assert cliente.get("/api/progreso").status_code == 401
