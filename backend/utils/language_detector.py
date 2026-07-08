# ══════════════════════════════════════════════════════════════
# utils/language_detector.py
# Detecta el lenguaje por extensión de archivo.
# Sin cambios respecto a v1.
# ══════════════════════════════════════════════════════════════

EXTENSION_MAP = {
    ".java":  "java",
    ".js":    "javascript",
    ".ts":    "typescript",
    ".c":     "c",
    ".cpp":   "cpp",
    ".cc":    "cpp",
    ".cs":    "csharp",
    ".go":    "go",
    ".php":   "php",
    ".py":    "python",
    ".kt":    "kotlin",
    ".swift": "swift",
}

CLIKE_LANGUAGES = {
    "java", "javascript", "typescript", "c", "cpp",
    "csharp", "go", "php", "kotlin", "swift"
}


def detectar_lenguaje(ruta_archivo: str):
    import os
    _, ext = os.path.splitext(ruta_archivo)
    ext = ext.lower()
    lenguaje = EXTENSION_MAP.get(ext)
    if lenguaje is None:
        return None, None
    if lenguaje == "python":
        return lenguaje, "python"
    if lenguaje in CLIKE_LANGUAGES:
        return lenguaje, "clike"
    return None, None


def es_archivo_soportado(ruta_archivo: str) -> bool:
    lenguaje, _ = detectar_lenguaje(ruta_archivo)
    return lenguaje is not None
