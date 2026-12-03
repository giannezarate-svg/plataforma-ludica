"""Rutas REST para la gestión de actividades del curso."""

from fastapi import APIRouter, HTTPException, Response, status

from app.esquemas import ActividadCrear, ActividadRespuesta
from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios import actividades as servicio_actividades

router = APIRouter(prefix="/api/actividades", tags=["Actividades"])


@router.get("", response_model=list[ActividadRespuesta])
def listar(sesion: SesionDep) -> list[ActividadRespuesta]:
    """Lista todas las actividades ordenadas por su campo orden."""
    return servicio_actividades.listar_actividades(sesion)


@router.post(
    "",
    response_model=ActividadRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    datos: ActividadCrear,
    docente: DocenteDep,
    sesion: SesionDep,
) -> ActividadRespuesta:
    """Crea una actividad con al menos cinco preguntas."""
    _ = docente
    return servicio_actividades.crear_actividad(sesion, datos)


@router.get("/{actividad_id}", response_model=ActividadRespuesta)
def obtener(actividad_id: int, sesion: SesionDep) -> ActividadRespuesta:
    """Consulta una actividad por su identificador."""
    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada",
        )
    return actividad


@router.put("/{actividad_id}", response_model=ActividadRespuesta)
def actualizar(
    actividad_id: int,
    datos: ActividadCrear,
    docente: DocenteDep,
    sesion: SesionDep,
) -> ActividadRespuesta:
    """Actualiza una actividad existente y reemplaza sus preguntas."""
    _ = docente
    actividad = servicio_actividades.actualizar_actividad(sesion, actividad_id, datos)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada",
        )
    return actividad


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(
    actividad_id: int,
    docente: DocenteDep,
    sesion: SesionDep,
) -> Response:
    """Elimina una actividad y sus preguntas asociadas."""
    _ = docente
    eliminada = servicio_actividades.eliminar_actividad(sesion, actividad_id)
    if not eliminada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
