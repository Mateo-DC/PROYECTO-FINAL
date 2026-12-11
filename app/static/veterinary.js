const vet$ = (id) => document.getElementById(id);
const vetEsc = (v) =>
  String(v ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const money = (v) =>
  "S/ " +
  Number(v || 0).toLocaleString("es-PE", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
async function vetFetch(url, options = {}) {
  const r = await fetch(url, options);
  const d = await r.json();
  if (!r.ok) throw new Error(d.detail || "No se pudo procesar la solicitud");
  return d;
}
function vetStatus(msg, type = "") {
  vet$("vetStatus").className = "status " + type;
  vet$("vetStatus").textContent = msg;
}
function drawBars(target, items, labelKey, valueKey, formatter) {
  const max = Math.max(1, ...items.map((x) => Number(x[valueKey] || 0)));
  vet$(target).innerHTML = items.length
    ? items
        .map(
          (x) =>
            `<div class="bar-row"><span>${vetEsc(x[labelKey])}</span><div class="bar-track"><div class="bar-fill" style="width:${Math.max(0, (Number(x[valueKey] || 0) / max) * 100)}%"></div></div><span class="bar-value">${vetEsc(formatter(x[valueKey]))}</span></div>`,
        )
        .join("")
    : '<p class="empty-note">No hay datos para graficar.</p>';
}
function renderRecords(data) {
  const records = data.records || [];
  vet$("recordCount").textContent = `${records.length} registros`;
  vet$("recordRows").innerHTML = records.length
    ? records
        .slice(0, 100)
        .map(
          (r) =>
            `<tr><td>${vetEsc(r.fecha)}</td><td>${vetEsc(r.mascota)}</td><td>${vetEsc(r.especie)}</td><td>${vetEsc(r.servicio)}</td><td>${vetEsc(r.cliente)}</td><td>${money(r.importe)}</td></tr>`,
        )
        .join("")
    : '<tr><td colspan="6">No hay registros válidos.</td></tr>';
  const species = [...new Set(records.map((r) => r.especie))].sort(),
    services = [...new Set(records.map((r) => r.servicio))].sort();
  vet$("querySpecies").innerHTML =
    '<option value="">Todas</option>' +
    species.map((x) => `<option>${vetEsc(x)}</option>`).join("");
  vet$("queryService").innerHTML =
    '<option value="">Todos</option>' +
    services.map((x) => `<option>${vetEsc(x)}</option>`).join("");
  const c = data.cleaning || {};
  vet$("etapas").innerHTML =
    (c.etapas || [])
      .map(
        (e) =>
          `<details><summary>${vetEsc(e.nombre)} · ${e.cantidad} filas · ${vetEsc(e.codigo)}</summary><pre>${vetEsc(JSON.stringify(e.ejemplo, null, 2))}</pre></details>`,
      )
      .join("") + `<p>Total con reduce: ${money(c.total_reduce)}</p>`;
  vet$("cleanReport").innerHTML =
    [
      ["Filas recibidas", c.input_rows ?? records.length],
      ["Registros válidos", c.valid_rows ?? records.length],
      ["Filas descartadas", c.discarded_rows ?? 0],
    ]
      .map(
        ([label, value]) =>
          `<div class="clean-item"><strong>${vetEsc(value)}</strong><span>${label}</span></div>`,
      )
      .join("") +
    `<div class="clean-item"><strong>5 pasos</strong><span>${vetEsc((c.pipeline || ["normalizar", "limpiar", "validar", "deduplicar"]).join(" · "))}</span></div>`;
}
async function loadData(url, options) {
  const d = await vetFetch(url, options);
  renderRecords(d);
  vetStatus(
    `Datos listos: ${d.count} registros válidos. Limpieza funcional completada.`,
    "success",
  );
  await loadAnalytics();
  return d;
}
async function loadAnalytics() {
  const d = await vetFetch("/api/veterinary/analytics");
  vet$("ejemploDatos").textContent =
    "NumPy: " +
    JSON.stringify(d.ejemplo_numpy) +
    "\nPandas: " +
    JSON.stringify(d.ejemplo_pandas, null, 2);
  const metrics = [
    ["Atenciones", d.total_attentions],
    ["Ingresos", money(d.revenue)],
    ["Ticket promedio", money(d.average_ticket)],
    ["Ticket mediano", money(d.median_ticket)],
    ["Ticket máximo", money(d.max_ticket)],
    ["Ticket mínimo", money(d.min_ticket)],
    ["Desviación estándar", money(d.desviacion)],
  ];
  vet$("metrics").innerHTML = metrics
    .map(
      ([l, v]) =>
        `<div class="metric"><small>${l.toUpperCase()}</small><strong>${vetEsc(v)}</strong></div>`,
    )
    .join("");
  drawBars("serviceChart", d.service_stats, "servicio", "revenue", money);
  drawBars(
    "speciesChart",
    d.species_stats,
    "especie",
    "attentions",
    (v) => `${v} atenciones`,
  );
  vet$("monthlyRows").innerHTML = d.monthly_stats.length
    ? d.monthly_stats
        .map(
          (r) =>
            `<tr><td>${vetEsc(r.mes)}</td><td>${r.attentions}</td><td>${money(r.revenue)}</td></tr>`,
        )
        .join("")
    : '<tr><td colspan="3">Sin datos.</td></tr>';
}
vet$("loadSample").addEventListener("click", async () => {
  try {
    await loadData("/api/veterinary/sample", { method: "POST" });
    vet$("queryResults").textContent =
      "Ejemplo cargado. Ya puedes realizar consultas.";
  } catch (e) {
    vetStatus(e.message, "error");
  }
});
vet$("uploadVet").addEventListener("click", async () => {
  const f = vet$("vetFile").files[0];
  if (!f) {
    vetStatus("Selecciona un archivo CSV o Excel primero.", "error");
    return;
  }
  const form = new FormData();
  form.append("file", f);
  try {
    await loadData("/api/veterinary/upload", { method: "POST", body: form });
    vet$("queryResults").textContent =
      "Archivo procesado. Ejecuta una consulta lógica.";
  } catch (e) {
    vetStatus(e.message, "error");
  }
});
let consultaActiva;
vet$("detener").onclick = () => consultaActiva?.abort();
vet$("runVetQuery").onclick = async () => {
  consultaActiva?.abort();
  const control = new AbortController();
  consultaActiva = control;
  const arbol = vet$("arbol");
  arbol.replaceChildren();
  const ramas = new Map();
  let total = 0;
  const p = new URLSearchParams({
    species: vet$("querySpecies").value,
    service: vet$("queryService").value,
  });
  if (vet$("queryMin").value) p.set("min_amount", vet$("queryMin").value);
  const resultados = vet$("queryResults");
  resultados.textContent = "Resolviendo…";
  try {
    const r = await fetch("/api/veterinary/trace?" + p, {
      signal: control.signal,
    });
    if (!r.ok) throw Error("Consulta inválida");
    const reader = r.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      buffer += decoder.decode(value, { stream: !done });
      const lineas = buffer.split("\n");
      buffer = lineas.pop();
      for (const linea of lineas) {
        if (!linea) continue;
        if (control.signal.aborted) return;
        const paso = JSON.parse(linea);
        const nodo = document.createElement("div");
        nodo.className = "nodo " + (paso.exito === false ? "fallo" : paso.tipo);
        nodo.textContent = paso.mensaje;
        if (paso.tipo === "hecho") {
          const rama = document.createElement("div");
          rama.className = "rama";
          arbol.append(rama);
          ramas.set(paso.rama, rama);
          nodo.textContent += " | " + JSON.stringify(paso.sustitucion);
        }
        (ramas.get(paso.rama) || arbol).append(nodo);
        if (paso.tipo === "respuesta") {
          total++;
          const chip = document.createElement("span");
          chip.className = "answer-chip";
          chip.textContent =
            paso.respuesta.mascota +
            " · " +
            paso.respuesta.servicio +
            " · " +
            money(paso.respuesta.importe);
          if (total === 1) resultados.replaceChildren();
          resultados.append(chip);
        }
        if (paso.tipo === "fin") {
          const resumen = document.createElement("p");
          resumen.textContent = total + " respuestas";
          resultados.prepend(resumen);
        }
        await new Promise((resolve) =>
          setTimeout(resolve, Number(vet$("velocidad").value)),
        );
      }
      if (done) break;
    }
  } catch (e) {
    if (consultaActiva === control)
      resultados.textContent =
        e.name === "AbortError" ? "Consulta detenida" : e.message;
  }
};
(async () => {
  try {
    const d = await vetFetch("/api/veterinary/records");
    if (d.count) renderRecords(d);
  } catch (e) {
    console.warn(e);
  }
})();
vet$("comparar").onclick = async () => {
  const destino = vet$("comparacion");
  destino.textContent = "Calculando…";
  const p = new URLSearchParams({
    species: vet$("querySpecies").value,
    service: vet$("queryService").value,
  });
  if (vet$("queryMin").value) p.set("min_amount", vet$("queryMin").value);
  try {
    const datos = await vetFetch("/api/veterinary/compare?" + p);
    destino.innerHTML = Object.entries(datos)
      .map(
        ([nombre, r]) =>
          `<article><h3>${vetEsc(nombre)}</h3><p>${r.cantidad} atenciones · ${money(r.total)} · Promedio ${money(r.promedio)}</p><details><summary>Proyección y agrupación por servicio</summary><pre>${vetEsc(JSON.stringify(r.por_servicio, null, 2))}</pre></details><details><summary>Registros seleccionados</summary><pre>${vetEsc(JSON.stringify(r.registros.slice(0, 100), null, 2))}</pre></details></article>`,
      )
      .join("");
  } catch (e) {
    destino.textContent = e.message;
  }
};
