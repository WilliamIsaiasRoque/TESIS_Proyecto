// Calculadora.kt — Caso de prueba BAJA (Kotlin)

fun calcularDescuento(precio: Double, porcentaje: Int): Double {
    if (precio < 0) {                   // +1
        return 0.0
    }
    when (porcentaje) {                 // +1
        50 -> return precio * 0.5
        else -> return precio
    }
}


// ══════════════════════════════════════════════════════════════
// OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
// ══════════════════════════════════════════════════════════════
// Método:  calcularDescuento()
// CC       = 3
// CCE      = 3 + 0.0 + 0.0 + 0.0 + 0.0 = 3.0
// Clasificación CCE: Baja
//
// CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
// ══════════════════════════════════════════════════════════════
