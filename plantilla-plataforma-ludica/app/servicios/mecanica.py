"""Regla aislada de la mecánica Niveles (desbloqueo por umbral de aciertos)."""

from sqlmodel import Session, select

from app.modelos import Actividad, Intento

UMBRAL = 80


def niveles_abiertos(sesion: Session, nino_id: int) -> list[int]:
    """Devuelve en orden los números de orden de las actividades abiertas para el niño."""
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden)).all()
    if not actividades:
        return []

    intentos = sesion.exec(select(Intento).where(Intento.nino_id == nino_id)).all()
    mejor_porcentaje: dict[int, float] = {}
    for intento in intentos:
        if intento.total <= 0:
            continue
        porcentaje = (intento.aciertos * 100) / intento.total
        actual = mejor_porcentaje.get(intento.actividad_id, 0.0)
        if porcentaje > actual:
            mejor_porcentaje[intento.actividad_id] = porcentaje

    abiertos: list[int] = [actividades[0].orden]
    abiertos_set = {actividades[0].orden}

    for idx, actividad in enumerate(actividades[:-1]):
        if actividad.orden not in abiertos_set:
            continue
        if mejor_porcentaje.get(actividad.id, 0.0) >= UMBRAL:
            siguiente_orden = actividades[idx + 1].orden
            if siguiente_orden not in abiertos_set:
                abiertos.append(siguiente_orden)
                abiertos_set.add(siguiente_orden)

    return abiertos


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Gancho ejecutado tras registrar un intento; Niveles se calcula dinámicamente."""
    _ = sesion
    _ = nino_id


def progreso(sesion: Session, nino_id: int) -> dict[str, list[int]]:
    """Devuelve el estado actual de la mecánica Niveles para el niño."""
    return {"niveles_abiertos": niveles_abiertos(sesion, nino_id)}


def resumen_mecanica_nino(sesion: Session, nino_id: int) -> str:
    """Genera un resumen legible de niveles abiertos y mejor porcentaje por nivel."""
    abiertos = progreso(sesion, nino_id).get("niveles_abiertos", [])
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden)).all()
    intentos = sesion.exec(select(Intento).where(Intento.nino_id == nino_id)).all()

    mejor_por_actividad: dict[int, int] = {}
    for intento in intentos:
        if intento.total <= 0:
            continue
        pct = round((intento.aciertos * 100) / intento.total)
        if pct > mejor_por_actividad.get(intento.actividad_id, -1):
            mejor_por_actividad[intento.actividad_id] = pct

    abiertos_txt = ", ".join(str(n) for n in abiertos) if abiertos else "Ninguno"
    mejores = [
        f"N{act.orden}: {mejor_por_actividad[act.id]}%"
        for act in actividades
        if act.id in mejor_por_actividad
    ]
    if not mejores:
        return f"Niveles abiertos: {abiertos_txt}"
    return f"Niveles abiertos: {abiertos_txt} ({', '.join(mejores)})"
