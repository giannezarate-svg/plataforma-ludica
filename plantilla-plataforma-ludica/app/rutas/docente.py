"""Rutas REST para la autenticación y gestión de sesión del docente."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import DocenteIngresoCrear, DocenteRespuesta
from app.rutas.dependencias import SesionDep
from app.servicios import docentes as servicio_docentes

router = APIRouter(prefix="/api/docente", tags=["Docente"])


@router.post("/ingreso", response_model=DocenteRespuesta)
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


@router.post("/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir_docente(request: Request) -> Response:
    """Cierra la sesión del docente actual."""
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
