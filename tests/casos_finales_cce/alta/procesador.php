<?php
// procesador.php — Caso de prueba ALTA (PHP)

function evaluarBeca($promedio, $ingresoFamiliar, $numHermanos,
    $tipoColegio, $region, $tieneDiscapacidad, $anioIngreso,
    $carrera, $mantieneNota) {

    if ($promedio < 0) return "Error: promedio";                     // +1
    if ($ingresoFamiliar < 0) return "Error: ingreso";                // +1
    if ($numHermanos < 0) return "Error: hermanos";                  // +1
    if ($anioIngreso < 2000) return "Error: anio";                   // +1
    if (empty($carrera)) return "Error: carrera";                    // +1
    if ($promedio > 20) return "Error: promedio invalido";           // +1
    if ($anioIngreso > 2030) return "Error: anio invalido";          // +1

    if ($promedio >= 16) {                                            // +1
        if ($ingresoFamiliar < 2000) {                                // +1, nivel 2
            if ($numHermanos >= 2) {                                  // +1, nivel 3
                if ($tipoColegio == "publico") {                     // +1, nivel 4
                    if ($region == "rural" || $tieneDiscapacidad) {  // +1, nivel 5
                        return "Beca integral";
                    }
                }
            }
        }
    } else if ($promedio >= 14) {                                    // +1
        if ($ingresoFamiliar < 3000) {                                // +1, nivel 2
            if ($tieneDiscapacidad) {                                 // +1, nivel 3
                if ($numHermanos >= 1) {                              // +1, nivel 4
                    return "Beca parcial especial";
                }
            }
        }
    } else if ($promedio >= 12) {                                    // +1
        if ($region == "rural") {                                     // +1, nivel 2
            if ($tipoColegio == "publico") {                          // +1, nivel 3
                return "Beca rural";
            }
        }
    } else if ($promedio >= 10) {                                    // +1
        return "No califica por promedio bajo";
    }

    if ($mantieneNota) {                                              // +1
        if ($anioIngreso > 2020) {                                    // +1, nivel 2
            return "Beca renovable";
        }
    }


    if ($carrera == "medicina") {                                     // +1
        if ($promedio >= 15) {                                        // +1, nivel 2
            return "Beca especial medicina";
        }
    }
    if ($ingresoFamiliar < 500) {                                     // +1
        return "Beca total por extrema pobreza";
    }
    return "No califica";
}


// ══════════════════════════════════════════════════════════════
// OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
// ══════════════════════════════════════════════════════════════
// Método:  evaluarBeca()
// CC       = 26
// CCE      = 26 + 2.0 + 1.0 + 2.0 + 0.0 = 31.0
// Clasificación CCE: Alta
//
// CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
// ══════════════════════════════════════════════════════════════
?>
