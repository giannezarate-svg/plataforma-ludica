"""Carga inicial idempotente del curso de Lectura."""

import os

from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Docente, Nino, Pregunta
from app.servicios.docentes import crear_docente

ACTIVIDADES_INICIALES = [
    {
        "titulo": "El zorro y la llave dorada",
        "descripcion": (
            "Un zorro curioso llamado Bruno encontró una llave dorada junto al río azul. "
            "Primero le preguntó a la rana Clara si era suya, pero ella dijo que no. "
            "Luego la ardilla Mila recordó que era la llave de la biblioteca del roble."
        ),
        "orden": 1,
        "preguntas": [
            {
                "enunciado": "¿Cómo se llamaba el zorro del cuento?",
                "opciones": ["Bruno", "Mateo", "Simón"],
                "respuesta_correcta": "Bruno",
            },
            {
                "enunciado": "¿Qué encontró Bruno junto al río azul?",
                "opciones": ["Una llave dorada", "Un mapa viejo", "Una campana"],
                "respuesta_correcta": "Una llave dorada",
            },
            {
                "enunciado": "¿A quién le preguntó primero si la llave era suya?",
                "opciones": ["A la rana Clara", "Al búho Tomás", "A la tortuga Lola"],
                "respuesta_correcta": "A la rana Clara",
            },
            {
                "enunciado": "¿Quién recordó de dónde era la llave?",
                "opciones": ["La ardilla Mila", "El pez Paco", "El pato Lino"],
                "respuesta_correcta": "La ardilla Mila",
            },
            {
                "enunciado": "¿Qué abría la llave dorada?",
                "opciones": [
                    "La biblioteca del roble",
                    "La puerta del molino",
                    "Un cofre de arena",
                    "La casa del río",
                ],
                "respuesta_correcta": "La biblioteca del roble",
            },
        ],
    },
    {
        "titulo": "El barco de papel de Luna",
        "descripcion": (
            "Luna dobló una hoja blanca para hacer un barco de papel y lo puso a navegar "
            "en un charco después de la lluvia. Una brisa suave lo llevó hasta la orilla "
            "donde descansaba un caracol verde. Luna sonrió porque su barco completó el "
            "viaje sin mojarse por dentro."
        ),
        "orden": 2,
        "preguntas": [
            {
                "enunciado": "¿De qué material estaba hecho el barco de Luna?",
                "opciones": ["De papel", "De madera", "De cartón"],
                "respuesta_correcta": "De papel",
            },
            {
                "enunciado": "¿Dónde puso Luna a navegar su barco?",
                "opciones": [
                    "En un charco después de la lluvia",
                    "En una piscina honda",
                    "En el mar abierto",
                ],
                "respuesta_correcta": "En un charco después de la lluvia",
            },
            {
                "enunciado": "¿Qué impulsó el barco hasta la orilla?",
                "opciones": ["Una brisa suave", "Un remo pequeño", "Un pez saltarín"],
                "respuesta_correcta": "Una brisa suave",
            },
            {
                "enunciado": "¿Qué animal descansaba en la orilla?",
                "opciones": [
                    "Un caracol verde",
                    "Una mariposa roja",
                    "Un sapo grande",
                    "Una hormiga negra",
                ],
                "respuesta_correcta": "Un caracol verde",
            },
            {
                "enunciado": "¿Por qué sonrió Luna al final del cuento?",
                "opciones": [
                    "Porque su barco completó el viaje sin mojarse por dentro",
                    "Porque encontró otro barco más grande",
                    "Porque dejó de hacer frío",
                ],
                "respuesta_correcta": (
                    "Porque su barco completó el viaje sin mojarse por dentro"
                ),
            },
        ],
    },
    {
        "titulo": "El jardín de las luciérnagas",
        "descripcion": (
            "Al caer la tarde, tres luciérnagas encendieron sus luces amarillas sobre el "
            "jardín de girasoles. Ellas ayudaron a una pequeña oruga perdida a encontrar la "
            "hoja ancha donde dormía su familia. Desde esa noche, el jardín brilló cada vez "
            "que alguien necesitaba ayuda."
        ),
        "orden": 3,
        "preguntas": [
            {
                "enunciado": "¿En qué momento del día encendieron sus luces las luciérnagas?",
                "opciones": [
                    "Al caer la tarde",
                    "Al mediodía",
                    "Muy temprano en la mañana",
                ],
                "respuesta_correcta": "Al caer la tarde",
            },
            {
                "enunciado": "¿Cuántas luciérnagas iluminaron el jardín?",
                "opciones": ["Tres", "Cinco", "Siete"],
                "respuesta_correcta": "Tres",
            },
            {
                "enunciado": "¿De qué color eran las luces de las luciérnagas?",
                "opciones": ["Amarillas", "Azules", "Moradas", "Verdes"],
                "respuesta_correcta": "Amarillas",
            },
            {
                "enunciado": "¿A quién ayudaron las luciérnagas en el jardín de girasoles?",
                "opciones": [
                    "A una pequeña oruga perdida",
                    "A un grillo músico",
                    "A una abeja dormilona",
                ],
                "respuesta_correcta": "A una pequeña oruga perdida",
            },
            {
                "enunciado": "¿Qué enseñanza deja este cuento?",
                "opciones": [
                    "Ayudar a los demás ilumina el camino",
                    "Es mejor dormir todo el día",
                    "Los girasoles crecen sin agua",
                ],
                "respuesta_correcta": "Ayudar a los demás ilumina el camino",
            },
        ],
    },
]


def cargar_datos_iniciales(sesion: Session) -> None:
    """Inserta clase, niños ficticios y actividades de Lectura si la base está vacía."""
    if sesion.exec(select(Clase)).first() is not None:
        return

    clase = Clase(nombre="Lectura Primaria 3A", codigo="LEC301")
    sesion.add(clase)
    sesion.commit()
    sesion.refresh(clase)

    ninos = [
        Nino(alias="Colibrí Veloz", avatar="colibri", clase_id=clase.id),
        Nino(alias="Búho Lector", avatar="buho", clase_id=clase.id),
        Nino(alias="Tortuga Sabia", avatar="tortuga", clase_id=clase.id),
    ]
    for nino in ninos:
        sesion.add(nino)

    for datos_act in ACTIVIDADES_INICIALES:
        actividad = Actividad(
            titulo=datos_act["titulo"],
            descripcion=datos_act["descripcion"],
            orden=datos_act["orden"],
        )
        sesion.add(actividad)
        sesion.flush()

        for datos_preg in datos_act["preguntas"]:
            pregunta = Pregunta(
                enunciado=datos_preg["enunciado"],
                opciones=datos_preg["opciones"],
                respuesta_correcta=datos_preg["respuesta_correcta"],
                actividad_id=actividad.id,
            )
            sesion.add(pregunta)

    sesion.commit()


def cargar_docente_inicial(sesion: Session) -> None:
    """Crea el usuario docente inicial desde DOCENTE_CONTRASENA si no existe ninguno."""
    contrasena = os.getenv("DOCENTE_CONTRASENA")
    if not contrasena:
        return
    if sesion.exec(select(Docente)).first() is not None:
        return
    crear_docente(sesion, "docente", contrasena)
