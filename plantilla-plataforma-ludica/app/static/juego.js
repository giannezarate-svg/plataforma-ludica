// Controla la pantalla interactiva de preguntas sin almacenar respuestas en el cliente.

(function () {
  const zona = document.getElementById("zona-juego");
  if (!zona) return;

  const actividadId = Number(zona.dataset.actividadId);
  const elProgreso = document.getElementById("estado-progreso");
  const elEnunciado = document.getElementById("enunciado-pregunta");
  const elOpciones = document.getElementById("opciones-pregunta");
  const elRetro = document.getElementById("retroalimentacion");
  const btnSiguiente = document.getElementById("boton-siguiente");
  const elResumen = document.getElementById("resumen-final");

  let preguntas = [];
  let indice = 0;
  let aciertos = 0;
  let nivelesAntes = [];
  const inicioMs = Date.now();

  async function iniciar() {
    const [resp, respProgreso] = await Promise.all([
      fetch(`/api/actividades/${actividadId}/jugar`),
      fetch("/api/progreso"),
    ]);
    if (!resp.ok) {
      elProgreso.textContent = "No se pudo cargar la actividad.";
      return;
    }
    if (respProgreso.ok) {
      const prog = await respProgreso.json();
      nivelesAntes = prog.niveles_abiertos || [];
    }
    const datos = await resp.json();
    preguntas = datos.preguntas || [];
    mostrarPregunta();
  }

  function mostrarPregunta() {
    if (indice >= preguntas.length) {
      finalizarActividad();
      return;
    }
    const pregunta = preguntas[indice];
    elProgreso.textContent = `Pregunta ${indice + 1} de ${preguntas.length}`;
    elEnunciado.textContent = pregunta.enunciado;
    elOpciones.innerHTML = "";
    elRetro.hidden = true;
    elRetro.className = "";
    elRetro.textContent = "";
    btnSiguiente.hidden = true;

    for (const opcion of pregunta.opciones) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "boton";
      btn.textContent = opcion;
      btn.addEventListener("click", () => enviarRespuesta(pregunta.id, opcion));
      elOpciones.appendChild(btn);
    }
  }

  async function enviarRespuesta(preguntaId, respuesta) {
    const botones = elOpciones.querySelectorAll("button");
    botones.forEach((b) => {
      b.disabled = true;
    });

    const resp = await fetch(`/api/actividades/${actividadId}/respuestas`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pregunta_id: preguntaId, respuesta }),
    });
    if (!resp.ok) {
      elRetro.hidden = false;
      elRetro.className = "alerta alerta-error";
      elRetro.textContent = "Ocurrió un error al comprobar tu respuesta.";
      return;
    }
    const resultado = await resp.json();
    elRetro.hidden = false;
    if (resultado.correcta) {
      aciertos += 1;
      elRetro.className = "alerta alerta-exito";
      elRetro.textContent = "¡Muy bien!";
    } else {
      elRetro.className = "alerta alerta-error";
      elRetro.textContent = `La respuesta correcta era: ${resultado.respuesta_correcta}`;
    }
    btnSiguiente.textContent =
      indice + 1 < preguntas.length ? "Siguiente pregunta" : "Finalizar lectura";
    btnSiguiente.hidden = false;
  }

  btnSiguiente.addEventListener("click", () => {
    indice += 1;
    mostrarPregunta();
  });

  async function finalizarActividad() {
    elProgreso.textContent = "¡Actividad completada!";
    elEnunciado.textContent = "";
    elOpciones.innerHTML = "";
    elRetro.hidden = true;
    btnSiguiente.hidden = true;

    const duracionSegundos = Math.max(1, Math.round((Date.now() - inicioMs) / 1000));
    const resp = await fetch("/api/intentos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        actividad_id: actividadId,
        aciertos,
        total: preguntas.length,
        duracion_segundos: duracionSegundos,
      }),
    });

    elResumen.hidden = false;
    if (resp.ok) {
      const intento = await resp.json();
      let mensajeNivel = "";
      const respProgDespues = await fetch("/api/progreso");
      if (respProgDespues.ok) {
        const progDespues = await respProgDespues.json();
        const nivelesDespues = progDespues.niveles_abiertos || [];
        const nuevos = nivelesDespues.filter((n) => !nivelesAntes.includes(n));
        if (nuevos.length > 0) {
          mensajeNivel = `<p class="alerta alerta-exito">¡Excelente! Se abrió el Nivel ${nuevos[0]}.</p>`;
        } else if (intento.porcentaje < 80) {
          mensajeNivel = `<p class="actividad-meta">Obtén al menos 80 % para abrir el siguiente nivel.</p>`;
        }
      }
      elResumen.innerHTML = `
        <p class="alerta alerta-exito">
          Lograste <strong>${intento.aciertos}</strong> de <strong>${intento.total}</strong> aciertos (${intento.porcentaje}%).
        </p>
        ${mensajeNivel}
        <a class="boton boton-principal" href="/juego">Volver a mis niveles</a>
      `;
    } else {
      elResumen.innerHTML = `
        <p class="alerta alerta-error">No se pudo guardar el intento.</p>
        <a class="boton" href="/juego">Volver a mis niveles</a>
      `;
    }
  }

  iniciar();
})();
