// utilidades.js — Caso de prueba BAJA (JavaScript)

function formatearPrecio(valor, moneda) {
    if (valor < 0) {                    // +1
        return "Error";
    }
    for (let i = 0; i < 3; i++) {       // +1
        if (moneda === "USD") {         // +1, nivel 2
            valor = valor * 3.75;
        }
    }
    return valor.toFixed(2);
}


// ══════════════════════════════════════════════════════════════
// OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
// ══════════════════════════════════════════════════════════════
// Método:  formatearPrecio()
// CC       = 4
// CCE      = 4 + 0.5 + 0.0 + 0.0 + 0.0 = 4.5
// Clasificación CCE: Baja
//
// CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
// ══════════════════════════════════════════════════════════════
