# ══════════════════════════════════════════════════════════════
# core/auditor.py
# CAMBIOS v2:
#   - Llama a cce_calculator después de cc_calculator
#   - El resultado incluye cc Y cce para cada método y archivo
#   - El resumen del sistema incluye ambas métricas
# ══════════════════════════════════════════════════════════════

from utils.file_walker       import procesar_entrada
from utils.language_detector import detectar_lenguaje
from core                    import lexer_clike, lexer_python
from core.method_detector    import detectar_metodos
from analyzer.cc_calculator  import calcular_cc_archivo, calcular_cc_sistema
from analyzer.cce_calculator import calcular_cce_archivo, calcular_cce_sistema
from analyzer.sei_classifier import clasificar_archivo, clasificar_sistema


def auditar(ruta: str) -> dict:
    """
    Pipeline completo de auditoría CC + CCE.

    Fórmula vigente (5 componentes):
        CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad

    Nota: la versión preliminar de la métrica contemplaba un sexto componente
    (P_variables), descartado por no ser distinguible de una reasignación
    mediante análisis léxico. El desglose refleja siempre 5 términos.

    Retorna dict con:
    {
        "archivos": [
            {
                "nombre":    "Biblioteca.java",
                "lenguaje":  "java",
                "resultado": {
                    "metodos": [
                        {
                            "nombre":           "agregarLibro",
                            "cc":               3,
                            "cce":              4.5,
                            "desglose_cce":     "3 + 1.0 + 0 + 0.5 + 0 = 4.5",
                            "p_anidamiento":    1.0,
                            "p_longitud":       0,
                            "p_parametros":     0.5,
                            "p_recursividad":   0,
                            "clasificacion":    {"nivel":"Baja","color":"verde"},
                            "clasificacion_cce":{"nivel":"Baja","color":"verde"},
                            ...
                        }
                    ],
                    "cc_total":       17,
                    "cc_promedio":    2.83,
                    "cce_total":      22.5,
                    "cce_promedio":   3.75,
                    "clasificacion":     {...},
                    "clasificacion_cce": {...},
                }
            }
        ],
        "sistema": {
            "cc_total":    59,
            "cc_promedio": 2.57,
            "cce_total":   74.0,
            "cce_promedio":3.22,
            "clasificacion":     {...},
            "clasificacion_cce": {...},
        },
        "errores": []
    }
    """
    resultados_archivos = []
    errores             = []

    # Paso 1: descubrir archivos
    try:
        archivos = procesar_entrada(ruta)
    except (FileNotFoundError, ValueError) as e:
        return {"archivos": [], "sistema": {}, "errores": [str(e)]}

    if not archivos:
        return {
            "archivos": [],
            "sistema":  {},
            "errores":  ["No se encontraron archivos soportados."]
        }

    # Paso 2: procesar cada archivo
    for ruta_archivo, nombre_mostrar, contenido in archivos:
        try:
            lenguaje, tipo_lexer = detectar_lenguaje(nombre_mostrar)
            if lenguaje is None:
                continue

            # Tokenizar
            if tipo_lexer == "python":
                tokens = lexer_python.tokenizar(contenido, lenguaje)
            else:
                tokens = lexer_clike.tokenizar(contenido, lenguaje)

            # Detectar métodos (ahora con datos extra para CCE)
            metodos = detectar_metodos(tokens, tipo_lexer)

            # Calcular CC clásica
            resultado = calcular_cc_archivo(metodos)

            # Calcular CCE (penalizaciones adicionales)
            resultado = calcular_cce_archivo(resultado)

            # Clasificar por CC y CCE
            resultado = clasificar_archivo(resultado)

            resultados_archivos.append({
                "nombre":    nombre_mostrar,
                "lenguaje":  lenguaje,
                "resultado": resultado
            })

        except Exception as e:
            errores.append(f"{nombre_mostrar}: {str(e)}")
            continue

    # Paso 3: resumen del sistema
    resumen_cc  = calcular_cc_sistema(resultados_archivos)
    resumen_cce = calcular_cce_sistema(resultados_archivos)

    # Combinamos ambos resúmenes
    resumen_sistema = {**resumen_cc, **resumen_cce}
    resumen_sistema = clasificar_sistema(resumen_sistema)

    return {
        "archivos": resultados_archivos,
        "sistema":  resumen_sistema,
        "errores":  errores
    }
