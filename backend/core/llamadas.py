# ══════════════════════════════════════════════════════════════
# core/llamadas.py
# Determina quién califica a una llamada, para distinguir una
# recursión real (f(...), self.f(...), this.f(...)) de la llamada a
# otra función que casualmente se llama igual (hashlib.sha256(...),
# super().__init__(...), unicodedata.normalize(...)).
# ══════════════════════════════════════════════════════════════


def calificador(contenido: str, ini: int) -> str:
    """
    Devuelve el calificador de la llamada cuyo nombre empieza en `ini`:
      ""   → llamada simple:        nombre(...)
      "x"  → llamada con objeto:    x.nombre(...)  /  x->nombre(...)
      "?"  → calificador que no es un identificador: super().nombre(...),
             lista[0].nombre(...), Clase::nombre(...)
    """
    j = ini - 1
    if j < 0:
        return ""
    if contenido[j] == ".":
        fin = j
    elif contenido[j] == ">" and j >= 1 and contenido[j - 1] == "-":
        fin = j - 1
    elif contenido[j] == ":" and j >= 1 and contenido[j - 1] == ":":
        return "?"
    else:
        return ""
    k = fin
    while k > 0 and (contenido[k - 1].isalnum() or contenido[k - 1] == "_"):
        k -= 1
    objeto = contenido[k:fin]
    return objeto if objeto else "?"
