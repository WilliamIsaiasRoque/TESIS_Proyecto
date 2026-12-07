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


# Una llamada con este calificador puede ser recursión: f(...), self.f(...), this.f(...)
LLAMADA_PROPIA = ("", "self", "cls", "this")


def _contar_parametros(tokens: list, idx_paren_open: int) -> int:
    """
    Cuenta los parámetros de una firma, desde el paren_open hasta su paren_close.
    Cada parámetro es un elemento entre comas, al nivel de la firma, que contiene
    al menos un identificador. Por eso no cuentan los separadores como el `*` o el
    `/` de Python, ni una coma final, ni las comas que están dentro de corchetes,
    llaves o genéricos (dict[str, int], Map<K, V>).
    """
    base    = tokens[idx_paren_open].get("profundidad", 0)
    balance = 1
    llaves  = 0
    total   = 0
    hay_contenido = False
    solo_void     = True
    j = idx_paren_open + 1
    n = len(tokens)

    while j < n and balance > 0:
        t = tokens[j]
        tipo = t["tipo"]
        if tipo == "paren_open":
            balance += 1
        elif tipo == "paren_close":
            balance -= 1
            if balance == 0:
                break
        elif tipo == "brace_open":
            llaves += 1
        elif tipo == "brace_close":
            llaves = max(0, llaves - 1)
        elif balance == 1 and llaves == 0:
            if tipo == "comma" and t.get("profundidad", 0) == base:
                if hay_contenido:
                    total += 1
                hay_contenido = False
            elif tipo == "identifier":
                hay_contenido = True
                if t["valor"] != "void":
                    solo_void = False
        j += 1

    if hay_contenido:
        total += 1
    if total == 1 and solo_void:      # f(void): lista vacía en C
        return 0
    return total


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
    nivel_base       = 0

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
                    "logicos":               0,
                    "nivel_max_anidamiento": 0,
                    "lineas_efectivas":      0,
                    "num_parametros":        num_params,
                    "es_recursivo":          False,
                    "casos_base_recursion":  0,
                }
                nivel_base          = tok["nivel"]  # el anidamiento se cuenta desde el cuerpo del método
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

        # ── Operador lógico (&&, ||) ──────────────────────────
        elif tok["tipo"] == "logico":
            if en_metodo and metodo_actual is not None:
                metodo_actual["logicos"] += 1

        # ── Token de control ──────────────────────────────────
        elif tok["tipo"] == "control":
            if en_metodo and metodo_actual is not None:
                metodo_actual["controles"].append(tok["valor"])
                nivel = tok.get("nivel", 0) - nivel_base
                if nivel > metodo_actual["nivel_max_anidamiento"]:
                    metodo_actual["nivel_max_anidamiento"] = nivel

        # ── Línea efectiva ────────────────────────────────────
        elif tok["tipo"] == "linea_efectiva":
            if en_metodo and metodo_actual is not None:
                metodo_actual["lineas_efectivas"] += 1

        # ── Detectar recursividad ─────────────────────────────
        if tok["tipo"] == "paren_open" and en_metodo and metodo_actual:
            if tok["valor"] == metodo_actual["nombre"] and tok.get("calificador", "") in LLAMADA_PROPIA:
                metodo_actual["es_recursivo"] = True

        i += 1

    return metodos


def detectar_metodos_python(tokens: list) -> list:
    """
    Detecta funciones Python usando indentación.
    Una función termina en la primera línea cuya indentación no supera la de su
    def, así el código posterior (por ejemplo el bloque `if __name__ ...`) no se
    le atribuye. Las funciones anidadas se miden aparte: cada control, línea y
    llamada se asigna a la función más interna que la contiene.
    Captura: controles, nivel_max_anidamiento, lineas_efectivas,
    num_parametros, es_recursivo.
    """
    metodos      = []
    pila         = []      # funciones abiertas: (indentación del def, línea del def, datos)
    indent_linea = 0
    parentesis   = 0
    i            = 0
    n            = len(tokens)

    def cerrar_hasta(indent):
        while pila and indent <= pila[-1][0]:
            metodos.append(pila.pop()[2])

    while i < n:
        tok  = tokens[i]
        tipo = tok["tipo"]

        if tipo == "indent":
            indent_linea = tok["valor"]
            if parentesis == 0:        # una línea de continuación entre paréntesis no cierra funciones
                cerrar_hasta(indent_linea)
            i += 1
            continue

        # ── Inicio de función ─────────────────────────────────
        if tipo == "def":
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
                parentesis = 0
                num_params = _contar_parametros(tokens, idx_paren) if idx_paren is not None else 0
                cerrar_hasta(indent_linea)
                pila.append((indent_linea, linea_func, {
                    "nombre":                nombre_func,
                    "linea":                 linea_func,
                    "controles":             [],
                    "logicos":               0,
                    "nivel_max_anidamiento": 0,
                    "lineas_efectivas":      0,
                    "num_parametros":        num_params,
                    "es_recursivo":          False,
                    "casos_base_recursion":  0,
                }))
            i += 1
            continue

        if tipo == "paren_open":
            parentesis += 1
        elif tipo == "paren_close":
            parentesis = max(0, parentesis - 1)

        # ── Operador lógico (and, or) ─────────────────────────
        if tipo == "logico" and pila:
            pila[-1][2]["logicos"] += 1

        # ── Token de control ──────────────────────────────────
        if tipo == "control" and pila:
            ind, _, funcion = pila[-1]
            funcion["controles"].append(tok["valor"])
            nivel = tok.get("nivel", 0) - ind // 4
            if nivel > funcion["nivel_max_anidamiento"]:
                funcion["nivel_max_anidamiento"] = nivel

        # ── Línea efectiva: de la función más interna cuyo cuerpo la contiene ──
        elif tipo == "linea_efectiva":
            for ind, _, funcion in reversed(pila):
                if indent_linea > ind:
                    funcion["lineas_efectivas"] += 1
                    break

        # ── Detectar recursividad ─────────────────────────────
        elif tipo == "paren_open" and pila:
            ind, _, funcion = pila[-1]
            if (tok["valor"] == funcion["nombre"] and indent_linea > ind
                    and tok.get("calificador", "") in LLAMADA_PROPIA):
                funcion["es_recursivo"] = True

        i += 1

    cerrar_hasta(-1)
    metodos.sort(key=lambda m: m["linea"])
    return metodos


def detectar_metodos(tokens: list, tipo_lexer: str) -> list:
    """Punto de entrada principal."""
    if tipo_lexer == "python":
        return detectar_metodos_python(tokens)
    else:
        return detectar_metodos_clike(tokens)
