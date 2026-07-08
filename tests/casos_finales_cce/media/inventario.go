// inventario.go — Caso de prueba MEDIA (Go)

package main

func procesarPedido(producto string, cantidad int, precio float64,
	cliente string, metodoPago string, esUrgente bool, prioridad int) string {

	if producto == "" {                     // +1
		return "Error: producto"
	}
	if cantidad <= 0 {                       // +1
		return "Error: cantidad"
	}
	if precio < 0 {                          // +1
		return "Error: precio"
	}
	if cliente == "" {                       // +1
		return "Error: cliente"
	}
	if prioridad < 0 {                       // +1
		return "Error: prioridad"
	}

	total := precio * float64(cantidad)

	if metodoPago == "tarjeta" {             // +1
		if total > 1000 {                    // +1, nivel 2
			if esUrgente {                    // +1, nivel 3
				if prioridad > 5 {             // +1, nivel 4
					if cantidad > 10 {           // +1, nivel 5
						total = total * 1.05
					}
				}
			}
		}
	}

	for i := 0; i < prioridad; i++ {         // +1
		if i > 2 {                            // +1, nivel 2
			total = total - 1
		}
	}

	if len(cliente) > 20 {                   // +1
		total = total + 5
	}

	return "Pedido procesado"
}


// ══════════════════════════════════════════════════════════════
// OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
// ══════════════════════════════════════════════════════════════
// Método:  procesarPedido()
// CC       = 14
// CCE      = 14 + 2.0 + 1.0 + 1.0 + 0.0 = 18.0
// Clasificación CCE: Moderada
//
// CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
// ══════════════════════════════════════════════════════════════
