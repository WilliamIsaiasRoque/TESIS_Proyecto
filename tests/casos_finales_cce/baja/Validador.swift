// Validador.swift — Caso de prueba BAJA (Swift)

func validarClave(clave: String, longitudMinima: Int) -> Bool {
    guard clave.count >= longitudMinima else {   // +1
        return false
    }
    for caracter in clave {                       // +1
        if caracter == " " {                      // +1, nivel 2
            return false
        }
    }
    return true
}


// ══════════════════════════════════════════════════════════════
// OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
// ══════════════════════════════════════════════════════════════
// Método:  validarClave()
// CC       = 4
// CCE      = 4 + 0.5 + 0.0 + 0.0 + 0.0 = 4.5
// Clasificación CCE: Baja
//
// CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
// ══════════════════════════════════════════════════════════════
