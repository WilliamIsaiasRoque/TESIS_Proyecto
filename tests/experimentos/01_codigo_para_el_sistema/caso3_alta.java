public class EvaluadorCredito {

    public String evaluar(String tipoCliente, int edad, double ingreso, double deuda, int[] atrasos, boolean tieneAval) {
        int puntaje = 50;
        int graves = 0;
        if (tipoCliente == null) {
            return "DATOS INVALIDOS";
        }
        if (edad < 18) {
            return "MENOR DE EDAD";
        }
        if (ingreso <= 0) {
            return "SIN INGRESOS";
        }
        if (edad > 75) {
            puntaje = puntaje - 20;
        } else if (edad > 60) {
            puntaje = puntaje - 5;
        } else if (edad >= 25) {
            puntaje = puntaje + 10;
        }
        if (ingreso >= 8000) {
            puntaje = puntaje + 25;
        } else if (ingreso >= 4000) {
            puntaje = puntaje + 15;
        } else if (ingreso >= 2000) {
            puntaje = puntaje + 5;
        }
        double ratio = deuda / ingreso;
        if (ratio > 0.8) {
            puntaje = puntaje - 30;
        } else if (ratio > 0.5) {
            puntaje = puntaje - 15;
        } else if (ratio > 0.3) {
            puntaje = puntaje - 5;
        }
        for (int i = 0; i < atrasos.length; i++) {
            if (atrasos[i] > 0) {
                puntaje = puntaje - 2;
                if (atrasos[i] > 30) {
                    puntaje = puntaje - 5;
                    graves = graves + 1;
                    if (atrasos[i] > 90) {
                        puntaje = puntaje - 10;
                    }
                }
            }
        }
        if (graves > 2) {
            puntaje = puntaje - 20;
        } else if (graves > 0) {
            puntaje = puntaje - 8;
        }
        if (tieneAval) {
            puntaje = puntaje + 10;
            if (puntaje < 40) {
                puntaje = 40;
            }
        }
        if (tipoCliente.equals("PREMIUM")) {
            puntaje = puntaje + 10;
        } else if (tipoCliente.equals("REGULAR")) {
            puntaje = puntaje + 3;
        } else if (tipoCliente.equals("NUEVO")) {
            puntaje = puntaje - 3;
        }
        while (puntaje > 100) {
            puntaje = puntaje - 10;
        }
        String decision = "RECHAZADO";
        if (puntaje >= 70) {
            decision = "APROBADO";
        } else if (puntaje >= 50) {
            decision = "REVISION MANUAL";
        } else if (puntaje >= 30) {
            decision = "APROBADO CON GARANTIA";
        }
        return decision;
    }
}
