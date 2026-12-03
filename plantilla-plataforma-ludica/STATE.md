# STATE.md

Estado del proyecto. Leer al iniciar cada sesión y actualizar al cerrarla.

## Estado actual

MVP completo (versión 1.0.0) desarrollado en el Taller 9:
- Entrada del niño (`/entrar`, `/entrar/{codigo}`, `/api/clases/{codigo}/ninos`, `/api/ingreso`, `/api/yo`, `/api/salida`) con cookie de sesión firmada mediante `SessionMiddleware` e `itsdangerous`.
- Pantalla de juego (`/juego`, `/juego/{id}`, `/api/actividades/{id}/jugar`, `/api/actividades/{id}/respuestas`, `/api/intentos`) con evaluación de respuestas en el servidor y almacenamiento de fecha en hora de Colombia (`UTC-5`).
- Regla de la mecánica **Niveles** aislada en `app/servicios/mecanica.py` (`UMBRAL = 80`) y expuesta en `GET /api/progreso`.
- Acceso del docente (`/docente/ingreso`, `/api/docente/ingreso`, `/api/docente/salida`) con contraseñas derivadas con PBKDF2-SHA256 (`600 000` iteraciones, sal de 16 bytes) y protección de `POST`, `PUT` y `DELETE` de `/api/actividades`.
- Reporte de progreso (`/docente/reporte`, `/api/reporte`) con filtro por alias insensible a mayúsculas/minúsculas.
- Documentación de la versión 1.0 en `README.md` y pruebas de aceptación en verde (`70 passed` y `ruff check .` sin errores).

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 23/11/2026 | Curso Lectura y mecánica Niveles | Según la asignación del proyecto |
| 23/11/2026 | Desbloqueo con 80 % de aciertos | Cumplir la regla de la mecánica |
| 30/11/2026 | Guardar el cuento corto en `Actividad.descripcion` | Cumplir el contrato de datos del MVP sin agregar tablas ni columnas adicionales |
| 03/12/2026 | Evaluar respuestas en el servidor (`POST /respuestas`) | Evitar que el navegador conozca `respuesta_correcta` antes de responder |
| 03/12/2026 | Guardar `Intento.fecha` en hora de Colombia (`UTC-5`) con `sa_column=Column(DateTime)` | Evitar el desfase UTC de Render y cumplir la validación de SQLModel |
| 03/12/2026 | Aislar la mecánica en `app/servicios/mecanica.py` | Permitir pruebas unitarias directas sin depender de FastAPI ni sesiones HTTP |
| 03/12/2026 | Derivar contraseñas con PBKDF2-SHA256 de biblioteca estándar y `DOCENTE_CONTRASENA` | Evitar dependencias externas de hashing y mantener los secretos fuera del código |

## Siguiente paso

Etiquetar la versión `v1.0` en `main` e implementar las actividades extra opcionales (columna del estado de la mecánica en `/docente/reporte` y exportación del reporte a CSV en `/docente/reporte.csv`).
