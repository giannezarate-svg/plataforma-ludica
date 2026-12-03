# Plataforma lúdica de Lectura (v1.0.0)

## Descripción

Aplicación web educativa orientada al curso de **Lectura** con la mecánica de **Niveles**. Está diseñada para niños de primaria (6 a 10 años) que practican comprensión lectora mediante cuentos cortos y preguntas de selección múltiple, y para docentes que administran las actividades y consultan el progreso del grupo. El acceso de los niños se realiza sin correo electrónico ni contraseña, mientras que el docente se autentica con usuario y contraseña protegida mediante hash PBKDF2-SHA256.

## Funcionalidades

- **H1. Gestión de actividades del docente:** creación, consulta, actualización y eliminación de actividades y preguntas en `/api/actividades`, con escritura restringida al docente autenticado.
- **H2. Carga inicial automática:** inserción idempotente al arrancar la aplicación de una clase (`LEC301`), tres niños con alias ficticios y tres cuentos cortos de Lectura con cinco preguntas cada uno.
- **H3. Entrada del niño:** ingreso mediante código de clase de seis caracteres, selección de alias y elección entre seis avatares SVG con sesión firmada.
- **H4. Pantalla de juego:** presentación del cuento y las preguntas una a una, verificación inmediata de respuestas en el servidor y registro de intentos con fecha en hora de Colombia.
- **H5. Regla de la mecánica (Niveles):** desbloqueo progresivo del siguiente nivel al alcanzar al menos 80 % de aciertos en el nivel anterior, manteniendo abiertos los niveles ya superados.
- **H6. Reporte de progreso del docente:** consulta de intentos totales, actividades completadas sin repetir y tiempo acumulado de juego en minutos, con filtro por alias.

## Requisitos

- Python 3.11 o superior.
- Git y acceso a una terminal de comandos (PowerShell en Windows).
- Navegador web moderno.

## Ejecución local

Cree y active el entorno virtual en PowerShell, e instale las dependencias de desarrollo:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
```

Defina las variables de entorno requeridas antes de iniciar el servidor (reemplace los valores entre corchetes por una clave secreta y una contraseña de prueba):

```powershell
$env:SECRET_KEY = "[clave secreta aleatoria]"
$env:DOCENTE_CONTRASENA = "[contraseña del docente]"
```

Inicie el servidor de desarrollo y abra `http://127.0.0.1:8000` en el navegador:

```powershell
uvicorn app.main:app --reload
```

## Pruebas

Para ejecutar la suite completa de pruebas automatizadas y verificar el estilo de código con Ruff:

```powershell
python -m pytest -v
ruff check .
```

## Despliegue

El proyecto está configurado para desplegarse en Render mediante el archivo `render.yaml`, el cual instala `requirements.txt`, inicia `uvicorn` y genera automáticamente la variable `SECRET_KEY`. Antes de desplegar cambios relacionados con el acceso docente, se debe definir la variable de entorno `DOCENTE_CONTRASENA` en la pestaña *Environment* del servicio en Render. El repositorio incluye además el flujo de integración continua en `.github/workflows/ci.yml` para validar `ruff check .`, `pytest -v` y el arranque del endpoint `/salud`.

## Dirección pública

Aplicación desplegada en Render: [https://plataforma-ludica-jy26.onrender.com](https://plataforma-ludica-jy26.onrender.com)

## Limitaciones conocidas

- En el plan gratuito de Render, la base de datos SQLite reside en un disco temporal que se borra en cada despliegue y cuando el servicio se reactiva tras una suspensión por inactividad; como consecuencia, los intentos registrados se pierden y tanto el contenido inicial como el usuario docente se crean nuevamente al iniciar.
- En esta versión MVP, el endpoint `GET /api/actividades` es público y expone el campo `respuesta_correcta` para facilitar la gestión y verificación de contenido.
- El número de aciertos de un intento es enviado por el navegador al finalizar la actividad y el servidor valida únicamente que los valores sean consistentes (`0 <= aciertos <= total`).
