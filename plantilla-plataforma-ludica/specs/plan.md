# Plan técnico

## Arquitectura

Capas: rutas, servicios, modelos y plantillas.

- `app/rutas/`: reciben las peticiones HTTP, validan los esquemas de entrada y delegan en los servicios.
- `app/servicios/`: implementan las reglas de negocio y las operaciones sobre la base de datos.
- `app/modelos/`: definen las tablas SQLModel del dominio.
- `app/db.py`: administra el motor SQLAlchemy/SQLModel, `crear_tablas()` y la dependencia `obtener_sesion()`.

## Modelo de datos

```mermaid
erDiagram
    CLASE ||--o{ NINO : tiene
    ACTIVIDAD ||--o{ PREGUNTA : contiene
    NINO ||--o{ INTENTO : realiza
    ACTIVIDAD ||--o{ INTENTO : recibe

    CLASE {
        int id PK
        str nombre
        str codigo
    }

    NINO {
        int id PK
        str alias
        str avatar
        int clase_id FK
    }

    ACTIVIDAD {
        int id PK
        str titulo
        str descripcion
        int orden
    }

    PREGUNTA {
        int id PK
        str enunciado
        json opciones
        str respuesta_correcta
        int actividad_id FK
    }

    INTENTO {
        int id PK
        int nino_id FK
        int actividad_id FK
        int aciertos
        int total
        int duracion_segundos
        datetime fecha
    }
```

## Contrato de API

| Método | Ruta | Descripción | Respuesta |
| --- | --- | --- | --- |
| GET | /salud | Estado del servicio | 200 |
| GET | /api/proyecto | Datos de identificación del proyecto | 200 |
| GET | /api/actividades | Lista las actividades ordenadas con sus preguntas | 200 |
| POST | /api/actividades | Crea una actividad y sus preguntas | 201 / 422 |
| GET | /api/actividades/{id} | Consulta una actividad por identificador | 200 / 404 |
| PUT | /api/actividades/{id} | Actualiza una actividad y reemplaza sus preguntas | 200 / 404 / 422 |
| DELETE | /api/actividades/{id} | Elimina una actividad y sus preguntas | 204 / 404 |

## Decisiones

Cada decisión importante se registra como ADR en `specs/adr/`.
