# AGENTS.md

Leer este archivo y STATE.md antes de cualquier cambio.

## Proyecto
Plataforma web lúdica para niños.
Curso: Lectura.
Mecánica: Niveles.
Regla: desbloquear el siguiente nivel con mínimo 80 % de aciertos.
Roles: docente y niño. El niño ingresa con código de clase y avatar, sin correo.

## Tecnologías
Python 3.11+, FastAPI, Jinja2, SQLModel, SQLite, PostgreSQL, pytest, Ruff, GitHub Actions y Render.

## Estructura
- app/rutas/: reciben peticiones y llaman servicios.
- app/servicios/: reglas de negocio.
- app/modelos/: modelos de datos.
- app/templates/ y app/static/: interfaz y PWA.
- tests/: pruebas del proyecto.

## Comandos
Instalar: `pip install -r requirements-dev.txt`; ejecutar: `uvicorn app.main:app --reload`; probar: `pytest -v`; estilo: `ruff check .`.

## Convenciones
- Usar nombres claros y completos en español.
- Hacer cambios pequeños y probarlos.
- Revisar los cambios antes de aprobarlos.
- No hacer commit ni push: los hace el desarrollador.

## Qué no hacer
- No escribir claves ni contraseñas en el código.
- No instalar dependencias sin verificarlas.
- No modificar ni borrar pruebas para hacerlas pasar.
- No usar datos personales reales.

## Lecciones aprendidas
Registrar cada error del agente y la regla para evitar repetirlo.
- Las dependencias de FastAPI se declaran con `Annotated[Session, Depends(obtener_sesion)]`, porque Ruff rechaza `Depends` como valor por defecto (regla B008).
- En `crear_tablas()` se debe importar `app.modelos` antes de llamar a `SQLModel.metadata.create_all(motor)`; de lo contrario no se crea ninguna tabla ni aparece error.
- Los archivos en `tests/aceptacion/` constituyen el contrato del taller y nunca deben modificarse para hacer pasar las pruebas.
- Los campos `datetime` sin zona horaria se declaran con `sa_column=Column(DateTime)` y se guardan en hora de Colombia (`timezone(timedelta(hours=-5))`), porque SQLModel rechaza fechas sin zona horaria en columnas declaradas de otra forma.
- Los campos de formularios HTML y dependencias de FastAPI se declaran con `Annotated` (por ejemplo `Annotated[str, Form()]`) para evitar errores de Ruff (regla B008) y mantener limpias las firmas de las rutas.
- Las importaciones en módulos modificados deben verificarse con `ruff check .` antes de cerrar cada actividad para detectar ordenamientos pendientes (regla I001).
