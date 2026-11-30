# Especificación: Plataforma Lúdica de Lectura con Niveles

## Contexto

- **Cliente:** Una fundación educativa orientada a fortalecer la comprensión lectora en niños de primaria (6 a 10 años) en colegios y bibliotecas comunitarias.
- **Problema que resuelve:** Permite que los niños lean cuentos cortos y respondan preguntas de comprensión lectora avanzando por niveles progresivos, mientras el docente gestiona las actividades y consulta el rendimiento por nivel sin configuraciones complejas.
- **Mecánica lúdica (Niveles):** Cada actividad corresponde a un nivel según su campo `orden`. El nivel 1 está siempre abierto; el siguiente nivel se desbloquea cuando el niño logra 80 % o más de aciertos (por ejemplo, 4 de 5) en el nivel anterior, y un nivel abierto nunca se vuelve a cerrar.
- **Acceso:** Dos roles: docente y niño. El niño ingresa sin correo ni contraseña usando el código de la clase de 6 caracteres, su alias ficticio y uno de los 6 avatares (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho` y `rana`).

## Historias de usuario

### H1. El docente gestiona las actividades del curso

Como **docente**,
quiero **crear, consultar, actualizar y eliminar actividades de lectura con su cuento corto y sus preguntas**,
para **mantener actualizado el contenido de comprensión lectora del curso**.

**Criterios de aceptación**

- Dado que el docente envía una actividad con título no vacío, descripción opcional para el cuento corto, un entero en `orden` y al menos 5 preguntas (cada una con 3 o 4 opciones y una `respuesta_correcta` incluida en `opciones`), cuando realiza `POST /api/actividades`, entonces el sistema responde `201` con la actividad creada, su `id` y el `id` de cada pregunta.
- Dado que el docente envía una actividad con título vacío, con menos de 5 preguntas, con alguna pregunta de menos de 3 o más de 4 opciones, o con una `respuesta_correcta` ausente en `opciones`, cuando realiza `POST /api/actividades`, entonces el sistema rechaza la petición con código `422`.
- Dado que existen actividades registradas, cuando el docente consulta `GET /api/actividades`, actualiza con `PUT /api/actividades/{id}` o elimina con `DELETE /api/actividades/{id}`, entonces la lista se devuelve ordenada por `orden`, la actualización reemplaza los campos y preguntas anteriores devolviendo `200`, la eliminación borra la actividad junto con sus preguntas devolviendo `204`, y cualquier identificador inexistente responde `404`.

### H2. La plataforma inicia con contenido del curso

Como **docente**,
quiero **que la plataforma cargue automáticamente una clase, niños ficticios y actividades de lectura al iniciar cuando la base de datos está vacía**,
para **contar con contenido inicial de Lectura desde el primer despliegue sin crearlo manualmente**.

**Criterios de aceptación**

- Dado que la base de datos no contiene ninguna clase registrada, cuando la aplicación inicia y ejecuta `cargar_datos_iniciales(sesion)`, entonces inserta exactamente 1 clase con código de 6 caracteres, 3 niños ficticios con alias de animales y avatares válidos (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho` o `rana`), y 3 actividades de Lectura con cuento corto en `descripcion` y 5 preguntas de 3 o 4 opciones cada una.
- Dado que la base de datos ya contiene al menos una clase registrada, cuando la aplicación vuelve a iniciar o se ejecuta `cargar_datos_iniciales(sesion)` nuevamente, entonces no inserta registros nuevos y conserva exactamente 1 clase, 3 niños y 3 actividades iniciales.

### H3. El niño entra con el código de la clase, su alias y un avatar

Como **niño**,
quiero **ingresar escribiendo el código de mi clase, eligiendo mi alias y seleccionando uno de los 6 avatares**,
para **acceder a mis niveles de lectura sin usar correo electrónico ni contraseña**.

**Criterios de aceptación**

- Dado que existe una clase con código de 6 caracteres en la base de datos, cuando el niño escribe ese código, entonces la plataforma muestra únicamente los alias de los niños pertenecientes a esa clase y los 6 avatares permitidos (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho` y `rana`).
- Dado que el niño selecciona su alias y uno de los 6 avatares permitidos, cuando confirma el ingreso, entonces accede a la vista de niveles del curso sin que se le pida correo ni contraseña.
- Dado que el niño escribe un código de clase que no existe, cuando intenta ingresar, entonces el sistema impide el acceso e informa que el código no corresponde a ninguna clase registrada.

### H4. El niño resuelve una actividad y sabe de inmediato si acertó

Como **niño**,
quiero **leer el cuento corto de la actividad, responder sus preguntas y recibir confirmación inmediata tras cada elección**,
para **saber al instante si comprendí la lectura y cuál era la respuesta correcta**.

**Criterios de aceptación**

- Dado que el niño abre una actividad desbloqueada de 5 o más preguntas, cuando selecciona una de las 3 o 4 opciones de la pregunta actual, entonces el sistema indica de inmediato si la opción elegida coincide o no con `respuesta_correcta`.
- Dado que el niño responde la última pregunta de la actividad, cuando finaliza el intento, entonces el sistema guarda un registro `Intento` con `aciertos`, `total`, `duracion_segundos`, `fecha` y calcula el porcentaje de aciertos como `(aciertos / total) * 100`.

### H5. La plataforma aplica la regla de la mecánica

Como **niño**,
quiero **desbloquear el siguiente nivel de lectura cuando alcanzo al menos 80 % de aciertos en el nivel anterior**,
para **avanzar de forma progresiva por las lecturas del curso**.

**Criterios de aceptación**

- Dado que el niño ingresa al curso de lectura por primera vez, cuando consulta los niveles disponibles, entonces el nivel 1 (`orden = 1`) está abierto y los niveles con `orden >= 2` permanecen bloqueados hasta superar el nivel previo.
- Dado que el niño completa el nivel 1 de 5 preguntas con 4 aciertos (80 %), cuando termina el intento, entonces el nivel 2 queda desbloqueado; si obtiene 3 aciertos (60 %), el nivel 2 permanece bloqueado.
- Dado que el niño ya tiene abierto el nivel 2 y repite el nivel 1 obteniendo 2 de 5 aciertos (40 %), cuando vuelve a la lista de niveles, entonces el nivel 2 permanece abierto y nunca se vuelve a cerrar.

### H6. El docente consulta el progreso de cada niño

Como **docente**,
quiero **consultar el tiempo de juego, las actividades completadas sin repetir y el mejor porcentaje obtenido por cada niño en cada nivel**,
para **hacer seguimiento del avance de comprensión lectora de mi clase**.

**Criterios de aceptación**

- Dado que un niño ha registrado dos o más intentos en la plataforma, incluso repitiendo una misma actividad, cuando el docente consulta el progreso de la clase, entonces el sistema muestra como tiempo de juego la suma total de `duracion_segundos` de todos los intentos y cuenta las actividades completadas sin repetir.
- Dado que un niño completó un nivel con 60 % en su primer intento y luego con 100 % (o viceversa: 100 % y luego 60 %), cuando el docente consulta el progreso por nivel, entonces visualiza `100 %` como el mejor porcentaje obtenido por ese niño en dicho nivel.

## Requisitos funcionales

| Código | Requisito | Historia |
| --- | --- | --- |
| RF1 | Exponer operaciones CRUD en `/api/actividades` con ordenamiento por `orden`, validaciones en esquemas Pydantic y borrado en cascada de preguntas. | H1 |
| RF2 | Ejecutar carga inicial idempotente de 1 clase, 3 niños ficticios y 3 actividades de Lectura (cuento corto en `descripcion` y 5 preguntas cada una). | H2 |
| RF3 | Permitir el ingreso del niño mediante código de clase de 6 caracteres, selección de alias y selección de avatar (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho`, `rana`). | H3 |
| RF4 | Presentar el cuento corto y las preguntas con 3 o 4 opciones, retroalimentación inmediata por respuesta y registro de `Intento`. | H4 |
| RF5 | Aplicar la mecánica Niveles: nivel 1 siempre abierto, desbloqueo del siguiente nivel con `>= 80 %` de aciertos y persistencia del estado abierto. | H5 |
| RF6 | Calcular y mostrar al docente el tiempo total de juego, las actividades completadas sin repetir y el mejor porcentaje por niño en cada nivel. | H6 |

## Requisitos no funcionales

| Código | Requisito | Cómo se verifica |
| --- | --- | --- |
| RNF1 | Separación de capas: rutas en `app/rutas/`, lógica en `app/servicios/` y entidades en `app/modelos/`. | Inspección de módulos y ausencia de consultas SQL en rutas. |
| RNF2 | Protección de datos de menores: sin correos ni contraseñas para niños; solo alias ficticios de animales. | Revisión del modelo `Nino` y de la carga inicial en `app/datos_iniciales.py`. |
| RNF3 | Validación estricta de contratos HTTP (`200`, `201`, `204`, `404`, `422`) y calidad de código. | Ejecución en verde de `pytest -v` y `ruff check .`. |

## Casos límite

- **Umbral exacto de desbloqueo (80 %):** En una actividad de 5 preguntas, 4 aciertos (80 %) desbloquean el siguiente nivel y 3 aciertos (60 %) no lo desbloquean.
- **Intento posterior con menor porcentaje:** Repetir un nivel ya superado obteniendo menos de 80 % conserva desbloqueado el nivel siguiente y conserva el mejor porcentaje histórico para el docente.
- **Repetición de actividades en métricas:** Si un niño resuelve el nivel 1 tres veces, la suma de `duracion_segundos` incluye los 3 intentos, pero la actividad cuenta como 1 sola actividad completada.
- **Ejecución repetida de la carga inicial:** Si ya existe una clase en la base de datos, `cargar_datos_iniciales` no crea ni duplica clases, niños ni actividades.

## Fuera de alcance

- Actividades distintas a preguntas con 3 o 4 opciones y una respuesta correcta, tales como lectura en voz alta evaluada por micrófono o arrastrar fragmentos para ordenar un cuento.
- Gestión de múltiples cursos simultáneos, registro con correo electrónico o autenticación con contraseña para los niños.
- Carga de archivos multimedia pesados (audio o video narrado) en esta fase del MVP.

## Criterios de terminado

- Las seis historias de usuario tienen al menos dos criterios Dado/Cuando/Entonces verificables y alineados con `specs/respuestas-cliente.md`.
- La sección Fuera de alcance delimita los tipos de actividad excluidos del MVP.
- Ningún criterio contiene términos subjetivos y las dudas no respondidas por el cliente conservan su supuesto en `Dudas abiertas`.

## Dudas abiertas

| N.º | Duda | Tipo | Supuesto | Justificación |
| --- | --- | --- | --- | --- |
| 1 | ¿Dónde se almacena y muestra el cuento corto de cada actividad de lectura? | Vacío | El texto del cuento corto se guarda en el campo `descripcion` de la actividad y se presenta al niño antes o durante las preguntas. | Aprovecha el contrato de datos del MVP sin añadir tablas ni columnas adicionales. |
| 4 | ¿Cómo evalúa el sistema la lectura en voz alta mencionada en los ejemplos del encargo? | Vacío | En el MVP no hay grabación ni evaluación de voz por micrófono; este tipo de actividad queda fuera de alcance. | Evita problemas de permisos de micrófono y baja conectividad en escuelas y bibliotecas. |
| 6 | ¿Cómo se define la longitud del cuento corto para niños de 6 a 10 años? | Vacío | Cada cuento corto tiene entre 2 y 4 oraciones claras con vocabulario cotidiano para primaria. | Permite que el estudiante lea el texto completo en pantalla antes de responder las preguntas. |
