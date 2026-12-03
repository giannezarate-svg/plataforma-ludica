"""Esquemas Pydantic para validación y serialización de actividades, preguntas y niños."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

AvatarPermitido = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


class NinoResumen(BaseModel):
    """Esquema de salida con los datos públicos de un niño."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    alias: str
    avatar: str


class IngresoNinoCrear(BaseModel):
    """Esquema de entrada para el ingreso de un niño a su clase."""

    codigo: str = Field(min_length=1)
    nino_id: int
    avatar: AvatarPermitido


class PreguntaCrear(BaseModel):
    """Esquema de entrada para crear o reemplazar una pregunta."""

    enunciado: str = Field(min_length=1)
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @field_validator("enunciado")
    @classmethod
    def validar_enunciado_no_vacio(cls, valor: str) -> str:
        """Verifica que el enunciado no sea solo espacios en blanco."""
        limpio = valor.strip()
        if not limpio:
            raise ValueError("El enunciado no puede estar vacío.")
        return limpio

    @model_validator(mode="after")
    def validar_respuesta_en_opciones(self) -> "PreguntaCrear":
        """Verifica que la respuesta correcta forme parte de las opciones."""
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar entre las opciones.")
        return self


class PreguntaRespuesta(BaseModel):
    """Esquema de salida para una pregunta almacenada."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str
    actividad_id: int


class ActividadCrear(BaseModel):
    """Esquema de entrada para crear o actualizar una actividad con sus preguntas."""

    titulo: str = Field(min_length=1)
    descripcion: str = ""
    orden: int = Field(ge=1)
    preguntas: list[PreguntaCrear] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def validar_titulo_no_vacio(cls, valor: str) -> str:
        """Verifica que el título no sea solo espacios en blanco."""
        limpio = valor.strip()
        if not limpio:
            raise ValueError("El título no puede estar vacío.")
        return limpio


class ActividadRespuesta(BaseModel):
    """Esquema de salida para una actividad con su lista de preguntas."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: list[PreguntaRespuesta]


class PreguntaJuegoRespuesta(BaseModel):
    """Esquema de pregunta para jugar sin revelar la respuesta correcta."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: list[str]


class ActividadJugarRespuesta(BaseModel):
    """Esquema de una actividad lista para jugar en el navegador."""

    id: int
    titulo: str
    descripcion: str
    preguntas: list[PreguntaJuegoRespuesta]


class RespuestaVerificarCrear(BaseModel):
    """Esquema de entrada para verificar la opción elegida por el niño."""

    pregunta_id: int
    respuesta: str


class RespuestaVerificarSalida(BaseModel):
    """Resultado de verificar una respuesta en el servidor."""

    correcta: bool
    respuesta_correcta: str


class IntentoCrear(BaseModel):
    """Esquema de entrada para registrar un intento completado."""

    actividad_id: int
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def validar_aciertos_no_superan_total(self) -> "IntentoCrear":
        """Verifica que los aciertos no sean mayores que el total de preguntas."""
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden ser mayores que el total.")
        return self


class IntentoRespuesta(BaseModel):
    """Esquema de salida al registrar un intento."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: int
    fecha: datetime


class DocenteIngresoCrear(BaseModel):
    """Esquema de entrada para el inicio de sesión del docente."""

    usuario: str
    contrasena: str


class DocenteRespuesta(BaseModel):
    """Esquema de salida tras autenticar al docente."""

    usuario: str


class FilaReporteRespuesta(BaseModel):
    """Esquema de salida con las métricas de progreso de un niño."""

    nino_id: int
    alias: str
    avatar: str
    intentos: int
    actividades_completadas: int
    tiempo_juego_segundos: int
