"""Rutas REST para la autenticación del docente y el reporte de progreso."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import (
    DocenteIngresoCrear,
    DocenteRespuesta,
    FilaReporteRespuesta,
)
from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios import docentes as servicio_docentes
from app.servicios import reporte as servicio_reporte

router = APIRouter(prefix="/api", tags=["Docente"])


@router.post("/docente/ingreso", response_model=DocenteRespuesta)
def ingresar_docente(
    datos: DocenteIngresoCrear,
    request: Request,
    sesion: SesionDep,
) -> DocenteRespuesta:
    """Autentica al docente y guarda su identificador en la sesión."""
    docente = servicio_docentes.autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    request.session["docente_id"] = docente.id
    return DocenteRespuesta(usuario=docente.usuario)


@router.post("/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir_docente(request: Request) -> Response:
    """Cierra la sesión del docente actual."""
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/reporte", response_model=list[FilaReporteRespuesta])
def obtener_reporte(
    docente: DocenteDep,
    sesion: SesionDep,
    alias: str | None = None,
) -> list[FilaReporteRespuesta]:
    """Devuelve el progreso acumulado de los niños para el docente autenticado."""
    _ = docente
    return servicio_reporte.generar_reporte(sesion, alias)
