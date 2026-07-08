// ProcesadorPedidos.cpp — Caso de prueba ALTA (C++)
#include <string>
using namespace std;

string procesarPedidoCompleto(string producto, int cantidad, double precio,
        string cliente, string metodoPago, bool esVip, int puntosFidelidad,
        string region, double descuentoBase, bool esTemporadaAlta) {

    if (producto.empty()) return "Error: producto";                  // +1
    if (cantidad <= 0) return "Error: cantidad";                     // +1
    if (precio < 0) return "Error: precio";                          // +1
    if (cliente.empty()) return "Error: cliente";                    // +1
    if (descuentoBase < 0) return "Error: descuento";                // +1
    if (puntosFidelidad < 0) return "Error: puntos";                 // +1
    if (cantidad > 10000) return "Error: cantidad excede limite";    // +1
    if (precio > 999999) return "Error: precio excede limite";       // +1

    double total = precio * cantidad;

    if (metodoPago == "tarjeta") {                                    // +1
        if (total > 500) {                                            // +1, nivel 2
            if (esVip) {                                               // +1, nivel 3
                if (puntosFidelidad > 100) {                           // +1, nivel 4
                    if (cantidad > 5) {                                // +1, nivel 5
                        total = total * 0.85;
                    }
                }
            }
        }
    } else if (metodoPago == "efectivo") {                            // +1
        if (esTemporadaAlta) {                                        // +1, nivel 2
            if (cantidad > 3) {                                        // +1, nivel 3
                total = total * 0.95;
            }
        }
    } else if (metodoPago == "transferencia") {                       // +1
        total = total * 0.97;
    } else if (metodoPago == "cheque") {                               // +1
        return "Metodo no soportado";
    }

    if (region == "sierra") {                                         // +1
        if (esTemporadaAlta) {                                        // +1, nivel 2
            total = total + 10;
        }
    } else if (region == "costa") {                                   // +1
        total = total - 5;
    } else if (region == "selva") {                                   // +1
        total = total + 15;
    }

    if (descuentoBase > 0) {                                          // +1
        if (descuentoBase > total * 0.5) {                            // +1, nivel 2
            descuentoBase = total * 0.5;
        }
        total = total - descuentoBase;
    }


    if (esVip) {                                                      // +1
        if (region == "sierra") {                                     // +1, nivel 2
            total = total - 3;
        }
    }
    return "Pedido procesado";
}


// ══════════════════════════════════════════════════════════════
// OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
// ══════════════════════════════════════════════════════════════
// Método:  procesarPedidoCompleto()
// CC       = 27
// CCE      = 27 + 2.0 + 1.0 + 2.0 + 0.0 = 32.0
// Clasificación CCE: Alta
//
// CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
// ══════════════════════════════════════════════════════════════
