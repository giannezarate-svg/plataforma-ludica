# Contrato de la mecánica: Niveles

Las reglas, con sus valores, están en la sección Regla de la mecánica de specs/respuestas-cliente.md. Este contrato fija los nombres que usan la prueba tests/aceptacion/test_mecanica_niveles.py y el resto del código.

## Modelos nuevos

Ninguno. Los niveles se calculan a partir de los intentos.

## Funciones de app/servicios/mecanica.py

- `niveles_abiertos(sesion, nino_id) -> list[int]`: lista, en orden, de los valores de `orden` de las actividades abiertas para el niño. La actividad con el menor `orden` está siempre abierta. Cada actividad cuyo mejor intento del niño tenga 80 % o más abre la siguiente. Un nivel abierto no se vuelve a cerrar, porque se usa el mejor intento.
- `al_registrar_intento(sesion, nino_id) -> None`: no hace nada.
- `progreso(sesion, nino_id) -> dict`: devuelve `{"niveles_abiertos": [1, 2]}`.

## Endpoint

GET /api/progreso responde 200 con el resultado de `progreso` para el niño de la sesión, o 401 sin sesión.

## Pantallas

- /juego muestra todas las actividades. Las abiertas son enlaces; las cerradas se muestran sin enlace, con el texto «Nivel cerrado».
- /juego/{id} de un nivel cerrado redirige a /juego con el código 303.
- Al terminar una actividad, la pantalla indica si se abrió el nivel siguiente.
