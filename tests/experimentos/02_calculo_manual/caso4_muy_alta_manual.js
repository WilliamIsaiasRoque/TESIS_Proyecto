// complejidad es 58

function mensajeHttp(codigo) {
    if (codigo === 100) return "Continuar";                                      // 1 (nivel 1)
    else if (codigo === 101) return "Cambio de protocolo";                       // 1 (nivel 1)
    else if (codigo === 102) return "Procesando";                                // 1 (nivel 1)
    else if (codigo === 103) return "Pistas tempranas";                          // 1 (nivel 1)
    else if (codigo === 200) return "Correcto";                                  // 1 (nivel 1)
    else if (codigo === 201) return "Creado";                                    // 1 (nivel 1)
    else if (codigo === 202) return "Aceptado";                                  // 1 (nivel 1)
    else if (codigo === 203) return "Informacion no autoritativa";               // 1 (nivel 1)
    else if (codigo === 204) return "Sin contenido";                             // 1 (nivel 1)
    else if (codigo === 205) return "Restablecer contenido";                     // 1 (nivel 1)
    else if (codigo === 206) return "Contenido parcial";                         // 1 (nivel 1)
    else if (codigo === 207) return "Estado multiple";                           // 1 (nivel 1)
    else if (codigo === 300) return "Opciones multiples";                        // 1 (nivel 1)
    else if (codigo === 301) return "Movido permanentemente";                    // 1 (nivel 1)
    else if (codigo === 302) return "Encontrado";                                // 1 (nivel 1)
    else if (codigo === 303) return "Ver otro";                                  // 1 (nivel 1)
    else if (codigo === 304) return "No modificado";                             // 1 (nivel 1)
    else if (codigo === 305) return "Usar proxy";                                // 1 (nivel 1)
    else if (codigo === 307) return "Redireccion temporal";                      // 1 (nivel 1)
    else if (codigo === 308) return "Redireccion permanente";                    // 1 (nivel 1)
    else if (codigo === 400) return "Solicitud incorrecta";                      // 1 (nivel 1)
    else if (codigo === 401) return "No autorizado";                             // 1 (nivel 1)
    else if (codigo === 402) return "Pago requerido";                            // 1 (nivel 1)
    else if (codigo === 403) return "Prohibido";                                 // 1 (nivel 1)
    else if (codigo === 404) return "No encontrado";                             // 1 (nivel 1)
    else if (codigo === 405) return "Metodo no permitido";                       // 1 (nivel 1)
    else if (codigo === 406) return "No aceptable";                              // 1 (nivel 1)
    else if (codigo === 407) return "Autenticacion de proxy requerida";          // 1 (nivel 1)
    else if (codigo === 408) return "Tiempo de espera agotado";                  // 1 (nivel 1)
    else if (codigo === 409) return "Conflicto";                                 // 1 (nivel 1)
    else if (codigo === 410) return "Recurso eliminado";                         // 1 (nivel 1)
    else if (codigo === 411) return "Longitud requerida";                        // 1 (nivel 1)
    else if (codigo === 412) return "Precondicion fallida";                      // 1 (nivel 1)
    else if (codigo === 413) return "Contenido demasiado grande";                // 1 (nivel 1)
    else if (codigo === 414) return "URI demasiado larga";                       // 1 (nivel 1)
    else if (codigo === 415) return "Tipo de medio no soportado";                // 1 (nivel 1)
    else if (codigo === 416) return "Rango no satisfactorio";                    // 1 (nivel 1)
    else if (codigo === 417) return "Expectativa fallida";                       // 1 (nivel 1)
    else if (codigo === 418) return "Soy una tetera";                            // 1 (nivel 1)
    else if (codigo === 421) return "Solicitud mal dirigida";                    // 1 (nivel 1)
    else if (codigo === 422) return "Entidad no procesable";                     // 1 (nivel 1)
    else if (codigo === 423) return "Bloqueado";                                 // 1 (nivel 1)
    else if (codigo === 424) return "Dependencia fallida";                       // 1 (nivel 1)
    else if (codigo === 425) return "Demasiado temprano";                        // 1 (nivel 1)
    else if (codigo === 426) return "Se requiere actualizacion";                 // 1 (nivel 1)
    else if (codigo === 428) return "Precondicion requerida";                    // 1 (nivel 1)
    else if (codigo === 429) return "Demasiadas solicitudes";                    // 1 (nivel 1)
    else if (codigo === 431) return "Cabeceras demasiado grandes";               // 1 (nivel 1)
    else if (codigo === 451) return "No disponible por razones legales";         // 1 (nivel 1)
    else if (codigo === 500) return "Error interno del servidor";                // 1 (nivel 1)
    else if (codigo === 501) return "No implementado";                           // 1 (nivel 1)
    else if (codigo === 502) return "Puerta de enlace incorrecta";               // 1 (nivel 1)
    else if (codigo === 503) return "Servicio no disponible";                    // 1 (nivel 1)
    else if (codigo === 504) return "Tiempo de espera de la puerta de enlace";   // 1 (nivel 1)
    else if (codigo === 505) return "Version HTTP no soportada";                 // 1 (nivel 1)
    return "Codigo desconocido";
}

// suma de todas las instrucciones de control = 55
// complejidad base =                           1
// anidamiento nivel (1) =                      0
//   nivel maximo 1: cadena if / else if sin anidar
// cantidad de lineas es 57 (51-100) =          2
// cantidad de parametros (1) =                 0
// recursividad =                               0
// suma total 58
