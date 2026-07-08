# ══════════════════════════════════════════════════════════════
# analyzer/cce_calculator.py
# VERSIÓN DEFINITIVA — 5 componentes (P_variables ELIMINADO)
#
# CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
#
# Referencias:
#   CC base       → Gill-Kemerer (1991)
#   Anidamiento   → Campbell/SonarSource (2017)
#   Longitud      → Structural Simplicity arxiv (2025)
#   Parámetros    → Chidamber & Kemerer (1994)
#   Recursividad  → Campbell/SonarSource (2017)
#
# NOTA: La categoría "Variables locales" fue retirada de la
# versión definitiva por no ser implementable de forma confiable
# y consistente en todos los lenguajes soportados (en particular
# Python, donde no existe declaración explícita de tipos y una
# asignación "x = 0" no puede distinguirse léxicamente de una
# reasignación sin análisis de scope). Se documenta como
# limitación conocida y trabajo futuro.
# ══════════════════════════════════════════════════════════════


def _penalizacion_anidamiento(nivel_max: int) -> float:
    """
    nivel 0-1: sin penalización (cuerpo directo del método)
    nivel 2:   +0.5 por estructura
    nivel 3:   +1.0 por estructura
    nivel 4+:  +1.5 por estructura (crece 0.5 por nivel extra)
    """
    if nivel_max <= 1:
        return 0.0
    elif nivel_max == 2:
        return 0.5
    elif nivel_max == 3:
        return 1.0
    else:
        return 1.5 + (nivel_max - 4) * 0.5


def _penalizacion_longitud(lineas: int) -> float:
    """Structural Simplicity (2025) — longitud del método."""
    if lineas <= 20:
        return 0.0
    elif lineas <= 50:
        return 1.0
    elif lineas <= 100:
        return 2.0
    else:
        return 3.0


def _penalizacion_parametros(num_params: int) -> float:
    """Chidamber & Kemerer (1994) — número de parámetros."""
    if num_params <= 2:
        return 0.0
    elif num_params <= 4:
        return 0.5
    elif num_params <= 7:
        return 1.0
    else:
        return 2.0


def _penalizacion_recursividad(es_recursivo: bool, casos_base: int) -> float:
    """Campbell/SonarSource (2017) — recursividad como meta-bucle."""
    if not es_recursivo:
        return 0.0
    if casos_base <= 1:
        return 1.0
    else:
        return 2.0


def calcular_cce_metodo(metodo: dict) -> dict:
    """
    Calcula CCE de un método con 5 componentes (sin variables locales).
    Agrega los campos correspondientes al dict del método.
    """
    cc_base   = metodo.get("cc", 1)
    nivel     = metodo.get("nivel_max_anidamiento", 0)
    lineas    = metodo.get("lineas_efectivas", 0)
    params    = metodo.get("num_parametros", 0)
    recursivo = metodo.get("es_recursivo", False)
    casos_b   = metodo.get("casos_base_recursion", 0)

    p_anid   = _penalizacion_anidamiento(nivel)
    p_long   = _penalizacion_longitud(lineas)
    p_params = _penalizacion_parametros(params)
    p_recur  = _penalizacion_recursividad(recursivo, casos_b)

    cce = round(cc_base + p_anid + p_long + p_params + p_recur, 1)

    desglose = (
        f"{cc_base} + {p_anid} + {p_long} + {p_params} + {p_recur} = {cce}"
    )

    metodo["cce"]            = cce
    metodo["cc_base"]        = cc_base
    metodo["p_anidamiento"]  = p_anid
    metodo["p_longitud"]     = p_long
    metodo["p_parametros"]   = p_params
    metodo["p_recursividad"] = p_recur
    metodo["desglose_cce"]   = desglose

    return metodo


def calcular_cce_archivo(resultado: dict) -> dict:
    """Agrega CCE a cada método y calcula el total/promedio del archivo."""
    metodos = resultado.get("metodos", [])
    if not metodos:
        resultado["cce_total"]    = 0.0
        resultado["cce_promedio"] = 0.0
        resultado["op_cce_suma"]  = "—"
        resultado["op_cce_prom"]  = "—"
        return resultado

    for m in metodos:
        calcular_cce_metodo(m)

    cce_total    = round(sum(m["cce"] for m in metodos), 1)
    cce_promedio = round(cce_total / len(metodos), 2)
    op_suma      = " + ".join(str(m["cce"]) for m in metodos) + f" = {cce_total}"
    op_prom      = f"{cce_total} / {len(metodos)} = {cce_promedio:.2f}"

    resultado["cce_total"]    = cce_total
    resultado["cce_promedio"] = cce_promedio
    resultado["op_cce_suma"]  = op_suma
    resultado["op_cce_prom"]  = op_prom

    return resultado


def calcular_cce_sistema(resultados_archivos: list) -> dict:
    """Calcula CCE global del sistema completo."""
    total_metodos = sum(r["resultado"]["total_metodos"] for r in resultados_archivos)
    cce_total     = round(sum(r["resultado"].get("cce_total", 0) for r in resultados_archivos), 1)

    if total_metodos == 0:
        return {"cce_total": 0.0, "cce_promedio": 0.0,
                "op_cce_suma": "—", "op_cce_prom": "—"}

    cce_promedio = round(cce_total / total_metodos, 2)
    op_suma = " + ".join(
        str(r["resultado"].get("cce_total", 0)) for r in resultados_archivos
    ) + f" = {cce_total}"
    op_prom = f"{cce_total} / {total_metodos} = {cce_promedio:.2f}"

    return {
        "cce_total":    cce_total,
        "cce_promedio": cce_promedio,
        "op_cce_suma":  op_suma,
        "op_cce_prom":  op_prom,
    }
