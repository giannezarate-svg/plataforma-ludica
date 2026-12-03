"""Rutas REST para la pantalla de juego y el registro de intentos."""

from fastapi import APIRouter, HTTPException, status

from app.esquemas import (
    ActividadJugarRespuesta,
    IntentoCrear,
    IntentoRespuesta,
    RespuestaVerificarCrear,
    RespuestaVerificarSalida,
)
from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica

router = APIRouter(prefix="/api", tags=["Juego"])


@router.get("/actividades/{actividad_id}/jugar", response_model=ActividadJugarRespuesta)
def jugar_actividad(
    actividad_id: int,
    nino: NinoDep,
    sesion: SesionDep,
) -> ActividadJugarRespuesta:
    """Entrega la actividad y sus preguntas sin revelar la respuesta correcta."""
    _ = nino
    actividad = servicio_juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada",
        )
    return actividad


@router.post(
    "/actividades/{actividad_id}/respuestas",
    response_model=RespuestaVerificarSalida,
)
def responder_pregunta(
    actividad_id: int,
    datos: RespuestaVerificarCrear,
    nino: NinoDep,
    sesion: SesionDep,
) -> RespuestaVerificarSalida:
    """Evalúa una respuesta del niño en el servidor y devuelve retroalimentación."""
    _ = nino
    resultado = servicio_juego.verificar_respuesta(
        sesion,
        actividad_id,
        datos.pregunta_id,
        datos.respuesta,
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregunta no encontrada para esta actividad",
        )
    return resultado


@router.post(
    "/intentos",
    response_model=IntentoRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def crear_intento(
    datos: IntentoCrear,
    nino: NinoDep,
    sesion: SesionDep,
) -> IntentoRespuesta:
    """Registra el intento finalizado por el niño autenticado."""
    intento = servicio_juego.registrar_intento(sesion, nino.id, datos)
    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada",
        )
    servicio_mecanica.al_registrar_intento(sesion, nino.id)
    return intento


@router.get("/progreso")
def obtener_progreso(nino: NinoDep, sesion: SesionDep) -> dict:
    """Devuelve el progreso del niño autenticado según la mecánica del proyecto."""
    return servicio_mecanica.progreso(sesion, nino.id)
