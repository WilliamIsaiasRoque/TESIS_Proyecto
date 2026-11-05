"""Mide el tiempo que tarda el sistema en analizar cada caso de prueba.

Uso:  python medir_tiempos.py
Mide solo la funcion auditar() del backend: no incluye subida del archivo,
red, navegador ni base de datos. Guarda el resultado en
03_resultados_del_sistema/tiempos_sistema.txt
"""
import os
import platform
import statistics
import sys
import time
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "cc_auditor_web", "backend"))
from core.auditor import auditar  # noqa: E402

REPETICIONES = 10
CASOS = ["caso1_baja.cpp", "caso2_media.py", "caso3_alta.java", "caso4_muy_alta.js"]


def medir(ruta):
    auditar(ruta)  # calentamiento: la primera llamada incluye imports y cachés
    tiempos = []
    for _ in range(REPETICIONES):
        t0 = time.perf_counter()
        auditar(ruta)
        tiempos.append((time.perf_counter() - t0) * 1000)
    return statistics.mean(tiempos), statistics.median(tiempos), min(tiempos), max(tiempos)


lineas = [
    "Fecha: %s | Python %s | %s | repeticiones por archivo: %d"
    % (date.today().isoformat(), platform.python_version(), platform.platform(), REPETICIONES),
    "%-24s %10s %10s %10s %10s" % ("archivo", "media(ms)", "mediana", "minimo", "maximo"),
]
for caso in CASOS:
    r = medir(os.path.join(AQUI, "01_codigo_para_el_sistema", caso))
    lineas.append("%-24s %10.2f %10.2f %10.2f %10.2f" % ((caso,) + r))
r = medir(os.path.join(AQUI, "proyecto_integral.zip"))
lineas.append("%-24s %10.2f %10.2f %10.2f %10.2f" % (("proyecto_integral.zip",) + r))

texto = "\n".join(lineas)
print(texto)
with open(os.path.join(AQUI, "03_resultados_del_sistema", "tiempos_sistema.txt"), "w", encoding="utf-8") as f:
    f.write(texto + "\n")
