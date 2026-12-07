# ══════════════════════════════════════════════════════════════
# analyzer/cc_calculator.py
# Aplica CC = instrucciones de control + 1 (Gill-Kemerer).
# Sin cambios respecto a v1 — la CCE está en cce_calculator.py
# ══════════════════════════════════════════════════════════════


def calcular_cc_metodo(metodo: dict) -> int:
    return len(metodo["controles"]) + metodo.get("logicos", 0) + 1


def calcular_cc_archivo(metodos: list) -> dict:
    if not metodos:
        return {
            "metodos": [], "cc_total": 0, "cc_promedio": 0.0,
            "operacion_suma": "—", "operacion_prom": "—", "total_metodos": 0,
        }
    for m in metodos:
        m["cc"] = calcular_cc_metodo(m)

    cc_total    = sum(m["cc"] for m in metodos)
    cc_promedio = round(cc_total / len(metodos), 2)
    op_suma     = " + ".join(str(m["cc"]) for m in metodos) + f" = {cc_total}"
    op_prom     = f"{cc_total} / {len(metodos)} = {cc_promedio:.2f}"

    return {
        "metodos":        metodos,
        "cc_total":       cc_total,
        "cc_promedio":    cc_promedio,
        "operacion_suma": op_suma,
        "operacion_prom": op_prom,
        "total_metodos":  len(metodos),
    }


def calcular_cc_sistema(resultados_archivos: list) -> dict:
    total_archivos = len(resultados_archivos)
    total_metodos  = sum(r["resultado"]["total_metodos"] for r in resultados_archivos)
    cc_total       = sum(r["resultado"]["cc_total"]      for r in resultados_archivos)

    if total_metodos == 0:
        return {
            "total_archivos": total_archivos, "total_metodos": 0,
            "cc_total": 0, "cc_promedio": 0.0,
            "operacion_suma": "—", "operacion_prom": "—",
        }

    cc_promedio = round(cc_total / total_metodos, 2)
    op_suma     = " + ".join(str(r["resultado"]["cc_total"]) for r in resultados_archivos) + f" = {cc_total}"
    op_prom     = f"{cc_total} / {total_metodos} = {cc_promedio:.2f}"

    return {
        "total_archivos":  total_archivos,
        "total_metodos":   total_metodos,
        "cc_total":        cc_total,
        "cc_promedio":     cc_promedio,
        "operacion_suma":  op_suma,
        "operacion_prom":  op_prom,
    }
