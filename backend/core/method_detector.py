# ══════════════════════════════════════════════════════════════
# core/method_detector.py
# v2.1 — FIX: conteo de parámetros corregido usando paren_close y comma
#        que ahora sí emiten los lexers clike y python.
# ══════════════════════════════════════════════════════════════

PALABRAS_RESERVADAS_CLIKE = {
    "if", "for", "while", "switch", "catch", "new",
    "return", "throw", "assert", "synchronized", "instanceof",
    "typeof", "sizeof", "delete", "void", "int", "long",
    "double", "float", "boolean", "string", "String",
    "public", "private", "protected", "static", "final",
    "class", "interface", "enum", "extends", "implements",
    "super", "this", "null", "true", "false", "var",
    "const", "let", "function", "async", "await", "",
}


def _contar_parametros(tokens: list, idx_paren_open: int) -> int:
    """
    Cuenta parámetros de una firma buscando desde el paren_open
    hasta su paren_close correspondiente (respetando balance),
    contando comas al nivel 1 (dentro de esos paréntesis) y
    detectando si hay al menos un identificador.
    """
    balance = 1
    comas = 0
    tiene_contenido = False
    j = idx_paren_open + 1
    n = len(tokens)

    while j < n and balance > 0:
        t = tokens[j]
        if t["tipo"] == "paren_open":
            balance += 1
        elif t["tipo"] == "paren_close":
            balance -= 1
            if balance == 0:
                break
        elif t["tipo"] == "comma" and balance == 1:
            comas += 1
        elif t["tipo"] in ("identifier",) and balance == 1:
            tiene_contenido = True
        j += 1

    if not tiene_contenido:
        return 0
    return comas + 1


def detectar_metodos_clike(tokens: list) -> list:
    """
    Detecta métodos en lenguajes C-like usando contador de llaves.
    Captura: controles, nivel_max_anidamiento, lineas_efectivas,
    num_parametros, es_recursivo.
    """
    metodos  = []
    i        = 0
    n        = len(tokens)

    en_metodo        = False
    metodo_actual    = None
    balance_llaves   = 0
    nombre_pendiente = None
    linea_pendiente  = 0
    idx_paren_pendiente = None

    while i < n:
        tok = tokens[i]

        # ── Candidato a nombre de método ─────────────────────
        if tok["tipo"] == "paren_open":
            nombre = tok["valor"]
            if nombre and nombre not in PALABRAS_RESERVADAS_CLIKE:
                nombre_pendiente    = nombre
                linea_pendiente     = tok["linea"]
                idx_paren_pendiente = i

        # ── Llave abre ───────────────────────────────────────
        elif tok["tipo"] == "brace_open":
            if not en_metodo and nombre_pendiente:
                num_params = _contar_parametros(tokens, idx_paren_pendiente)
                en_metodo = True
                metodo_actual = {
                    "nombre":                nombre_pendiente,
                    "linea":                 linea_pendiente,
                    "controles":             [],
                    "nivel_max_anidamiento": 0,
                    "lineas_efectivas":      0,
                    "num_parametros":        num_params,
                    "es_recursivo":          False,
                    "casos_base_recursion":  0,
                }
                balance_llaves      = 1
                nombre_pendiente    = None
                idx_paren_pendiente = None
            elif en_metodo:
                balance_llaves += 1
            else:
                nombre_pendiente = None

        # ── Llave cierra ─────────────────────────────────────
        elif tok["tipo"] == "brace_close":
            if en_metodo:
                balance_llaves -= 1
                if balance_llaves == 0:
                    metodos.append(metodo_actual)
                    metodo_actual = None
                    en_metodo     = False

        # ── Token de control ──────────────────────────────────
        elif tok["tipo"] == "control":
            if en_metodo and metodo_actual is not None:
                metodo_actual["controles"].append(tok["valor"])
                nivel = tok.get("nivel", 0)
                if nivel > metodo_actual["nivel_max_anidamiento"]:
                    metodo_actual["nivel_max_anidamiento"] = nivel

        # ── Línea efectiva ────────────────────────────────────
        elif tok["tipo"] == "linea_efectiva":
            if en_metodo and metodo_actual is not None:
                metodo_actual["lineas_efectivas"] += 1

        # ── Detectar recursividad ─────────────────────────────
        if tok["tipo"] == "paren_open" and en_metodo and metodo_actual:
            if tok["valor"] == metodo_actual["nombre"]:
                metodo_actual["es_recursivo"] = True

        i += 1

    return metodos


def detectar_metodos_python(tokens: list) -> list:
    """
    Detecta funciones Python usando indentación.
    Captura: controles, nivel_max_anidamiento, lineas_efectivas,
    num_parametros, es_recursivo.
    """
    metodos  = []
    i        = 0
    n        = len(tokens)

    en_funcion     = False
    funcion_actual = None
    indent_funcion = 0
    indent_linea   = 0

    while i < n:
        tok = tokens[i]

        if tok["tipo"] == "indent":
            indent_linea = tok["valor"]
            i += 1
            continue

        # ── Inicio de función ─────────────────────────────────
        if tok["tipo"] == "def":
            nombre_func = None
            linea_func  = tok["linea"]
            idx_paren   = None
            j = i + 1
            while j < n and tokens[j]["tipo"] not in ("paren_open", "indent", "def"):
                j += 1
            if j < n and tokens[j]["tipo"] == "paren_open":
                nombre_func = tokens[j]["valor"]
                idx_paren   = j

            if nombre_func:
                num_params = _contar_parametros(tokens, idx_paren) if idx_paren is not None else 0

                if en_funcion and funcion_actual:
                    metodos.append(funcion_actual)

                en_funcion     = True
                indent_funcion = indent_linea
                funcion_actual = {
                    "nombre":                nombre_func,
                    "linea":                 linea_func,
                    "controles":             [],
                    "nivel_max_anidamiento": 0,
                    "lineas_efectivas":      0,
                    "num_parametros":        num_params,
                    "es_recursivo":          False,
                    "casos_base_recursion":  0,
                }
            i += 1
            continue

        # ── Token de control ──────────────────────────────────
        if tok["tipo"] == "control":
            if en_funcion and funcion_actual:
                if indent_linea > indent_funcion:
                    funcion_actual["controles"].append(tok["valor"])
                    nivel = tok.get("nivel", 0)
                    if nivel > funcion_actual["nivel_max_anidamiento"]:
                        funcion_actual["nivel_max_anidamiento"] = nivel

        # ── Línea efectiva ────────────────────────────────────
        if tok["tipo"] == "linea_efectiva":
            if en_funcion and funcion_actual:
                if indent_linea > indent_funcion:
                    funcion_actual["lineas_efectivas"] += 1

        # ── Detectar recursividad ─────────────────────────────
        if tok["tipo"] == "paren_open" and en_funcion and funcion_actual:
            if tok["valor"] == funcion_actual["nombre"]:
                if indent_linea > indent_funcion:
                    funcion_actual["es_recursivo"] = True

        i += 1

    if en_funcion and funcion_actual:
        metodos.append(funcion_actual)

    return metodos


def detectar_metodos(tokens: list, tipo_lexer: str) -> list:
    """Punto de entrada principal."""
    if tipo_lexer == "python":
        return detectar_metodos_python(tokens)
    else:
        return detectar_metodos_clike(tokens)
