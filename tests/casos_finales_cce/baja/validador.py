# validador.py — Caso de prueba BAJA (Python)

def validar_registro(nombre, edad):
    if not nombre:                      # +1
        return False
    if edad < 0 or edad > 120:          # +1
        return False
    for letra in nombre:                # +1
        if letra.isdigit():             # +1, nivel 2
            return False
    return True


# ══════════════════════════════════════════════════════════════
# OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
# ══════════════════════════════════════════════════════════════
# Método:  validar_registro()
# CC       = 5
# CCE      = 5 + 0.5 + 0.0 + 0.0 + 0.0 = 5.5
# Clasificación CCE: Baja
#
# CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
# ══════════════════════════════════════════════════════════════
