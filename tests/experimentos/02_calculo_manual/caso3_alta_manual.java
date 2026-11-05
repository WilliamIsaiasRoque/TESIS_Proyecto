// complejidad es 32.5

public class EvaluadorCredito {

    public String evaluar(String tipoCliente, int edad, double ingreso, double deuda, int[] atrasos, boolean tieneAval) {
        int puntaje = 50;
        int graves = 0;
        if (tipoCliente == null) {                    // 1 (nivel 1)
            return "DATOS INVALIDOS";
        }
        if (edad < 18) {                              // 1 (nivel 1)
            return "MENOR DE EDAD";
        }
        if (ingreso <= 0) {                           // 1 (nivel 1)
            return "SIN INGRESOS";
        }
        if (edad > 75) {                              // 1 (nivel 1)
            puntaje = puntaje - 20;
        } else if (edad > 60) {                       // 1 (nivel 1)
            puntaje = puntaje - 5;
        } else if (edad >= 25) {                      // 1 (nivel 1)
            puntaje = puntaje + 10;
        }
        if (ingreso >= 8000) {                        // 1 (nivel 1)
            puntaje = puntaje + 25;
        } else if (ingreso >= 4000) {                 // 1 (nivel 1)
            puntaje = puntaje + 15;
        } else if (ingreso >= 2000) {                 // 1 (nivel 1)
            puntaje = puntaje + 5;
        }
        double ratio = deuda / ingreso;
        if (ratio > 0.8) {                            // 1 (nivel 1)
            puntaje = puntaje - 30;
        } else if (ratio > 0.5) {                     // 1 (nivel 1)
            puntaje = puntaje - 15;
        } else if (ratio > 0.3) {                     // 1 (nivel 1)
            puntaje = puntaje - 5;
        }
        for (int i = 0; i < atrasos.length; i++) {    // 1 (nivel 1)
            if (atrasos[i] > 0) {                     // 1 (nivel 2)
                puntaje = puntaje - 2;
                if (atrasos[i] > 30) {                // 1 (nivel 3)
                    puntaje = puntaje - 5;
                    graves = graves + 1;
                    if (atrasos[i] > 90) {            // 1 (nivel 4, maximo)
                        puntaje = puntaje - 10;
                    }
                }
            }
        }
        if (graves > 2) {                             // 1 (nivel 1)
            puntaje = puntaje - 20;
        } else if (graves > 0) {                      // 1 (nivel 1)
            puntaje = puntaje - 8;
        }
        if (tieneAval) {                              // 1 (nivel 1)
            puntaje = puntaje + 10;
            if (puntaje < 40) {                       // 1 (nivel 2)
                puntaje = 40;
            }
        }
        if (tipoCliente.equals("PREMIUM")) {          // 1 (nivel 1)
            puntaje = puntaje + 10;
        } else if (tipoCliente.equals("REGULAR")) {   // 1 (nivel 1)
            puntaje = puntaje + 3;
        } else if (tipoCliente.equals("NUEVO")) {     // 1 (nivel 1)
            puntaje = puntaje - 3;
        }
        while (puntaje > 100) {                       // 1 (nivel 1)
            puntaje = puntaje - 10;
        }
        String decision = "RECHAZADO";
        if (puntaje >= 70) {                          // 1 (nivel 1)
            decision = "APROBADO";
        } else if (puntaje >= 50) {                   // 1 (nivel 1)
            decision = "REVISION MANUAL";
        } else if (puntaje >= 30) {                   // 1 (nivel 1)
            decision = "APROBADO CON GARANTIA";
        }
        return decision;
    }
}

// suma de todas las instrucciones de control = 27
// complejidad base =                           1
// anidamiento nivel (4) =                      1.5
//   nivel maximo 4: for > if > if > if (bloque de atrasos)
// cantidad de lineas es 76 (51-100) =          2
// cantidad de parametros (6) =                 1
// recursividad =                               0
// suma total 32.5
