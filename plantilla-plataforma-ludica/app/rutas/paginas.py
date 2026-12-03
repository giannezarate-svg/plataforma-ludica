"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.rutas.dependencias import DocenteOpcionalDep, NinoOpcionalDep, SesionDep
from app.servicios import docentes as servicio_docentes
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica
from app.servicios import ninos as servicio_ninos
from app.servicios import reporte as servicio_reporte

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    """Portada de la plataforma."""
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def formulario_entrar(request: Request):
    """Muestra el formulario para escribir el código de la clase."""
    return plantillas.TemplateResponse(
        request,
        "entrar.html",
        {"error": None, "codigo": ""},
    )


@router.post("/entrar")
def procesar_codigo(codigo: Annotated[str, Form()]):
    """Normaliza el código a mayúsculas y redirige a la selección de alias y avatar."""
    codigo_limpio = codigo.strip().upper()
    if not codigo_limpio:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    return RedirectResponse(
        url=f"/entrar/{codigo_limpio}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def elegir_alias_y_avatar(request: Request, codigo: str, sesion: SesionDep):
    """Muestra los alias de la clase y los seis avatares disponibles."""
    codigo_limpio = codigo.strip().upper()
    ninos = servicio_ninos.listar_ninos_por_codigo(sesion, codigo_limpio)
    if ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {
                "error": f"No encontramos ninguna clase con el código {codigo_limpio}.",
                "codigo": codigo_limpio,
            },
        )
    return plantillas.TemplateResponse(
        request,
        "elegir.html",
        {
            "codigo": codigo_limpio,
            "ninos": ninos,
            "avatares": servicio_ninos.AVATARES_VALIDOS,
            "error": None,
        },
    )


@router.post("/entrar/{codigo}")
def confirmar_ingreso(
    request: Request,
    codigo: str,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[str, Form()],
    sesion: SesionDep,
):
    """Guarda el avatar, abre la sesión del niño y redirige a /juego."""
    codigo_limpio = codigo.strip().upper()
    if avatar not in servicio_ninos.AVATARES_VALIDOS:
        ninos = servicio_ninos.listar_ninos_por_codigo(sesion, codigo_limpio) or []
        return plantillas.TemplateResponse(
            request,
            "elegir.html",
            {
                "codigo": codigo_limpio,
                "ninos": ninos,
                "avatares": servicio_ninos.AVATARES_VALIDOS,
                "error": "Selecciona un avatar válido.",
            },
        )
    nino = servicio_ninos.ingresar_nino(sesion, codigo_limpio, nino_id, avatar)
    if nino is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {
                "error": "El código de clase o el alias elegido no es válido.",
                "codigo": codigo_limpio,
            },
        )
    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/juego", response_class=HTMLResponse)
def pantalla_juego(request: Request, nino: NinoOpcionalDep, sesion: SesionDep):
    """Muestra la bienvenida del niño y la lista de actividades según los niveles abiertos."""
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividades = servicio_juego.listar_actividades_juego(sesion)
    datos_progreso = servicio_mecanica.progreso(sesion, nino.id)
    abiertos = set(datos_progreso.get("niveles_abiertos", []))
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {"nino": nino, "actividades": actividades, "niveles_abiertos": abiertos},
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pantalla_jugar_actividad(
    request: Request,
    actividad_id: int,
    nino: NinoOpcionalDep,
    sesion: SesionDep,
):
    """Muestra la pantalla interactiva para resolver una actividad desbloqueada."""
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividad = servicio_juego.obtener_actividad_basica(sesion, actividad_id)
    if actividad is None:
        return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)
    datos_progreso = servicio_mecanica.progreso(sesion, nino.id)
    if actividad.orden not in datos_progreso.get("niveles_abiertos", []):
        return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {"nino": nino, "actividad": actividad},
    )


@router.post("/salir")
def salir_juego(request: Request):
    """Cierra la sesión del niño y redirige al formulario de entrada."""
    request.session.pop("nino_id", None)
    return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/docente/ingreso", response_class=HTMLResponse)
def formulario_docente(request: Request):
    """Muestra el formulario de acceso para el docente."""
    return plantillas.TemplateResponse(
        request,
        "docente_ingreso.html",
        {"error": None, "usuario": ""},
    )


@router.post("/docente/ingreso")
def procesar_ingreso_docente(
    request: Request,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
    sesion: SesionDep,
):
    """Autentica al docente y redirige al reporte de progreso."""
    docente = servicio_docentes.autenticar(sesion, usuario.strip(), contrasena)
    if docente is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {
                "error": "Usuario o contraseña incorrectos.",
                "usuario": usuario.strip(),
            },
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse(
        url="/docente/reporte",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/docente/reporte", response_class=HTMLResponse)
def pagina_reporte_docente(
    request: Request,
    docente: DocenteOpcionalDep,
    sesion: SesionDep,
    alias: str = "",
):
    """Muestra la tabla de progreso de los niños y el filtro por alias."""
    if docente is None:
        return RedirectResponse(
            url="/docente/ingreso",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    filas = servicio_reporte.generar_reporte(sesion, alias or None)
    estados_mecanica = servicio_reporte.estados_mecanica_por_nino(sesion, filas)
    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {
            "docente": docente,
            "filas": filas,
            "alias": alias,
            "estados_mecanica": estados_mecanica,
        },
    )


@router.post("/docente/salir")
def salir_docente_pagina(request: Request):
    """Cierra la sesión del docente y redirige a la pantalla de ingreso."""
    request.session.pop("docente_id", None)
    return RedirectResponse(
        url="/docente/ingreso",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/docente/reporte.csv")
def descargar_reporte_csv(
    docente: DocenteOpcionalDep,
    sesion: SesionDep,
    alias: str = "",
):
    """Exporta el reporte de progreso en formato CSV para descarga directa."""
    if docente is None:
        return RedirectResponse(
            url="/docente/ingreso",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    contenido = servicio_reporte.generar_reporte_csv(sesion, alias or None)
    return Response(
        content=contenido,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="reporte.csv"'},
    )


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
