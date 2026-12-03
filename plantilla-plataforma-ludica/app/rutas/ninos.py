"""Rutas REST para la entrada y sesión de los niños."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import IngresoNinoCrear, NinoResumen
from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import ninos as servicio_ninos

router = APIRouter(prefix="/api", tags=["Niños"])


@router.get("/clases/{codigo}/ninos", response_model=list[NinoResumen])
def listar_ninos_clase(codigo: str, sesion: SesionDep) -> list[NinoResumen]:
    """Lista los niños pertenecientes al código de clase indicado."""
    ninos = servicio_ninos.listar_ninos_por_codigo(sesion, codigo)
    if ninos is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase no encontrada",
        )
    return [NinoResumen.model_validate(nino) for nino in ninos]


@router.post("/ingreso", response_model=NinoResumen)
def ingresar(
    datos: IngresoNinoCrear,
    request: Request,
    sesion: SesionDep,
) -> NinoResumen:
    """Guarda el avatar elegido del niño y abre su sesión mediante cookie firmada."""
    nino = servicio_ninos.ingresar_nino(
        sesion,
        datos.codigo,
        datos.nino_id,
        datos.avatar,
    )
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase no encontrada o el niño no pertenece a ella",
        )
    request.session["nino_id"] = nino.id
    return NinoResumen.model_validate(nino)


@router.get("/yo", response_model=NinoResumen)
def quien_soy(nino: NinoDep) -> NinoResumen:
    """Devuelve los datos del niño autenticado en la sesión."""
    return NinoResumen.model_validate(nino)


@router.post("/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request) -> Response:
    """Cierra la sesión del niño actual."""
    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
