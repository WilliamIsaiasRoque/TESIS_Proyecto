// ══════════════════════════════════════════════════════════════
// frontend/js/app.js
// Lógica de la interfaz: selección de archivos, llamada al backend
// vía fetch, y renderizado de resultados.
// ══════════════════════════════════════════════════════════════

// URL del backend. Si el backend corre en otro host/puerto,
// cambiar esta constante (por ejemplo si usas Docker con nombres
// de servicio, o si despliegas en un dominio real).
const API_URL = `http://${window.location.hostname}:8000`;

// ── Referencias a elementos del DOM ───────────────────────────
const inputZip        = document.getElementById("input-zip");
const inputArchivos   = document.getElementById("input-archivos");
const btnZip          = document.getElementById("btn-zip");
const btnArchivos     = document.getElementById("btn-archivos");
const nombreZip       = document.getElementById("nombre-zip");
const nombreArchivos  = document.getElementById("nombre-archivos");
const btnProcesar     = document.getElementById("btn-procesar");
const barraProgreso   = document.getElementById("barra-progreso");
const divResultados   = document.getElementById("resultados");
const divConclusion   = document.getElementById("conclusion");

let archivoZipSeleccionado    = null;
let archivosIndividuales      = [];

// ── Selección de ZIP ───────────────────────────────────────────
btnZip.addEventListener("click", () => inputZip.click());

inputZip.addEventListener("change", () => {
    if (inputZip.files.length > 0) {
        archivoZipSeleccionado = inputZip.files[0];
        archivosIndividuales = [];
        inputArchivos.value = "";
        nombreArchivos.textContent = "Ningún archivo seleccionado";
        nombreArchivos.classList.remove("activo");

        nombreZip.textContent = "✓ " + archivoZipSeleccionado.name;
        nombreZip.classList.add("activo");
    }
});

// ── Selección de archivos individuales ────────────────────────
btnArchivos.addEventListener("click", () => inputArchivos.click());

inputArchivos.addEventListener("change", () => {
    if (inputArchivos.files.length > 0) {
        archivosIndividuales = Array.from(inputArchivos.files);
        archivoZipSeleccionado = null;
        inputZip.value = "";
        nombreZip.textContent = "Ningún archivo seleccionado";
        nombreZip.classList.remove("activo");

        const nombres = archivosIndividuales.map(f => f.name).join(", ");
        const nombresTruncados = nombres.length > 70
            ? nombres.substring(0, 67) + "..."
            : nombres;
        nombreArchivos.textContent = "✓ " + nombresTruncados;
        nombreArchivos.classList.add("activo");
    }
});

// ── Procesar ───────────────────────────────────────────────────
btnProcesar.addEventListener("click", async () => {
    if (!archivoZipSeleccionado && archivosIndividuales.length === 0) {
        alert("Selecciona un archivo ZIP o archivos individuales antes de procesar.");
        return;
    }

    // Estado de carga
    btnProcesar.disabled = true;
    btnProcesar.textContent = "Procesando...";
    barraProgreso.classList.remove("oculto");
    limpiarResultados();

    try {
        let resultado;
        if (archivoZipSeleccionado) {
            resultado = await enviarZip(archivoZipSeleccionado);
        } else {
            resultado = await enviarArchivos(archivosIndividuales);
        }
        mostrarResultados(resultado);
    } catch (error) {
        mostrarError("Error al conectar con el backend: " + error.message +
            "\n\nVerifica que el servidor esté corriendo en " + API_URL);
    } finally {
        btnProcesar.disabled = false;
        btnProcesar.textContent = "▶ PROCESAR";
        barraProgreso.classList.add("oculto");
    }
});

// ── Comunicación con el backend ───────────────────────────────
async function enviarZip(archivo) {
    const formData = new FormData();
    formData.append("archivo", archivo);

    const respuesta = await fetch(`${API_URL}/api/analizar/zip`, {
        method: "POST",
        body: formData
    });

    if (!respuesta.ok) {
        throw new Error(`Servidor respondió con estado ${respuesta.status}`);
    }
    return await respuesta.json();
}

async function enviarArchivos(archivos) {
    const formData = new FormData();
    archivos.forEach(archivo => formData.append("archivos", archivo));

    const respuesta = await fetch(`${API_URL}/api/analizar/archivos`, {
        method: "POST",
        body: formData
    });

    if (!respuesta.ok) {
        throw new Error(`Servidor respondió con estado ${respuesta.status}`);
    }
    return await respuesta.json();
}

// ── Renderizado de resultados ─────────────────────────────────
function limpiarResultados() {
    divResultados.innerHTML = "";
    divConclusion.textContent = "Procesa un proyecto para ver la conclusión.";
    divConclusion.style.color = "#777777";
}

function mostrarError(mensaje) {
    divResultados.innerHTML =
        `<span class="riesgo-rojo">[!] ${escaparHtml(mensaje)}</span>`;
}

function escaparHtml(texto) {
    const div = document.createElement("div");
    div.textContent = texto;
    return div.innerHTML;
}

function colorClase(color) {
    const mapa = {
        verde: "riesgo-verde",
        amarillo: "riesgo-amarillo",
        rojo: "riesgo-rojo",
        negro: "riesgo-negro"
    };
    return mapa[color] || "riesgo-verde";
}

function mostrarResultados(resultado) {
    let html = "";

    // Errores
    if (resultado.errores && resultado.errores.length > 0) {
        resultado.errores.forEach(err => {
            html += `<span class="riesgo-rojo">[!] ${escaparHtml(err)}</span>\n`;
        });
    }

    if (!resultado.archivos || resultado.archivos.length === 0) {
        html += `<span class="riesgo-rojo">No se encontraron archivos de código soportados.</span>\n`;
        divResultados.innerHTML = html;
        return;
    }

    // ── Por cada archivo ───────────────────────────────────────
    resultado.archivos.forEach(arch => {
        const nombre = arch.nombre.split("/").pop().split("\\").pop();
        const res    = arch.resultado;
        const clasCc  = res.clasificacion || {};
        const clasCce = res.clasificacion_cce || {};
        const colCc   = colorClase(clasCc.color);

        const sep = "═".repeat(64);
        html += `<span class="linea-separador">\n${sep}\n</span>`;
        html += `<span class="linea-titulo">${escaparHtml(nombre)}</span>`;
        html += `<span class="${colCc}">  —  CC: ${clasCc.nivel || ""}  |  </span>`;
        html += `<span class="linea-cce">CCE: ${clasCce.nivel || ""}</span>\n`;
        html += `<span class="linea-separador">${sep}\n</span>`;

        if (!res.metodos || res.metodos.length === 0) {
            html += `<span class="linea-operacion">  (No se detectaron métodos en este archivo)</span>\n`;
            return;
        }

        html += `<span class="linea-subtitulo">  MÓDULOS DETECTADOS:</span>\n`;

        res.metodos.forEach(m => {
            const cCc  = m.clasificacion || {};
            const cCce = m.clasificacion_cce || {};
            const colM = colorClase(cCc.color);
            const controlesStr = (m.controles && m.controles.length > 0)
                ? m.controles.join(", ") : "ninguna";

            const nombreM = `  • ${m.nombre}()`.padEnd(38);
            html += `<span class="${colM}">${escaparHtml(nombreM)}CC=${m.cc} ${(cCc.nivel||"").padEnd(10)}</span>`;
            html += `<span class="linea-cce">CCE=${m.cce !== undefined ? m.cce : m.cc} ${cCce.nivel || ""}</span>\n`;

            html += `<span class="linea-operacion">    Controles: [${escaparHtml(controlesStr)}]  →  ${m.controles.length} + 1 = ${m.cc}</span>\n`;

            if (m.desglose_cce) {
                html += `<span class="linea-operacion">    CCE = CC_base + P_anid + P_long + P_param + P_recur\n`;
                html += `        = ${escaparHtml(m.desglose_cce)}</span>\n`;
            }
        });

        // Resumen del archivo
        html += `\n<span class="linea-subtitulo">  RESUMEN DEL ARCHIVO:</span>\n`;
        html += `<span class="linea-operacion">  Módulos detectados  : ${res.total_metodos}</span>\n`;
        html += `<span class="linea-operacion">  CC  por módulo      : ${escaparHtml(res.operacion_suma || "")}</span>\n`;
        html += `<span class="linea-operacion">  CC  Promedio        : ${escaparHtml(res.operacion_prom || "")}</span>\n`;
        html += `<span class="linea-operacion">  CCE por módulo      : ${escaparHtml(res.op_cce_suma || "—")}</span>\n`;
        html += `<span class="linea-operacion">  CCE Promedio        : ${escaparHtml(res.op_cce_prom || "—")}</span>\n`;
        html += `<span class="${colCc}">  Riesgo CC           : ${clasCc.nivel || ""} — ${clasCc.riesgo || ""}</span>\n`;
        html += `<span class="linea-cce">  Riesgo CCE          : ${clasCce.nivel || ""} — ${clasCce.riesgo || ""}</span>\n`;
    });

    // ── Conclusión del sistema ─────────────────────────────────
    const sistema = resultado.sistema || {};
    if (Object.keys(sistema).length > 0) {
        const cCc  = sistema.clasificacion || {};
        const cCce = sistema.clasificacion_cce || {};

        const sep2 = "═".repeat(64);
        html += `<span class="linea-separador">\n${sep2}\n</span>`;
        html += `<span class="linea-titulo">  CONCLUSIÓN FINAL DEL SISTEMA</span>\n`;
        html += `<span class="linea-separador">${sep2}\n</span>`;
        html += `<span class="linea-operacion">  Archivos analizados  : ${sistema.total_archivos || ""}</span>\n`;
        html += `<span class="linea-operacion">  Módulos auditados    : ${sistema.total_metodos || ""}</span>\n`;
        html += `<span class="linea-operacion">  CC  Total sistema    : ${escaparHtml(sistema.operacion_suma || "")}</span>\n`;
        html += `<span class="linea-operacion">  CC  Promedio sistema : ${escaparHtml(sistema.operacion_prom || "")}</span>\n`;
        html += `<span class="linea-operacion">  CCE Total sistema    : ${escaparHtml(sistema.op_cce_suma || "")}</span>\n`;
        html += `<span class="linea-operacion">  CCE Promedio sistema : ${escaparHtml(sistema.op_cce_prom || "")}</span>\n`;

        const colorLabel = {
            verde: "#2E7D32", amarillo: "#F57F17",
            rojo: "#C62828", negro: "#4A148C"
        }[cCce.color] || "#2E7D32";

        divConclusion.innerHTML =
            `CC:  ${(cCc.nivel || "").toUpperCase()} — ${cCc.descripcion || ""}\n` +
            `CCE: ${(cCce.nivel || "").toUpperCase()} — ${cCce.descripcion || ""}\n` +
            `     CC Prom: ${(sistema.cc_promedio || 0).toFixed(2)}  |  ` +
            `CCE Prom: ${(sistema.cce_promedio || 0).toFixed(2)}  |  ` +
            `Módulos: ${sistema.total_metodos || ""}`;
        divConclusion.style.color = colorLabel;
    }

    divResultados.innerHTML = html;
}
