# Dudas del encargo

Curso: Lectura. Mecánica: Niveles.

| N.º | Duda | Tipo | Supuesto propuesto | Justificación |
| --- | --- | --- | --- | --- |
| 1 | ¿Dónde se almacena y muestra el cuento corto de cada actividad de lectura? | Vacío | El texto del cuento corto se guarda en el campo `descripcion` de la actividad y se presenta al niño antes o durante las preguntas. | Aprovecha el contrato de datos del MVP sin añadir tablas ni columnas adicionales. |
| 2 | ¿Qué porcentaje exacto desbloquea el siguiente nivel y qué ocurre si se repite un nivel ya abierto con menor puntaje? | Ambigüedad | Se requiere al menos 80 % de aciertos para desbloquear el siguiente nivel y un nivel desbloqueado nunca se vuelve a cerrar. | Define un umbral verificable y evita frustrar al niño si vuelve a practicar. |
| 3 | ¿Cuántas preguntas debe tener como mínimo cada actividad y cuántas opciones por pregunta? | Ambigüedad | Cada actividad tiene al menos 5 preguntas y cada pregunta tiene entre 3 y 4 opciones con una sola respuesta correcta. | Estandariza la estructura de evaluación y permite que el umbral de 80 % equivalga exactamente a 4 de 5 aciertos. |
| 4 | ¿Cómo evalúa el sistema la lectura en voz alta mencionada en los ejemplos del encargo? | Vacío | En el MVP no hay grabación ni evaluación de voz por micrófono; todas las actividades se resuelven mediante preguntas de selección. | Evita problemas de permisos de micrófono y baja conectividad en escuelas y bibliotecas. |
| 5 | ¿Qué ocurre con el conteo de actividades completadas si un niño repite varias veces el mismo nivel? | Ambigüedad | La duración de cada intento se suma al tiempo total de juego, pero la actividad se cuenta una sola vez en el total de actividades completadas. | Evita inflar artificialmente el progreso del niño por repetir el nivel 1. |
| 6 | ¿Cómo se define la longitud adecuada del cuento corto para niños de 6 a 10 años? | Vacío | Cada cuento corto tiene entre 2 y 4 oraciones claras con vocabulario cotidiano para primaria. | Permite que el estudiante lea el texto completo en pantalla en menos de dos minutos. |
| 7 | ¿Qué pasa si el docente deja el servidor en entornos gratuitos donde el disco se borra en cada despliegue? | Vacío | Al iniciar la aplicación se ejecuta una carga inicial idempotente con 1 clase, 3 niños ficticios y 3 actividades iniciales si la base de datos está vacía. | Garantiza que el curso tenga contenido disponible después de cada despliegue. |
