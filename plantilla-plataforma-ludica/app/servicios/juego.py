"""Servicios de negocio para la pantalla de juego y registro de intentos."""

from sqlmodel import Session, select

from app.esquemas import (
    ActividadJugarRespuesta,
    IntentoCrear,
    IntentoRespuesta,
    PreguntaJuegoRespuesta,
    RespuestaVerificarSalida,
)
from app.modelos import Actividad, Intento, Pregunta
from app.servicios.fechas import ahora_colombia


def listar_actividades_juego(sesion: Session) -> list[Actividad]:
    """Devuelve todas las actividades ordenadas por su campo orden."""
    return list(sesion.exec(select(Actividad).order_by(Actividad.orden)).all())


def obtener_actividad_basica(sesion: Session, actividad_id: int) -> Actividad | None:
    """Devuelve la entidad Actividad o None si no existe."""
    return sesion.get(Actividad, actividad_id)


def obtener_actividad_para_jugar(
    sesion: Session,
    actividad_id: int,
) -> ActividadJugarRespuesta | None:
    """Devuelve una actividad con sus preguntas sin incluir respuesta_correcta."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None
    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad.id)
        .order_by(Pregunta.id)
    ).all()
    return ActividadJugarRespuesta(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        preguntas=[PreguntaJuegoRespuesta.model_validate(p) for p in preguntas],
    )


def verificar_respuesta(
    sesion: Session,
    actividad_id: int,
    pregunta_id: int,
    respuesta: str,
) -> RespuestaVerificarSalida | None:
    """Comprueba en el servidor si la respuesta elegida coincide con la correcta."""
    pregunta = sesion.exec(
        select(Pregunta).where(
            Pregunta.id == pregunta_id,
            Pregunta.actividad_id == actividad_id,
        )
    ).first()
    if pregunta is None:
        return None
    return RespuestaVerificarSalida(
        correcta=pregunta.respuesta_correcta == respuesta,
        respuesta_correcta=pregunta.respuesta_correcta,
    )


def registrar_intento(
    sesion: Session,
    nino_id: int,
    datos: IntentoCrear,
) -> IntentoRespuesta | None:
    """Guarda el intento del niño en hora de Colombia y calcula su porcentaje."""
    actividad = sesion.get(Actividad, datos.actividad_id)
    if actividad is None:
        return None
    intento = Intento(
        nino_id=nino_id,
        actividad_id=datos.actividad_id,
        aciertos=datos.aciertos,
        total=datos.total,
        duracion_segundos=datos.duracion_segundos,
        fecha=ahora_colombia(),
    )
    sesion.add(intento)
    sesion.commit()
    sesion.refresh(intento)
    porcentaje = round((intento.aciertos / intento.total) * 100)
    return IntentoRespuesta(
        id=intento.id,
        actividad_id=intento.actividad_id,
        aciertos=intento.aciertos,
        total=intento.total,
        porcentaje=porcentaje,
        fecha=intento.fecha,
    )
