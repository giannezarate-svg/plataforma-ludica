# STATE.md

Estado del proyecto. Leer al iniciar cada sesión y actualizar al cerrarla.

## Estado actual

Taller 8 completado a nivel de código y pruebas locales en la rama `taller-8/actividades`:
- Especificación del MVP (`specs/spec.md`) con las 6 historias y `specs/respuestas-cliente.md` para la mecánica Niveles.
- Modelo de datos en `app/modelos/__init__.py` (`Clase`, `Nino`, `Actividad`, `Pregunta`, `Intento`), conexión en `app/db.py`, ciclo de vida en `app/main.py` y diagrama entidad-relación en `specs/plan.md`.
- API CRUD de actividades (`/api/actividades`) implementada en `app/esquemas.py`, `app/servicios/actividades.py` y `app/rutas/actividades.py`.
- Carga inicial idempotente para el curso de Lectura en `app/datos_iniciales.py` con 1 clase (`LEC301`), 3 niños ficticios y 3 cuentos cortos con 5 preguntas cada uno.
- Las 20 pruebas (`tests/test_inicio.py`, `tests/aceptacion/test_actividades.py`, `tests/aceptacion/test_datos_iniciales.py`) pasan y `ruff check .` no reporta errores.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 23/11/2026 | Curso Lectura y mecánica Niveles | Según la asignación del proyecto |
| 23/11/2026 | Desbloqueo con 80 % de aciertos | Cumplir la regla de la mecánica |
| 30/11/2026 | Guardar el cuento corto en `Actividad.descripcion` | Cumplir el contrato de datos del MVP sin agregar tablas ni columnas adicionales |
| 30/11/2026 | Separar validación en `app/esquemas.py` y consultas en `app/servicios/actividades.py` | Mantener las rutas limpias y responder HTTP 422 automáticamente |
| 30/11/2026 | Carga inicial idempotente verificando si existe alguna `Clase` | Evitar duplicar datos al reiniciar la aplicación en entornos como Render |

## Siguiente paso

Publicar la rama `taller-8/actividades`, abrir y fusionar el Pull Request en GitHub, verificar el despliegue en Render (`https://plataforma-ludica-jy26.onrender.com/api/actividades`), etiquetar `taller-8` y continuar con el Taller 9: entrada del niño, pantalla de juego y regla de la mecánica Niveles.
