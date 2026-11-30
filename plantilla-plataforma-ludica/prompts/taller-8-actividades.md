# Taller 8: especificación, modelo de datos y actividades

Curso: Lectura. Mecánica: Niveles.

## Especificación

**Objetivo:** redactar specs/spec.md con las seis historias del MVP.

**Herramienta y modelo:** Gemini 4 Hydrogen (High) en Antigravity CLI.

**Prompt:**

```
## Rol
Actúa como analista de requisitos de software.

## Objetivo
Redactar en specs/spec.md la especificación del MVP de la plataforma, con la estructura que ya tiene ese archivo.

## Contexto
Lee AGENTS.md, specs/encargo.md, specs/ficha-mecanica.md, specs/dudas-encargo.md y specs/respuestas-cliente.md. Cuando una respuesta del cliente contradiga un supuesto de dudas-encargo.md, prevalece la respuesta del cliente.

## Restricciones
- Incluye exactamente estas seis historias de usuario:
  H1. El docente gestiona las actividades del curso.
  H2. La plataforma inicia con contenido del curso.
  H3. El niño entra con el código de la clase, su alias y un avatar.
  H4. El niño resuelve una actividad y sabe de inmediato si acertó.
  H5. La plataforma aplica la regla de la mecánica.
  H6. El docente consulta el progreso de cada niño.
- Cada historia tiene al menos dos criterios Dado/Cuando/Entonces, con los valores exactos de specs/respuestas-cliente.md.
- Todas las actividades son preguntas con 3 o 4 opciones y una respuesta correcta. Los demás tipos de actividad del encargo van en la sección Fuera de alcance.
- Las dudas que no responde el cliente van en Dudas abiertas, con el supuesto de dudas-encargo.md.
- No agregues funcionalidades que no estén en los documentos.
- En la tabla de Dudas abiertas, la columna Respuesta del cliente se renombra como Supuesto, porque esas dudas no tienen respuesta del cliente.
- Modifica solo specs/spec.md.

## Formato de salida
Antes de escribir, muestra la lista de historias con sus criterios resumidos en una línea cada uno y espera mi aprobación.

## Ejemplo
H5. Como niño, quiero desbloquear el siguiente nivel al obtener al menos 80 % de aciertos, para avanzar progresivamente en el curso de lectura.
- Dado que el niño inicia el curso, cuando consulta sus niveles, entonces el nivel 1 está abierto y los niveles posteriores están bloqueados.
- Dado que el niño logra 4 de 5 aciertos (80 %) en el nivel 1, cuando termina la actividad, entonces se desbloquea el nivel 2; si logra 3 de 5 (60 %), el nivel 2 permanece bloqueado.

## Criterio de éxito
Las seis historias tienen al menos dos criterios cada una y ningún criterio usa términos vagos como rápido, fácil o adecuado.
```

**Resultado:** Se redactó `specs/spec.md` con las seis historias H1–H6, criterios Dado/Cuando/Entonces verificables usando los valores exactos de Niveles (80 %, 4 de 5 vs 3 de 5, persistencia de nivel abierto y mejor porcentaje por nivel) y los 6 avatares. También se completaron `specs/respuestas-cliente.md` (Niveles) y los insumos base del curso de Lectura (`specs/encargo.md`, `specs/ficha-mecanica.md`, `specs/dudas-encargo.md` y `prompts/plantilla.md`). No fue necesario corregir criterios tras la verificación.

## Modelo de datos

**Objetivo:** crear los modelos, app/db.py y el diagrama entidad-relación.

**Herramienta y modelo:** Gemini 4 Hydrogen (High) en Antigravity CLI.

**Prompt:**

```
## Rol
Actúa como desarrollador backend con experiencia en FastAPI y SQLModel.

## Objetivo
Crear el modelo de datos del MVP y la conexión con la base de datos:
1. En app/modelos/__init__.py, los modelos de tabla Clase, Nino, Actividad, Pregunta e Intento, con los campos del contrato.
2. En app/db.py, la variable motor, la función crear_tablas() y la dependencia obtener_sesion(), que entrega una sesión por petición.
3. En app/main.py, un ciclo de vida (lifespan) que llame a crear_tablas() al iniciar la aplicación.
4. En specs/plan.md, el diagrama entidad-relación en Mermaid, dentro de la sección Modelo de datos.

## Contexto
Lee AGENTS.md, specs/spec.md, specs/plan.md y app/main.py.
Contrato de datos:
- Clase: id, nombre, codigo (texto de 6 caracteres, único).
- Nino: id, alias, avatar, clase_id (clave foránea a Clase).
- Actividad: id, titulo, descripcion (texto opcional, vacío por defecto), orden (entero).
- Pregunta: id, enunciado, opciones (lista de textos), respuesta_correcta, actividad_id (clave foránea a Actividad).
- Intento: id, nino_id, actividad_id, aciertos, total, duracion_segundos, fecha (fecha y hora).

## Restricciones
- Usa exactamente los nombres de clases y campos del contrato.
- Guarda opciones en una columna JSON.
- La URL de la base de datos se lee de la variable de entorno DATABASE_URL, con el valor por defecto sqlite:///./plataforma.db.
- No agregues dependencias: sqlmodel ya está en requirements.txt.
- No crees endpoints ni modifiques las pruebas.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
Pregunta(enunciado="¿Qué encontró el zorro curioso en el bosque?", opciones=["Una llave dorada", "Un barco", "Un tren"], respuesta_correcta="Una llave dorada", actividad_id=1)

## Criterio de éxito
python -m pytest -v pasa todas las pruebas existentes, ruff check . no reporta errores y el comando python -c "import app.main" termina sin errores. No dejes ningún servidor en ejecución. Si después de 3 intentos no se cumple, detente y explica el problema.
```

**Resultado:** Se crearon las cinco tablas SQLModel en `app/modelos/__init__.py` con `opciones` en columna `JSON`, la configuración de motor y sesiones en `app/db.py`, el `lifespan` en `app/main.py` y el diagrama `erDiagram` en `specs/plan.md`. Se verificó el SQL `CREATE TABLE pregunta` con `echo=True`, las 6 pruebas pasaron y Ruff quedó en verde sin correcciones adicionales.

## API de actividades

**Objetivo:** implementar el CRUD de actividades hasta que pasen las pruebas de aceptación.

**Herramienta y modelo:** Gemini 4 Hydrogen (High) en Antigravity CLI.

**Prompt:**

```
## Rol
Actúa como desarrollador backend con experiencia en FastAPI y SQLModel.

## Objetivo
Implementar la API de actividades de la historia H1: crear, listar, consultar, actualizar y eliminar actividades con sus preguntas, según el contrato.

## Contexto
Lee AGENTS.md, la historia H1 de specs/spec.md, app/modelos/__init__.py, app/db.py, tests/aceptacion/conftest.py y tests/aceptacion/test_actividades.py. Las pruebas son el contrato: si el código y la prueba no coinciden, se corrige el código.
Contrato de la API:
- GET /api/actividades: 200 con la lista de actividades ordenadas por orden, cada una con sus preguntas.
- POST /api/actividades: 201 con la actividad creada, su id y el id de cada pregunta.
- GET /api/actividades/{id}: 200, o 404 si no existe.
- PUT /api/actividades/{id}: 200 y reemplaza titulo, descripcion, orden y preguntas, o 404 si no existe.
- DELETE /api/actividades/{id}: 204 y elimina también sus preguntas, o 404 si no existe.
- Responde 422 si el titulo está vacío, si hay menos de 5 preguntas, si una pregunta tiene menos de 3 o más de 4 opciones, o si la respuesta correcta no está entre las opciones.

## Restricciones
- La lógica va en app/servicios/actividades.py y las rutas en app/rutas/actividades.py, sin lógica de negocio. El router se registra en app/main.py.
- Las validaciones se declaran en esquemas de Pydantic para que FastAPI responda 422.
- El router usa tags=["Actividades"], para que /docs agrupe las operaciones en la sección Actividades.
- La sesión se recibe con Annotated[Session, Depends(obtener_sesion)], porque Ruff rechaza Depends como valor por defecto (regla B008).
- No modifiques ningún archivo de la carpeta tests.
- No agregues dependencias.

## Formato de salida
Antes de escribir código, muestra el plan con las rutas completas de los archivos y espera mi aprobación.

## Ejemplo
POST /api/actividades con {"titulo": "El zorro curioso", "orden": 1, "preguntas": [{"enunciado": "¿Qué encontró el zorro en el bosque?", "opciones": ["Una llave dorada", "Un barco", "Un tren"], "respuesta_correcta": "Una llave dorada"}, y cuatro preguntas más]} responde 201 con la misma actividad, su id y el id de cada pregunta.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_actividades.py, y ruff check . no reporta errores. Si después de 3 intentos no se cumple, detente y explica el problema.
```

**Resultado:** Se implementó en 1 intento la API completa en `app/esquemas.py`, `app/servicios/actividades.py` y `app/rutas/actividades.py` con el router registrado en `app/main.py`. Las 18 pruebas (`6` de `test_inicio.py` y `12` de `test_actividades.py`) pasaron en verde y `ruff check .` no reportó errores. No fue necesario corregir archivos de pruebas ni agregar dependencias.

## Contenido inicial

**Objetivo:** cargar 3 actividades de 5 preguntas del curso.

**Herramienta y modelo:** Gemini 4 Hydrogen (High) en Antigravity CLI.

**Prompt:**

```
## Rol
Actúa como desarrollador backend y diseñador de contenidos educativos para niños de 6 a 10 años.

## Objetivo
Crear en app/datos_iniciales.py la función cargar_datos_iniciales(sesion), que carga el contenido inicial del curso Lectura, y llamarla en el ciclo de vida de app/main.py después de crear_tablas().

## Contexto
Lee AGENTS.md, specs/encargo.md, specs/respuestas-cliente.md, app/modelos/__init__.py, app/main.py y tests/aceptacion/test_datos_iniciales.py.

## Restricciones
- Carga una clase con un código de 6 caracteres, 3 niños con alias de animales y avatares de la lista de specs/respuestas-cliente.md, y 3 actividades de 5 preguntas cada una, con su descripción.
- Las preguntas siguen los temas y los ejemplos de specs/encargo.md, tienen 3 o 4 opciones y una sola respuesta correcta.
- Solo carga los datos si la base de datos no tiene ninguna clase, para que al ejecutarla dos veces no se duplique nada.
- Todos los datos son ficticios y los alias no son nombres de personas.
- No modifiques ningún archivo de la carpeta tests.

## Formato de salida
Antes de escribir código, muestra los títulos de las 3 actividades y sus 15 preguntas con sus opciones y la respuesta correcta, y espera mi aprobación.

## Ejemplo
Actividad 1: «El zorro y la llave dorada». Pregunta: «¿Cómo se llamaba el zorro del cuento?». Opciones: Bruno, Mateo, Simón. Respuesta correcta: Bruno.

## Criterio de éxito
python -m pytest -v pasa todas las pruebas, incluidas las de tests/aceptacion/test_datos_iniciales.py, y ruff check . no reporta errores. Si después de 3 intentos no se cumple, detente y explica el problema.
```

**Resultado:** Se generó la carga inicial idempotente para Lectura con la clase `LEC301`, tres niños con alias de animales (`Colibrí Veloz`, `Búho Lector`, `Tortuga Sabia` con avatares `colibri`, `buho`, `tortuga`) y 3 cuentos cortos (`El zorro y la llave dorada`, `El barco de papel de Luna` y `El jardín de las luciérnagas`), cada uno con 5 preguntas de comprensión lectora revisadas manualmente una por una sin correcciones necesarias. Las 20 pruebas y Ruff pasaron en verde.
