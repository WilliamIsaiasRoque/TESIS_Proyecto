# ══════════════════════════════════════════════════════════════
# core/lexer_clike.py
# CAMBIOS v2 respecto a v1:
#   - Cada token "control" ahora incluye "nivel_anidamiento"
#   - Se cuentan líneas efectivas (no vacías, no comentarios)
#   - Se detecta presencia de llamada recursiva (nombre del método)
#   - Se retorna metadata extra del archivo para CCE
# ══════════════════════════════════════════════════════════════

import re

from core.llamadas import calificador

KEYWORDS_CONTROL = {
    "java":       {"if", "for", "while", "catch", "case"},
    "javascript": {"if", "for", "while", "catch", "case"},
    "typescript": {"if", "for", "while", "catch", "case"},
    "c":          {"if", "for", "while", "case"},
    "cpp":        {"if", "for", "while", "catch", "case"},
    "csharp":     {"if", "for", "foreach", "while", "catch", "case"},
    "go":         {"if", "for", "case", "select"},
    "php":        {"if", "for", "foreach", "while", "catch", "case"},
    "kotlin":     {"if", "for", "while", "catch", "when"},
    "swift":      {"if", "for", "while", "catch", "case", "guard"},
}

# Lenguajes con operador ?? (coalescencia nula, con cortocircuito)
LENGUAJES_COALESCENCIA = {"javascript", "typescript", "csharp", "swift", "php"}

# Palabras que abren bloque pero NO son instrucciones de control
KEYWORDS_BLOQUE = {"else", "try", "finally", "do"}

CODIGO         = "CODIGO"
STRING_DOBLE   = "STRING_DOBLE"
STRING_SIMPLE  = "STRING_SIMPLE"
COMENTARIO_LN  = "COMENTARIO_LN"
COMENTARIO_BLQ = "COMENTARIO_BLQ"


# Flecha con nombre y cuerpo entre llaves:  const f = async (a, b): T => {
_FLECHA = re.compile(
    r"\b(?:const|let|var)[ \t]+([A-Za-z_$][\w$]*)[ \t]*(?::[^=\n]+)?=[ \t]*(?:async[ \t]+)?"
    r"(?:<[^<>()\n]*>[ \t]*)?(\([^()]*\)|[A-Za-z_$][\w$]*)[ \t]*(?::[^=(){}\n]+)?=>[ \t]*\{")
# Funcion o metodo generico:  function f<T>(a) {   /   f<T extends X>(a) {
_GENERICA = re.compile(r"(\bfunction[ \t]+[A-Za-z_$][\w$]*)[ \t]*<(?:[^<>()]|<[^<>()]*>)*>(?=[ \t]*\()")


def _como_funcion(m):
    params = m.group(2) if m.group(2).startswith("(") else "(" + m.group(2) + ")"
    saltos = m.group(0).count("\n") - params.count("\n")     # no mover los numeros de linea
    return "function " + m.group(1) + params + " " + "\n" * max(0, saltos) + "{"


def tokenizar(contenido: str, lenguaje: str) -> list:
    """
    Recorre el contenido carácter a carácter con máquina de 5 estados.

    NUEVO en v2: cada token incluye "nivel_anidamiento" — el nivel de
    llaves abiertas en el momento en que se encontró esa instrucción.
    Esto permite calcular penalizaciones por anidamiento en CCE.

    Retorna lista de tokens + metadata:
    [
      {"tipo": "control",    "valor": "if",  "linea": 12, "nivel": 2},
      {"tipo": "paren_open", "valor": "metodo", "linea": 10, "nivel": 0},
      {"tipo": "brace_open", "valor": "{",   "linea": 10, "nivel": 0},
      {"tipo": "brace_close","valor": "}",   "linea": 20, "nivel": 0},
      {"tipo": "linea_efectiva", "valor": 1, "linea": N}, ← NUEVO
    ]
    """
    contenido = contenido.replace("\r\n", "\n").replace("\r", "\n")   # saltos de línea de Windows o Mac
    if lenguaje in ("javascript", "typescript"):
        contenido = _FLECHA.sub(_como_funcion, _GENERICA.sub(r"\1", contenido))
    keywords  = KEYWORDS_CONTROL.get(lenguaje, set())
    tokens    = []
    estado    = CODIGO
    linea     = 1
    i         = 0
    n         = len(contenido)
    buffer    = ""

    # Nivel de anidamiento de llaves actual
    nivel_llave = 0

    # Corchetes y genéricos abiertos: las comas dentro de ellos no separan parámetros
    corchetes = 0
    angulos   = 0

    # Tracking de líneas efectivas
    linea_tiene_codigo = False   # ¿la línea actual tiene código real?

    while i < n:
        c = contenido[i]

        # Contador de líneas
        if c == "\n":
            linea += 1
            # Si la línea tenía código real, la contamos como efectiva
            if linea_tiene_codigo and estado in (CODIGO, COMENTARIO_LN, COMENTARIO_BLQ):
                tokens.append({
                    "tipo":  "linea_efectiva",
                    "valor": 1,
                    "linea": linea - 1
                })
            linea_tiene_codigo = False
            if estado == COMENTARIO_LN:
                estado = CODIGO
            i += 1
            continue

        # ══════════════════════════════════════════════════════
        # ESTADO: CODIGO
        # ══════════════════════════════════════════════════════
        if estado == CODIGO:

            # Marcar que esta línea tiene código
            abre_comentario = c == "/" and i + 1 < n and contenido[i+1] in "/*"
            if c not in (" ", "\t", "\r") and not abre_comentario:
                linea_tiene_codigo = True

            # Entrada a comentario bloque /*
            if c == "/" and i + 1 < n and contenido[i+1] == "*":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                estado = COMENTARIO_BLQ
                i += 2
                continue

            # Entrada a comentario línea //
            if c == "/" and i + 1 < n and contenido[i+1] == "/":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                estado = COMENTARIO_LN
                i += 2
                continue

            # Entrada a string doble
            if c == '"':
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                estado = STRING_DOBLE
                i += 1
                continue

            # Entrada a string simple
            if c == "'":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                estado = STRING_SIMPLE
                i += 1
                continue

            # Llave abre — incrementa nivel
            if c == "{":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                tokens.append({
                    "tipo":  "brace_open",
                    "valor": "{",
                    "linea": linea,
                    "nivel": nivel_llave
                })
                nivel_llave += 1
                angulos = 0
                i += 1
                continue

            # Llave cierra — decrementa nivel
            if c == "}":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                nivel_llave = max(0, nivel_llave - 1)
                angulos = 0
                tokens.append({
                    "tipo":  "brace_close",
                    "valor": "}",
                    "linea": linea,
                    "nivel": nivel_llave
                })
                i += 1
                continue

            # Paréntesis abre — nombre antes del ( es candidato a método
            if c == "(":
                nombre = buffer.strip()
                tokens.append({
                    "tipo":        "paren_open",
                    "valor":       nombre,
                    "linea":       linea,
                    "nivel":       nivel_llave,
                    "calificador": calificador(contenido, i - len(buffer)) if nombre else "",
                    "profundidad": corchetes + angulos,
                })
                buffer = ""
                i += 1
                continue

            # Paréntesis cierra ← NUEVO, necesario para contar parámetros
            if c == ")":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                tokens.append({
                    "tipo":  "paren_close",
                    "valor": ")",
                    "linea": linea,
                    "nivel": nivel_llave
                })
                i += 1
                continue

            # Coma ← NUEVO, necesario para contar parámetros
            if c == ",":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                tokens.append({
                    "tipo":  "comma",
                    "valor": ",",
                    "linea": linea,
                    "nivel": nivel_llave,
                    "profundidad": corchetes + angulos,
                })
                i += 1
                continue

            # Corchetes y genéricos (List<String, Integer>): solo se cuentan para ignorar las comas que contienen
            if c == "[":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                corchetes += 1
                i += 1
                continue

            if c == "]":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                corchetes = max(0, corchetes - 1)
                i += 1
                continue

            # "<" pegado a un nombre y sin espacio después es un genérico, no una comparación
            if (c == "<" and i > 0 and (contenido[i - 1].isalnum() or contenido[i - 1] == "_")
                    and i + 1 < n and contenido[i + 1] not in " =<\t\r\n"):
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                angulos += 1
                i += 1
                continue

            if c == ">" and angulos > 0 and not (i > 0 and contenido[i - 1] in "-="):
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                angulos -= 1
                i += 1
                continue

            if c == ";":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                angulos = 0
                i += 1
                continue

            # Caracteres alfanuméricos → acumular en buffer
            if c.isalnum() or c == "_":
                buffer += c
                i += 1
                continue

            # Operadores lógicos con cortocircuito: && y ||
            if c in "&|" and i + 1 < n and contenido[i + 1] == c:
                es_ref = (lenguaje == "cpp" and c == "&" and i > 0
                          and (contenido[i - 1].isalnum() or contenido[i - 1] in "_>")
                          and i + 2 < n and contenido[i + 2] in " \t")   # T&& x  (referencia rvalue)
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                if not es_ref:
                    tokens.append({"tipo": "logico", "valor": c + c, "linea": linea, "nivel": nivel_llave})
                i += 2
                continue

            # Coalescencia nula ??  (cortocircuito: solo evalúa la derecha si la izquierda es nula)
            if c == "?" and lenguaje in LENGUAJES_COALESCENCIA and i + 1 < n and contenido[i + 1] == "?":
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
                tokens.append({"tipo": "logico", "valor": "??", "linea": linea, "nivel": nivel_llave})
                i += 2
                continue

            # Cualquier otro carácter → vaciar buffer
            if buffer:
                _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
                buffer = ""
            i += 1
            continue

        # ══════════════════════════════════════════════════════
        # ESTADO: STRING_DOBLE
        # ══════════════════════════════════════════════════════
        elif estado == STRING_DOBLE:
            if c == "\\" and i + 1 < n:
                i += 2
                continue
            if c == '"':
                estado = CODIGO
            i += 1
            continue

        # ══════════════════════════════════════════════════════
        # ESTADO: STRING_SIMPLE
        # ══════════════════════════════════════════════════════
        elif estado == STRING_SIMPLE:
            if c == "\\" and i + 1 < n:
                i += 2
                continue
            if c == "'":
                estado = CODIGO
            i += 1
            continue

        # ══════════════════════════════════════════════════════
        # ESTADO: COMENTARIO_LN
        # ══════════════════════════════════════════════════════
        elif estado == COMENTARIO_LN:
            i += 1
            continue

        # ══════════════════════════════════════════════════════
        # ESTADO: COMENTARIO_BLQ
        # ══════════════════════════════════════════════════════
        elif estado == COMENTARIO_BLQ:
            if c == "*" and i + 1 < n and contenido[i+1] == "/":
                estado = CODIGO
                i += 2
                continue
            i += 1
            continue

    # Última línea sin \n al final
    if buffer:
        _flush(buffer, keywords, tokens, linea, nivel_llave, lenguaje == "php")
    if linea_tiene_codigo and estado == CODIGO:
        tokens.append({"tipo": "linea_efectiva", "valor": 1, "linea": linea})

    return tokens


def _flush(buffer: str, keywords: set, tokens: list,
           linea: int, nivel: int, lenguaje_php: bool = False):
    """Evalúa el buffer y genera el token correspondiente."""
    palabra = buffer.strip()
    if not palabra:
        return
    if lenguaje_php and palabra in ("and", "or"):
        tokens.append({"tipo": "logico", "valor": palabra, "linea": linea, "nivel": nivel})
    elif palabra in keywords:
        tokens.append({
            "tipo":  "control",
            "valor": palabra,
            "linea": linea,
            "nivel": nivel    # ← nivel de anidamiento al momento de encontrarlo
        })
    else:
        tokens.append({
            "tipo":  "identifier",
            "valor": palabra,
            "linea": linea,
            "nivel": nivel
        })
