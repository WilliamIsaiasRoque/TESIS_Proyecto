// ══════════════════════════════════════════════════════════════
// frontend/js/historial.js
// Lista los proyectos analizados guardados en la base de datos.
// Permite abrir el detalle de cada uno y eliminarlos del historial.
// ══════════════════════════════════════════════════════════════

const API_URL = `http://${window.location.hostname}:8000`;

const estadoCarga     = document.getElementById("estado-carga");
const tablaHistorial  = document.getElementById("tabla-historial");
const cuerpoHistorial = document.getElementById("cuerpo-historial");
const btnRefrescar    = document.getElementById("btn-refrescar");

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

// ── Carga del historial ───────────────────────────────────────
async function cargarHistorial() {
    estadoCarga.textContent = "Cargando historial...";
    estadoCarga.className = "placeholder";
    estadoCarga.classList.remove("oculto");
    tablaHistorial.classList.add("oculto");

    try {
        const respuesta = await fetch(`${API_URL}/api/proyectos`);
        if (!respuesta.ok) {
            throw new Error(`Servidor respondió con estado ${respuesta.status}`);
        }
        const proyectos = await respuesta.json();
        mostrarHistorial(proyectos);
    } catch (error) {
        estadoCarga.innerHTML =
            `<span class="riesgo-rojo">[!] Error al conectar con el backend: ` +
            `${escaparHtml(error.message)}<br>` +
            `Verifica que el servidor esté corriendo en ${API_URL}</span>`;
        estadoCarga.className = "";
    }
}

function mostrarHistorial(proyectos) {
    if (!proyectos || proyectos.length === 0) {
        estadoCarga.textContent =
            "No hay análisis registrados todavía. Analiza un proyecto para verlo aquí.";
        estadoCarga.className = "placeholder";
        return;
    }

    cuerpoHistorial.innerHTML = "";

    proyectos.forEach(p => {
        const fila = document.createElement("tr");
        fila.innerHTML = `
            <td class="celda-id">${p.id_proyecto}</td>
            <td class="celda-nombre">${escaparHtml(p.nombre || "—")}</td>
            <td>${formatearFecha(p.fecha_analisis)}</td>
            <td class="celda-centro">${p.total_archivos ?? 0}</td>
            <td class="celda-acciones">
                <a href="detalle.html?id=${p.id_proyecto}" class="boton-tabla">Ver detalle</a>
                <button class="boton-tabla boton-eliminar"
                        data-id="${p.id_proyecto}"
                        data-nombre="${escaparHtml(p.nombre || "")}">Eliminar</button>
            </td>
        `;
        cuerpoHistorial.appendChild(fila);
    });

    // Listeners de eliminación
    document.querySelectorAll(".boton-eliminar").forEach(btn => {
        btn.addEventListener("click", () => {
            eliminarProyecto(btn.dataset.id, btn.dataset.nombre);
        });
    });

    estadoCarga.classList.add("oculto");
    tablaHistorial.classList.remove("oculto");
}

// ── Eliminación con confirmación ──────────────────────────────
async function eliminarProyecto(id, nombre) {
    const confirmado = confirm(
        `¿Eliminar el análisis del proyecto "${nombre}" (ID ${id})?\n\n` +
        `Se eliminarán también todos sus archivos y registros de complejidad ` +
        `asociados (borrado en cascada).\n\nEsta acción no se puede deshacer.`
    );
    if (!confirmado) return;

    try {
        const respuesta = await fetch(`${API_URL}/api/proyectos/${id}`, {
            method: "DELETE"
        });
        if (!respuesta.ok) {
            throw new Error(`Servidor respondió con estado ${respuesta.status}`);
        }
        await cargarHistorial();
    } catch (error) {
        alert("Error al eliminar el proyecto: " + error.message);
    }
}

// ── Eventos ───────────────────────────────────────────────────
btnRefrescar.addEventListener("click", cargarHistorial);
document.addEventListener("DOMContentLoaded", cargarHistorial);
