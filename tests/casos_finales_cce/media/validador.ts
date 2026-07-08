// validador.ts — Caso de prueba MEDIA (TypeScript)

function validarFormulario(nombre: string, edad: number, email: string,
    telefono: string, pais: string, aceptaTerminos: boolean): string {

    if (!nombre) return "Error: nombre";                    // +1
    if (edad < 18) return "Error: edad";                    // +1
    if (!email.includes("@")) return "Error: email";        // +1
    if (telefono.length < 7) return "Error: telefono";       // +1
    if (edad > 100) return "Error: edad maxima";             // +1

    if (pais === "PE") {                                     // +1
        if (edad > 65) {                                     // +1, nivel 2
            if (!aceptaTerminos) {                           // +1, nivel 3
                if (telefono.length > 9) {                   // +1, nivel 4
                    if (email.length > 30) {                 // +1, nivel 5
                        return "Error: terminos requeridos";
                    }
                }
            }
        }
    }

    for (let i = 0; i < 3; i++) {                            // +1
        if (telefono[i] === "0") {                           // +1, nivel 2
            return "Error: formato telefono";
        }
    }

    if (nombre.length > 50) {                                // +1
        return "Error: nombre muy largo";
    }

    return "Formulario válido";
}


// ══════════════════════════════════════════════════════════════
// OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
// ══════════════════════════════════════════════════════════════
// Método:  validarFormulario()
// CC       = 14
// CCE      = 14 + 2.0 + 0.0 + 1.0 + 0.0 = 17.0
// Clasificación CCE: Moderada
//
// CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
// ══════════════════════════════════════════════════════════════
