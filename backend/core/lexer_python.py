# ══════════════════════════════════════════════════════════════
# core/lexer_python.py
# CAMBIOS v2:
#   - Cada token "control" incluye "nivel_anidamiento"
#     (basado en indentación: nivel = indent // 4)
#   - Se cuentan líneas efectivas
#   - Misma interfaz de salida que lexer_clike v2
# ══════════════════════════════════════════════════════════════

from core.llamadas import calificador

KEYWORDS_CONTROL_PYTHON = {
    "if", "elif", "for", "while", "except", "with", "case"
}

CODIGO          = "CODIGO"
STRING_DOBLE    = "STRING_DOBLE"
STRING_SIMPLE   = "STRING_SIMPLE"
STRING_TRIPLE_D = "STRING_TRIPLE_D"
STRING_TRIPLE_S = "STRING_TRIPLE_S"
COMENTARIO_LN   = "COMENTARIO_LN"


def tokenizar(contenido: str, lenguaje: str = "python") -> list:
    contenido = contenido.replace("\r\n", "\n").replace("\r", "\n")   # saltos de línea de Windows o Mac
    tokens = []
    estado = CODIGO
    linea  = 1
    i      = 0
    n      = len(contenido)
    buffer = ""

    inicio_linea   = True
    indent_actual  = 0
    linea_tiene_codigo = False
    parentesis     = 0   # parentesis abiertos
    indent_sentencia = 0 # indentacion de la linea donde empezo la sentencia
    continua       = False
    profundidad    = 0   # corchetes y llaves abiertos: las comas dentro de ellos no separan parámetros

    while i < n:
        c = contenido[i]

        if c == "\n":
            linea += 1
            if buffer and estado == CODIGO:
                _flush_py(buffer, tokens, linea - 1, indent_sentencia if continua else indent_actual)
                buffer = ""
            continua = (parentesis + profundidad > 0) or (estado == CODIGO and i > 0 and contenido[i-1] == "\\")
            # Contar línea efectiva
            if linea_tiene_codigo and estado in (CODIGO, COMENTARIO_LN):
                tokens.append({
                    "tipo":  "linea_efectiva",
                    "valor": 1,
                    "linea": linea - 1
                })
            linea_tiene_codigo = False
            inicio_linea  = True
            indent_actual = 0
            if estado == COMENTARIO_LN:
                estado = CODIGO
            i += 1
            continue

        if estado == CODIGO:

            # Tracking de indentación al inicio de línea
            if inicio_linea:
                if c == " ":
                    indent_actual += 1
                    i += 1
                    continue
                elif c == "\t":
                    indent_actual += 4
                    i += 1
                    continue
                else:
                    if c != "\n" and c != "#":
                        tokens.append({
                            "tipo":  "indent",
                            "valor": indent_actual,
                            "linea": linea
                        })
                    inicio_linea = False
                    if not continua and c != "#":
                        indent_sentencia = indent_actual

            if c not in (" ", "\t", "\r", "#"):
                linea_tiene_codigo = True

            # Comentario #
            if c == "#":
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                estado = COMENTARIO_LN
                i += 1
                continue

            # String triple doble """
            if c == '"' and contenido[i:i+3] == '"""':
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                estado = STRING_TRIPLE_D
                i += 3
                continue

            # String triple simple '''
            if c == "'" and contenido[i:i+3] == "'''":
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                estado = STRING_TRIPLE_S
                i += 3
                continue

            # String doble simple
            if c == '"':
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                estado = STRING_DOBLE
                i += 1
                continue

            # String simple
            if c == "'":
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                estado = STRING_SIMPLE
                i += 1
                continue

            # Paréntesis abre
            if c == "(":
                parentesis += 1
                nombre = buffer.strip()
                tokens.append({
                    "tipo":        "paren_open",
                    "valor":       nombre,
                    "linea":       linea,
                    "nivel":       indent_actual // 4,
                    "calificador": calificador(contenido, i - len(buffer)) if nombre else "",
                    "profundidad": profundidad,
                })
                buffer = ""
                i += 1
                continue

            # Paréntesis cierra ← NUEVO, necesario para contar parámetros
            if c == ")":
                parentesis = max(0, parentesis - 1)
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                tokens.append({
                    "tipo":  "paren_close",
                    "valor": ")",
                    "linea": linea,
                    "nivel": indent_actual // 4
                })
                i += 1
                continue

            # Coma ← NUEVO, necesario para contar parámetros
            if c == ",":
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                tokens.append({
                    "tipo":  "comma",
                    "valor": ",",
                    "linea": linea,
                    "nivel": indent_actual // 4,
                    "profundidad": profundidad,
                })
                i += 1
                continue

            # Corchetes y llaves: solo se cuentan para ignorar las comas que contienen
            if c in "[{":
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                profundidad += 1
                i += 1
                continue

            if c in "]}":
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                profundidad = max(0, profundidad - 1)
                i += 1
                continue

            # Dos puntos : → fin de cabecera de bloque
            if c == ":":
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
                tokens.append({
                    "tipo":  "colon",
                    "valor": ":",
                    "linea": linea,
                    "nivel": indent_actual // 4
                })
                i += 1
                continue

            if c.isalnum() or c == "_":
                buffer += c
                i += 1
                continue

            if buffer:
                _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
                buffer = ""
            i += 1
            continue

        elif estado == STRING_DOBLE:
            if c == "\\" and i + 1 < n:
                i += 2
                continue
            if c == '"':
                estado = CODIGO
            i += 1
            continue

        elif estado == STRING_SIMPLE:
            if c == "\\" and i + 1 < n:
                i += 2
                continue
            if c == "'":
                estado = CODIGO
            i += 1
            continue

        elif estado == STRING_TRIPLE_D:
            if c == '"' and contenido[i:i+3] == '"""':
                estado = CODIGO
                i += 3
                continue
            i += 1
            continue

        elif estado == STRING_TRIPLE_S:
            if c == "'" and contenido[i:i+3] == "'''":
                estado = CODIGO
                i += 3
                continue
            i += 1
            continue

        elif estado == COMENTARIO_LN:
            i += 1
            continue

    if buffer and estado == CODIGO:
        _flush_py(buffer, tokens, linea, indent_sentencia if continua else indent_actual)
    if linea_tiene_codigo and estado == CODIGO:
        tokens.append({"tipo": "linea_efectiva", "valor": 1, "linea": linea})

    return tokens


def _flush_py(buffer: str, tokens: list, linea: int, indent: int):
    """Evalúa el buffer Python y genera el token correspondiente."""
    palabra = buffer.strip()
    if not palabra:
        return
    nivel = indent // 4   # nivel de anidamiento estimado por indentación

    if palabra in KEYWORDS_CONTROL_PYTHON:
        tokens.append({
            "tipo":  "control",
            "valor": palabra,
            "linea": linea,
            "nivel": nivel
        })
    elif palabra in ("and", "or"):
        tokens.append({"tipo": "logico", "valor": palabra, "linea": linea, "nivel": nivel})
    elif palabra == "def":
        tokens.append({
            "tipo":  "def",
            "valor": "def",
            "linea": linea,
            "nivel": nivel
        })
    elif palabra == "class":
        tokens.append({
            "tipo":  "class",
            "valor": "class",
            "linea": linea,
            "nivel": nivel
        })
    else:
        tokens.append({
            "tipo":  "identifier",
            "valor": palabra,
            "linea": linea,
            "nivel": nivel
        })
