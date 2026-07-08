// GestorCredito.java — Caso de prueba ALTA (Java)

public class GestorCredito {

    public String evaluarSolicitud(String nombre, int edad, double ingresos,
            double deudas, String historial, String tipoContrato,
            int aniosLaborales, double montoSolicitado, int plazoMeses,
            boolean tieneGarantia) {

        if (nombre == null || nombre.isEmpty()) return "Error: nombre";        // +1
        if (edad < 18) return "Error: edad";                                  // +1
        if (edad > 75) return "Error: edad maxima";                           // +1
        if (ingresos <= 0) return "Error: ingresos";                          // +1
        if (deudas < 0) return "Error: deudas";                               // +1
        if (montoSolicitado <= 0) return "Error: monto";                      // +1
        if (plazoMeses <= 0) return "Error: plazo";                          // +1
        if (aniosLaborales < 0) return "Error: anios";                       // +1
        if (montoSolicitado > 500000) return "Error: monto excede limite";  // +1
        if (plazoMeses > 120) return "Error: plazo excede limite";          // +1

        double capacidadPago = ingresos - deudas;

        if (historial.equals("excelente")) {                                 // +1
            if (capacidadPago > 0) {                                          // +1, nivel 2
                if (montoSolicitado < ingresos * 10) {                       // +1, nivel 3
                    if (plazoMeses <= 60) {                                   // +1, nivel 4
                        if (tieneGarantia || montoSolicitado < 10000) {      // +1, nivel 5
                            return "Aprobado preferencial";
                        }
                    }
                }
            }
        } else if (historial.equals("bueno")) {                              // +1
            if (capacidadPago > 500) {                                       // +1, nivel 2
                if (tieneGarantia) {                                          // +1, nivel 3
                    if (aniosLaborales >= 1) {                                // +1, nivel 4
                        return "Aprobado con garantia";
                    }
                }
            }
        } else if (historial.equals("regular")) {                            // +1
            if (aniosLaborales >= 3) {                                       // +1, nivel 2
                if (tieneGarantia && capacidadPago > 1000) {                 // +1, nivel 3
                    return "Aprobado condicional";
                }
            }
        } else if (historial.equals("malo")) {                               // +1
            return "Rechazado por historial";
        }

        if (tipoContrato.equals("indefinido")) {                             // +1
            if (aniosLaborales >= 2) {                                       // +1, nivel 2
                return "Revision manual favorable";
            }
        } else if (tipoContrato.equals("temporal")) {                        // +1
            if (aniosLaborales >= 5) {                                       // +1, nivel 2
                return "Revision manual con aval";
            }
            return "Requiere aval";
        } else if (tipoContrato.equals("practicas")) {                       // +1
            return "Rechazado por tipo de contrato";
        }

        return "Rechazado";
    }
}


// ══════════════════════════════════════════════════════════════
// OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
// ══════════════════════════════════════════════════════════════
// Método:  evaluarSolicitud()
// CC       = 29
// CCE      = 29 + 2.5 + 1.0 + 2.0 + 0.0 = 34.5
// Clasificación CCE: Alta
//
// CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
// ══════════════════════════════════════════════════════════════
