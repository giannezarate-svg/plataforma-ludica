"""Servicios de negocio para el ingreso y consulta de niños por clase."""

from sqlmodel import Session, select

from app.modelos import Clase, Nino

AVATARES_VALIDOS: tuple[str, ...] = (
    "colibri",
    "tortuga",
    "delfin",
    "jaguar",
    "buho",
    "rana",
)


def listar_ninos_por_codigo(sesion: Session, codigo: str) -> list[Nino] | None:
    """Devuelve los niños de una clase ordenada por id o None si el código no existe."""
    codigo_normalizado = codigo.strip().upper()
    clase = sesion.exec(select(Clase).where(Clase.codigo == codigo_normalizado)).first()
    if clase is None:
        return None
    ninos = sesion.exec(
        select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
    ).all()
    return list(ninos)


def ingresar_nino(
    sesion: Session,
    codigo: str,
    nino_id: int,
    avatar: str,
) -> Nino | None:
    """Valida que el niño pertenezca a la clase, actualiza su avatar y lo devuelve."""
    codigo_normalizado = codigo.strip().upper()
    clase = sesion.exec(select(Clase).where(Clase.codigo == codigo_normalizado)).first()
    if clase is None:
        return None
    nino = sesion.get(Nino, nino_id)
    if nino is None or nino.clase_id != clase.id:
        return None
    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return nino
