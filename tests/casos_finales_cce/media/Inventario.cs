// Inventario.cs — Caso de prueba MEDIA (C#)

public class Inventario
{
    public string ProcesarPedido(string producto, int cantidad, double precio,
        string cliente, string metodoPago, bool esUrgente, int prioridad)
    {
        if (string.IsNullOrEmpty(producto)) return "Error: producto";     // +1
        if (cantidad <= 0) return "Error: cantidad";                     // +1
        if (precio < 0) return "Error: precio";                          // +1
        if (string.IsNullOrEmpty(cliente)) return "Error: cliente";      // +1
        if (prioridad < 0) return "Error: prioridad";                    // +1

        double total = precio * cantidad;

        if (metodoPago == "tarjeta")                                     // +1
        {
            if (total > 1000)                                            // +1, nivel 2
            {
                if (esUrgente)                                           // +1, nivel 3
                {
                    if (prioridad > 5)                                   // +1, nivel 4
                    {
                        if (cantidad > 10)                               // +1, nivel 5
                        {
                            total = total * 1.05;
                        }
                    }
                }
            }
        }
        else if (metodoPago == "efectivo")                                // +1
        {
            total = total * 0.98;
        }
        else if (metodoPago == "transferencia")                          // +1
        {
            total = total * 0.99;
        }

        foreach (var item in new[] {1, 2, 3})                            // +1
        {
            if (prioridad > item)                                        // +1, nivel 2
            {
                total = total - 1;
            }
        }

        if (cliente.Length > 20)                                         // +1
        {
            total = total + 5;
        }

        return "Pedido procesado: " + total;
    }
}


// ══════════════════════════════════════════════════════════════
// OUTPUT ESPERADO DEL SISTEMA (verificado con el pipeline real)
// ══════════════════════════════════════════════════════════════
// Método:  ProcesarPedido()
// CC       = 16
// CCE      = 16 + 2.5 + 1.0 + 1.0 + 0.0 = 20.5
// Clasificación CCE: Moderada
//
// CCE = CC_base + P_anidamiento + P_longitud + P_parametros + P_recursividad
// ══════════════════════════════════════════════════════════════
