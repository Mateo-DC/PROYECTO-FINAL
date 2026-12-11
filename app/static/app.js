const $ = (id) => document.getElementById(id);
const escapeHtml = (value) =>
  String(value).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
async function getJson(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}
function showError(target, error) {
  $(target).innerHTML =
    `<p>Ocurrió un error: ${escapeHtml(error.message)}. Revisa que las dependencias estén instaladas.</p>`;
}
document.querySelectorAll(".tab").forEach((button) =>
  button.addEventListener("click", () => {
    document
      .querySelectorAll(".tab")
      .forEach((b) => b.classList.toggle("active", b === button));
    document
      .querySelectorAll(".panel")
      .forEach((p) =>
        p.classList.toggle("active", p.id === button.dataset.panel),
      );
  }),
);
$("runFunctional").addEventListener("click", async () => {
  try {
    const data = await getJson("/api/functional", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: $("sampleText").value }),
    });
    $("functionalResult").classList.remove("empty");
    $("functionalResult").innerHTML =
      `<div class="data-grid"><div class="metric"><small>PALABRAS</small><strong>${data.word_count}</strong></div><div class="metric"><small>ÚNICAS</small><strong>${data.unique_words}</strong></div><div class="metric"><small>CARACTERES</small><strong>${data.characters_in_words}</strong></div></div><p><b>Tokens</b></p><p>${data.tokens.map((w) => `<span class="answer">${escapeHtml(w)}</span>`).join("")}</p><p><b>Palabras ≥ 5 caracteres</b></p><p>${data.long_words.map((w) => `<span class="answer">${escapeHtml(w)}</span>`).join("") || "Ninguna"}</p><p><b>Frecuencia</b></p><pre>${escapeHtml(JSON.stringify(data.word_frequency, null, 2))}</pre><p><b>Lambda a mayúsculas</b></p><pre>${escapeHtml(data.lambda_example.join(" · "))}</pre><p><b>Pipeline compuesto</b></p><pre>${escapeHtml(data.pipeline_result.join(" → "))}</pre>`;
  } catch (e) {
    showError("functionalResult", e);
  }
});
$("runTranslation").addEventListener("click", async () => {
  try {
    const data = await getJson("/api/translation", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ source: $("sourceCode").value }),
    });
    $("translationResult").innerHTML =
      data.phases
        .map(
          (p, i) =>
            `<article class="phase"><span class="step">FASE 0${i + 1}</span><h4>${escapeHtml(p.name)}</h4><p>${escapeHtml(p.detail)}</p></article>`,
        )
        .join("") +
      `<div class="phase"><h4>Recuperación de errores</h4><p>${escapeHtml(data.errors.join(" ") || data.recovery)}</p></div>`;
  } catch (e) {
    showError("translationResult", e);
  }
});
(async () => {
  try {
    const data = await getJson("/api/languages");
    $("languageTable").innerHTML =
      `<table><thead><tr><th>LENGUAJE</th><th>PARADIGMA</th><th>USOS FRECUENTES</th></tr></thead><tbody>${data.map((row) => `<tr><td>${escapeHtml(row.name)}</td><td>${escapeHtml(row.paradigms)}</td><td>${escapeHtml(row.typical)}</td></tr>`).join("")}</tbody></table>`;
  } catch (e) {
    $("languageTable").textContent = "No se pudo cargar la tabla.";
  }
})();
$("runLogic").addEventListener("click", async () => {
  try {
    const d = await getJson("/api/logic");
    const blocks = [
      ["Cursos de Ana", d.query_courses_ana],
      ["Estudiantes de Python", d.query_python_students],
      ["Docente de Python", d.query_professors],
      ["Elegibles para Datos", d.query_eligible_data],
      ["Lista relacional", d.list_demo.answers],
    ];
    $("logicResult").classList.remove("empty");
    $("logicResult").innerHTML =
      blocks
        .map(
          ([title, answers]) =>
            `<article class="logic-result"><h4>${escapeHtml(title)}</h4>${answers.map((a) => `<span class="answer">${escapeHtml(a)}</span>`).join("") || '<span class="answer">Sin respuestas</span>'}</article>`,
        )
        .join("") +
      `<article class="logic-result"><h4>Unificación</h4><p>${escapeHtml(d.unification.goal)}</p><pre>${escapeHtml(d.unification.substitution)}</pre></article><article class="logic-result"><h4>Control de ejecución</h4><p>${escapeHtml(d.execution_control)}</p></article><article class="logic-result"><h4>Conceptos</h4><p>${escapeHtml(d.constants_terms_predicates)}</p></article>`;
  } catch (e) {
    showError("logicResult", e);
  }
});
$("runData").addEventListener("click", async () => {
  try {
    const d = await getJson("/api/data");
    $("dataResult").classList.remove("empty");
    $("dataResult").innerHTML =
      `<div class="data-grid"><div class="metric"><small>PROMEDIO GENERAL</small><strong>${d.numpy.overall_mean}</strong></div><div class="metric"><small>NOTA MÁXIMA</small><strong>${d.numpy.max_score}</strong></div><div class="metric"><small>APROBADOS</small><strong>${d.pandas.approved_count}</strong></div></div><div class="table-wrap"><table><thead><tr><th>ESTUDIANTE</th><th>ESPECIALIDAD</th><th>PROMEDIO</th><th>ESTADO</th></tr></thead><tbody>${d.records.map((r) => `<tr><td>${escapeHtml(r.name)}</td><td>${escapeHtml(r.specialty)}</td><td>${r.average}</td><td>${escapeHtml(r.status)}</td></tr>`).join("")}</tbody></table></div><div class="card-title"><h3>Calificaciones (NumPy)</h3></div><pre>${escapeHtml(JSON.stringify(d.numpy.matrix, null, 2))}</pre><div class="card-title"><h3>Estadística descriptiva (pandas)</h3></div><pre>${escapeHtml(JSON.stringify(d.pandas.descriptive_statistics, null, 2))}</pre><p class="hint">${escapeHtml(d.control_flow)}</p>`;
  } catch (e) {
    showError("dataResult", e);
  }
});
