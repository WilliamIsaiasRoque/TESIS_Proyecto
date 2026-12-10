# ══════════════════════════════════════════════════════════════
# analyzer/sei_classifier.py
# CAMBIOS v2:
#   - Mantiene clasificar() para CC clásica (rangos SEI 1-10/11-20/21-40/41+)
#   - Agrega clasificar_cce() para CCE (mismos rangos que la CC)
#   - Cada método ahora tiene clasificacion_cc Y clasificacion_cce
# ══════════════════════════════════════════════════════════════


def clasificar(cc: float) -> dict:
    """
    Clasificación CC clásica — rangos SEI originales.
    1-10: Sin riesgo | 11-20: Moderado | 21-40: Alto | 41+: Inmanejable
    """
    if cc <= 10:
        return {
            "nivel": "Baja", "riesgo": "Sin riesgo",
            "color": "verde", "descripcion": "Código simple y fácil de mantener"
        }
    elif cc <= 20:
        return {
            "nivel": "Moderada", "riesgo": "Riesgo moderado",
            "color": "amarillo", "descripcion": "Complejidad aceptable, requiere atención"
        }
    elif cc <= 40:
        return {
            "nivel": "Alta", "riesgo": "Alto riesgo",
            "color": "rojo", "descripcion": "Refactorización recomendada"
        }
    else:
        return {
            "nivel": "Muy alta", "riesgo": "Inmanejable",
            "color": "negro", "descripcion": "Riesgo crítico — rediseño obligatorio"
        }


def clasificar_cce(cce: float) -> dict:
    """
    Clasificación CCE — usa los mismos cortes que la CC.
    Hasta 10: Baja | hasta 20: Moderada | hasta 40: Alta | más de 40: Muy alta
    Así las penalizaciones pueden mantener o subir el nivel, nunca bajarlo.
    """
    if cce <= 10:
        return {
            "nivel": "Baja", "riesgo": "Sin riesgo",
            "color": "verde",
            "descripcion": "Módulo simple, bajo acoplamiento cognitivo"
        }
    elif cce <= 20:
        return {
            "nivel": "Moderada", "riesgo": "Riesgo moderado",
            "color": "amarillo",
            "descripcion": "Complejidad cognitiva aceptable, requiere atención"
        }
    elif cce <= 40:
        return {
            "nivel": "Alta", "riesgo": "Alto riesgo",
            "color": "rojo",
            "descripcion": "Difícil de mantener — refactorización recomendada"
        }
    else:
        return {
            "nivel": "Muy alta", "riesgo": "Inmanejable",
            "color": "negro",
            "descripcion": "Riesgo crítico — rediseño obligatorio"
        }


def clasificar_metodo(metodo: dict) -> dict:
    """Agrega clasificacion_cc y clasificacion_cce al método."""
    metodo["clasificacion"]     = clasificar(metodo.get("cc", 1))
    metodo["clasificacion_cce"] = clasificar_cce(metodo.get("cce", metodo.get("cc", 1)))
    return metodo


def clasificar_archivo(resultado: dict) -> dict:
    """Clasifica métodos y el archivo completo por CC y CCE."""
    for m in resultado.get("metodos", []):
        clasificar_metodo(m)
    resultado["clasificacion"]     = clasificar(resultado.get("cc_promedio", 0))
    resultado["clasificacion_cce"] = clasificar_cce(resultado.get("cce_promedio", 0))
    return resultado


def clasificar_sistema(resumen: dict) -> dict:
    """Clasifica el sistema completo por CC y CCE."""
    resumen["clasificacion"]     = clasificar(resumen.get("cc_promedio", 0))
    resumen["clasificacion_cce"] = clasificar_cce(resumen.get("cce_promedio", 0))
    return resumen
