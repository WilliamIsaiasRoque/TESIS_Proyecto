// ══════════════════════════════════════════════════════════════
// frontend/js/detalle.js
// Muestra el detalle completo de un análisis guardado en la BD.
// Recibe el id del proyecto por querystring: detalle.html?id=1
// ══════════════════════════════════════════════════════════════

const API_URL = `http://${window.location.hostname}:8000`;

const tituloProyecto = document.getElementById("titulo-proyecto");
const metaProyecto   = document.getElementById("meta-proyecto");
const divDetalle     = document.getElementById("detalle");

// ── Utilidades ────────────────────────────────────────────────
function escaparHtml(texto) {
    const div = document.createElement("div");
    div.textContent = texto;
    return div.innerHTML;
}

function formatearFecha(iso) {
    if (!iso) return "—";
    const f = new Date(iso);
    if (isNaN(f)) return "—";
    const dd = String(f.getDate()).padStart(2, "0");
    const mm = String(f.getMonth() + 1).padStart(2, "0");
    const aa = f.getFullYear();
    const hh = String(f.getHours()).padStart(2, "0");
    const mi = String(f.getMinutes()).padStart(2, "0");
    return `${dd}/${mm}/${aa} ${hh}:${mi}`;
}

// Mapea el nivel de riesgo a la clase de color existente del sistema
function claseNivel(nivel) {
    const mapa = {
        "Baja": "riesgo-verde",
        "Moderada": "riesgo-amarillo",
        "Alta": "riesgo-rojo",
        "Muy alta": "riesgo-negro"
    };
    return mapa[nivel] || "riesgo-verde";
}

// ── Carga del detalle ─────────────────────────────────────────
async function cargarDetalle() {
    const params = new URLSearchParams(window.location.search);
    const id = params.get("id");

    if (!id) {
        tituloProyecto.textContent = "Proyecto no especificado";
        divDetalle.innerHTML =
            `<span class="riesgo-rojo">[!] No se indicó el ID del proyecto. ` +
            `Vuelve al historial y selecciona un análisis.</span>`;
        return;
    }

    try {
        const respuesta = await fetch(`${API_URL}/api/proyectos/${id}`);
        if (respuesta.status === 404) {
            tituloProyecto.textContent = "Proyecto no encontrado";
            divDetalle.innerHTML =
                `<span class="riesgo-rojo">[!] No existe un proyecto con ID ${escaparHtml(id)}.</span>`;
            return;
        }
        if (!respuesta.ok) {
            throw new Error(`Servidor respondió con estado ${respuesta.status}`);
        }
        const proyecto = await respuesta.json();
        mostrarDetalle(proyecto);
    } catch (error) {
        tituloProyecto.textContent = "Error al cargar";
        divDetalle.innerHTML =
            `<span class="riesgo-rojo">[!] Error al conectar con el backend: ` +
            `${escaparHtml(error.message)}<br>` +
            `Verifica que el servidor esté corriendo en ${API_URL}</span>`;
    }
}

function mostrarDetalle(p) {
    // ── Encabezado ────────────────────────────────────────────
    tituloProyecto.textContent = p.nombre || "Proyecto sin nombre";

    const totalMetodos = (p.archivos || [])
        .reduce((acc, a) => acc + (a.metodos ? a.metodos.length : 0), 0);

    metaProyecto.innerHTML = `
        <div><strong>ID del proyecto:</strong> ${p.id_proyecto}</div>
        <div><strong>Fecha de análisis:</strong> ${formatearFecha(p.fecha_analisis)}</div>
        <div><strong>Ruta:</strong> ${escaparHtml(p.path || "—")}</div>
        <div><strong>Archivos analizados:</strong> ${(p.archivos || []).length}</div>
        <div><strong>Métodos auditados:</strong> ${totalMetodos}</div>
    `;

    // ── Detalle por archivo ───────────────────────────────────
    if (!p.archivos || p.archivos.length === 0) {
        divDetalle.innerHTML =
            `<span class="placeholder">Este análisis no registró archivos.</span>`;
        return;
    }

    let html = "";
    const sep = "═".repeat(64);

    p.archivos.forEach(arch => {
        html += `<span class="linea-separador">\n${sep}\n</span>`;
        html += `<span class="linea-titulo">${escaparHtml(arch.nombre || "—")}</span>`;
        html += `<span class="linea-operacion">  —  Lenguaje: ${escaparHtml(arch.lenguaje || "—")}</span>\n`;

        // La ruta solo se muestra si aporta información (el archivo está en subcarpetas)
        if (arch.path && arch.path !== arch.nombre) {
            html += `<span class="linea-operacion">  Ruta: ${escaparHtml(arch.path)}</span>\n`;
        }

        html += `<span class="linea-separador">${sep}\n</span>`;

        if (!arch.metodos || arch.metodos.length === 0) {
            html += `<span class="linea-operacion">  (No se registraron métodos en este archivo)</span>\n`;
            return;
        }

        html += `<span class="linea-subtitulo">  MÓDULOS REGISTRADOS:</span>\n`;

        arch.metodos.forEach(m => {
            const colM = claseNivel(m.nivel_cc);
            const nombreM = `  • ${m.nombre_metodo}()`.padEnd(38);
            const nivelCc = (m.nivel_cc || "").padEnd(10);

            html += `<span class="${colM}">${escaparHtml(nombreM)}CC=${m.cc} ${escaparHtml(nivelCc)}</span>`;
            html += `<span class="linea-cce">CCE=${m.cce} ${escaparHtml(m.nivel_cce || "")}</span>\n`;

            if (m.linea_inicio !== null && m.linea_inicio !== undefined) {
                html += `<span class="linea-operacion">    Línea de inicio: ${m.linea_inicio}</span>\n`;
            }

            html += `<span class="linea-operacion">    CCE = CC_base + P_anid + P_long + P_param + P_recur\n`;
            html += `        = ${m.cc} + ${m.p_anidamiento} + ${m.p_longitud} + ` +
                    `${m.p_parametros} + ${m.p_recursividad} = ${m.cce}</span>\n`;
        });
    });

    divDetalle.innerHTML = html;
}

// ── Evento inicial ────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", cargarDetalle);
