// Interfaz web de RadioTriaje-AI (JavaScript sin frameworks).

const ETIQUETA = { CRITICO: "🔴 Crítico", URGENTE: "🟠 Urgente", NORMAL: "🟢 Normal" };
const $ = (id) => document.getElementById(id);

function escapar(texto) {
  const div = document.createElement("div");
  div.textContent = texto ?? "";
  return div.innerHTML;
}

function porcentaje(p) {
  return `${(p * 100).toFixed(1)} %`;
}

function fecha(iso) {
  return iso ? new Date(iso).toLocaleString("es-ES") : "–";
}

async function api(url, opciones = {}) {
  const resp = await fetch(url, opciones);
  if (!resp.ok) {
    let detalle = `Error ${resp.status}`;
    try {
      const cuerpo = await resp.json();
      detalle = typeof cuerpo.detail === "string" ? cuerpo.detail : detalle;
    } catch (_) { /* respuesta sin JSON */ }
    throw new Error(detalle);
  }
  return resp.json();
}

function mostrarMensaje(texto) {
  const caja = $("mensaje");
  caja.textContent = texto;
  caja.hidden = !texto;
}

async function comprobarModelo() {
  const estado = $("estado-modelo");
  try {
    const salud = await api("/api/health");
    if (salud.modelo_cargado) {
      estado.textContent = `Modelo activo: ${salud.modelo_version}`;
      estado.className = "estado ok";
    } else {
      estado.textContent = "Modelo no cargado";
      estado.className = "estado error";
    }
  } catch (e) {
    estado.textContent = "Servidor no disponible";
    estado.className = "estado error";
  }
}

function pintarResultado(e) {
  $("resultado").className = "";
  $("resultado").innerHTML = `
    <p><span class="semaforo ${e.prioridad}">${ETIQUETA[e.prioridad]}</span></p>
    <p>${escapar(e.descripcion || "")}</p>
    <p><strong>Probabilidad de neumonía:</strong> ${porcentaje(e.prob_neumonia)}</p>
    <div class="barra" role="img" aria-label="Probabilidad ${porcentaje(e.prob_neumonia)}">
      <span style="width:${(e.prob_neumonia * 100).toFixed(1)}%"></span>
    </div>
    <div class="imagenes">
      <figure><img src="/media/${e.imagen_path}" alt="Radiografía analizada">
        <figcaption>Radiografía · ${escapar(e.paciente_ref)}</figcaption></figure>
      <figure><img src="/media/${e.heatmap_path}" alt="Mapa de calor Grad-CAM: zonas que más influyen en la predicción">
        <figcaption>Grad-CAM: en rojo, las zonas que más pesan en la decisión</figcaption></figure>
    </div>
    <p><small>Modelo ${escapar(e.modelo_version)} · ${e.tiempo_ms} ms</small></p>
    ${e.revisado
      ? `<p class="revision"><strong>Revisión:</strong> hallazgo ${e.hallazgo_confirmado ? "confirmado" : "descartado"}${e.comentario ? ` · ${escapar(e.comentario)}` : ""}</p>`
      : ""}
    <div class="acciones">
      <a class="boton secundario" href="/api/estudios/${e.id}/informe" download>Descargar preinforme PDF</a>
      ${e.revisado ? "" : `
      <button type="button" onclick="revisar('${e.id}', true)">Confirmar hallazgo</button>
      <button type="button" class="secundario" onclick="revisar('${e.id}', false)">Descartar hallazgo</button>`}
      <button type="button" class="peligro" onclick="borrar('${e.id}', '${escapar(e.paciente_ref)}')">Borrar estudio</button>
    </div>`;
}

async function cargarCola() {
  const solo = $("solo-pendientes").checked;
  const estudios = await api(`/api/estudios?solo_pendientes=${solo}`);
  $("cola").innerHTML = estudios.length
    ? estudios.map((e) => `
      <tr>
        <td><span class="semaforo ${e.prioridad}">${ETIQUETA[e.prioridad]}</span></td>
        <td>${escapar(e.paciente_ref)}</td>
        <td>${porcentaje(e.prob_neumonia)}</td>
        <td>${fecha(e.fecha_subida)}</td>
        <td>${e.revisado ? (e.hallazgo_confirmado ? "Revisado: confirmado" : "Revisado: descartado") : "Pendiente"}</td>
        <td><button type="button" class="secundario" onclick="verEstudio('${e.id}')">Ver</button></td>
      </tr>`).join("")
    : `<tr><td colspan="6" class="vacio">No hay estudios.</td></tr>`;
}

async function cargarKpis() {
  const s = await api("/api/estadisticas");
  $("kpi-total").textContent = s.total_estudios;
  $("kpi-critico").textContent = s.por_prioridad.CRITICO;
  $("kpi-urgente").textContent = s.por_prioridad.URGENTE;
  $("kpi-normal").textContent = s.por_prioridad.NORMAL;
  $("kpi-pendientes").textContent = s.pendientes;
  $("kpi-tiempo").textContent = s.tiempo_medio_ms ?? "–";
  $("kpi-p95").textContent = s.tiempo_p95_ms ?? "–";
  $("kpi-concordancia").textContent = s.concordancia_medico_modelo == null ? "–" : porcentaje(s.concordancia_medico_modelo);
  const alerta = $("alerta-concordancia");
  alerta.hidden = !s.alerta_concordancia;
  alerta.textContent = s.alerta_concordancia
    ? `⚠️ La concordancia médico-modelo (${porcentaje(s.concordancia_medico_modelo)}) está por debajo del mínimo del ${porcentaje(s.concordancia_minima)}. Conviene revisar el modelo.`
    : "";
}

async function refrescar() {
  try {
    await Promise.all([cargarCola(), cargarKpis()]);
  } catch (e) {
    mostrarMensaje(`No se pudo actualizar: ${e.message}`);
  }
}

async function verEstudio(id) {
  try {
    pintarResultado(await api(`/api/estudios/${id}`));
    $("titulo-resultado").scrollIntoView({ behavior: "smooth" });
  } catch (e) {
    mostrarMensaje(e.message);
  }
}

async function revisar(id, confirmado) {
  const comentario = prompt(confirmado ? "Comentario (opcional):" : "Motivo del descarte (opcional):") ?? "";
  try {
    await api(`/api/estudios/${id}/revision`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ hallazgo_confirmado: confirmado, comentario }),
    });
    mostrarMensaje("");
    await Promise.all([refrescar(), verEstudio(id)]);
  } catch (e) {
    mostrarMensaje(e.message);
  }
}

async function borrar(id, ref) {
  if (!confirm(`¿Borrar el estudio ${ref}? Se eliminan sus datos y sus imágenes. No se puede deshacer.`)) return;
  try {
    await api(`/api/estudios/${id}`, { method: "DELETE" });
    $("resultado").className = "vacio";
    $("resultado").textContent = "Estudio borrado.";
    mostrarMensaje("");
    await refrescar();
  } catch (e) {
    mostrarMensaje(e.message);
  }
}

$("form-subida").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const boton = $("btn-analizar");
  mostrarMensaje("");
  boton.disabled = true;
  boton.textContent = "Analizando…";
  try {
    const datos = new FormData(ev.target);
    pintarResultado(await api("/api/estudios", { method: "POST", body: datos }));
    ev.target.reset();
    await refrescar();
  } catch (e) {
    mostrarMensaje(e.message);
  } finally {
    boton.disabled = false;
    boton.textContent = "Analizar";
  }
});

$("solo-pendientes").addEventListener("change", refrescar);

comprobarModelo();
refrescar();
