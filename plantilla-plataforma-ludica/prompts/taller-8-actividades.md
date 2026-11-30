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
