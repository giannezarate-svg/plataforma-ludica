"""Dependencias compartidas para las rutas de FastAPI."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente, Nino

SesionDep = Annotated[Session, Depends(obtener_sesion)]


def nino_actual(request: Request, sesion: SesionDep) -> Nino:
    """Obtiene el niño autenticado en la sesión o responde 401."""
    nino_id = request.session.get("nino_id")
    if nino_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Debes ingresar primero con el código de tu clase.",
        )
    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión del niño no es válida.",
        )
    return nino


def nino_opcional(request: Request, sesion: SesionDep) -> Nino | None:
    """Obtiene el niño de la sesión si existe, o None en caso contrario."""
    nino_id = request.session.get("nino_id")
    if nino_id is None:
        return None
    nino = sesion.get(Nino, nino_id)
    if nino is None:
        request.session.pop("nino_id", None)
        return None
    return nino


NinoDep = Annotated[Nino, Depends(nino_actual)]
NinoOpcionalDep = Annotated[Nino | None, Depends(nino_opcional)]


def docente_actual(request: Request, sesion: SesionDep) -> Docente:
    """Obtiene el docente autenticado en la sesión o responde 401."""
    docente_id = request.session.get("docente_id")
    if docente_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Se requiere acceso del docente.",
        )
    docente = sesion.get(Docente, docente_id)
    if docente is None:
        request.session.pop("docente_id", None)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La sesión del docente no es válida.",
        )
    return docente


def docente_opcional(request: Request, sesion: SesionDep) -> Docente | None:
    """Obtiene el docente de la sesión si existe, o None en caso contrario."""
    docente_id = request.session.get("docente_id")
    if docente_id is None:
        return None
    docente = sesion.get(Docente, docente_id)
    if docente is None:
        request.session.pop("docente_id", None)
        return None
    return docente


DocenteDep = Annotated[Docente, Depends(docente_actual)]
DocenteOpcionalDep = Annotated[Docente | None, Depends(docente_opcional)]
