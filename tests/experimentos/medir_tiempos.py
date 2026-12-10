"""Mide el tiempo que tarda el sistema en analizar cada caso de prueba.

Uso:  python medir_tiempos.py
Mide solo la funcion auditar() del backend: no incluye subida del archivo,
red, navegador ni base de datos. Imprime el resultado y lo guarda en
tiempos_sistema.txt (dentro de 03_resultados_del_sistema si esa carpeta existe,
y si no, junto a este script).

Funciona en dos disposiciones de carpetas:
  - repositorio:  <repo>/backend  y  <repo>/tests/experimentos/medir_tiempos.py
  - carpeta de trabajo:  cc_auditor_web/backend  y  experimentos/medir_tiempos.py
"""
import os
import platform
import statistics
import sys
import time
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))

# El backend se busca en las dos disposiciones posibles
CANDIDATOS_BACKEND = [
    os.path.join(AQUI, "..", "..", "backend"),
    os.path.join(AQUI, "..", "cc_auditor_web", "backend"),
]
for ruta in CANDIDATOS_BACKEND:
    if os.path.isfile(os.path.join(ruta, "core", "auditor.py")):
        sys.path.insert(0, os.path.abspath(ruta))
        break
else:
    sys.exit("No encuentro la carpeta backend del sistema. Busque en: " + ", ".join(CANDIDATOS_BACKEND))
from core.auditor import auditar  # noqa: E402

REPETICIONES = 10
CASOS = ["caso1_baja.cpp", "caso2_media.py", "caso3_alta.java", "caso4_muy_alta.js"]

# El ZIP integral puede estar junto al script o en 03_prueba_integral
ZIP_INTEGRAL = next(
    (r for r in (os.path.join(AQUI, "proyecto_integral.zip"),
                 os.path.join(AQUI, "03_prueba_integral", "proyecto_integral.zip"))
     if os.path.isfile(r)),
    None,
)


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
if ZIP_INTEGRAL:
    r = medir(ZIP_INTEGRAL)
    lineas.append("%-24s %10.2f %10.2f %10.2f %10.2f" % (("proyecto_integral.zip",) + r))
else:
    lineas.append("proyecto_integral.zip no encontrado: se omite")

texto = "\n".join(lineas)
print(texto)
carpeta_salida = os.path.join(AQUI, "03_resultados_del_sistema")
if not os.path.isdir(carpeta_salida):
    carpeta_salida = AQUI
with open(os.path.join(carpeta_salida, "tiempos_sistema.txt"), "w", encoding="utf-8") as f:
    f.write(texto + "\n")
