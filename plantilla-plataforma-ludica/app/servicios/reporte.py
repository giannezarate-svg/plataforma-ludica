"""Servicios de negocio para generar el reporte de progreso del docente."""

import csv
import io

from sqlmodel import Session, select

from app.esquemas import FilaReporteRespuesta
from app.modelos import Intento, Nino
from app.servicios import mecanica as servicio_mecanica


def generar_reporte(
    sesion: Session,
    alias: str | None = None,
) -> list[FilaReporteRespuesta]:
    """Construye una fila por cada niño ordenada por alias, con filtro opcional."""
    ninos = sesion.exec(select(Nino).order_by(Nino.alias)).all()
    filtro = alias.strip().lower() if alias else ""
    if filtro:
        ninos = [n for n in ninos if filtro in n.alias.lower()]

    intentos = sesion.exec(select(Intento)).all()
    intentos_por_nino: dict[int, list[Intento]] = {}
    for intento in intentos:
        intentos_por_nino.setdefault(intento.nino_id, []).append(intento)

    filas: list[FilaReporteRespuesta] = []
    for nino in ninos:
        lista_intentos = intentos_por_nino.get(nino.id, [])
        actividades_distintas = len({i.actividad_id for i in lista_intentos})
        tiempo_total = sum(i.duracion_segundos for i in lista_intentos)
        filas.append(
            FilaReporteRespuesta(
                nino_id=nino.id,
                alias=nino.alias,
                avatar=nino.avatar,
                intentos=len(lista_intentos),
                actividades_completadas=actividades_distintas,
                tiempo_juego_segundos=tiempo_total,
            )
        )
    return filas


def estados_mecanica_por_nino(
    sesion: Session,
    filas: list[FilaReporteRespuesta],
) -> dict[int, str]:
    """Obtiene el resumen legible de la mecánica para cada niño del reporte."""
    return {
        fila.nino_id: servicio_mecanica.resumen_mecanica_nino(sesion, fila.nino_id)
        for fila in filas
    }


def generar_reporte_csv(sesion: Session, alias: str | None = None) -> str:
    """Genera el contenido CSV del reporte de progreso en minutos."""
    filas = generar_reporte(sesion, alias)
    salida = io.StringIO()
    escritor = csv.writer(salida, lineterminator="\n")
    escritor.writerow(["alias", "intentos", "actividades_completadas", "minutos_de_juego"])
    for fila in filas:
        minutos = f"{fila.tiempo_juego_segundos / 60:.1f}"
        escritor.writerow(
            [fila.alias, fila.intentos, fila.actividades_completadas, minutos]
        )
    return salida.getvalue()
