
# complejidad es 18.5

def evaluar_estudiante(nombre, notas, asistencia, pagos_al_dia):   
    if nombre == "":                                               # 1
        return "nombre invalido"
    suma = 0
    cantidad = 0
    aprobadas = 0
    destacadas = 0
    for nota in notas:                                             # 1
        if nota < 0:                                                # 1
            continue        
        if nota > 20:                                               # 1
            continue
        suma = suma + nota
        cantidad = cantidad + 1
        if nota >= 11:                                              # 1
            aprobadas = aprobadas + 1
            if nota >= 18:                                          # 1
                destacadas = destacadas + 1
    try:                                                            # 1
        promedio = suma / cantidad
    except ZeroDivisionError:
        return "sin notas"
    bonus = 0
    while asistencia > 90:                                          # 1
        bonus = bonus + 1
        asistencia = asistencia - 5
    promedio = promedio + bonus
    if asistencia < 70:                                             # 1
        resultado = "inhabilitado"
    elif promedio >= 18:                                            # 1
        resultado = "excelente"
    elif promedio >= 14:                                            # 1
        resultado = "bueno"
    elif promedio >= 11:                                            # 1
        resultado = "aprobado"
    else:
        resultado = "desaprobado"
    if not pagos_al_dia:                                            # 1
        if resultado == "excelente":                                # 1
            resultado = "excelente (con deuda)"
        elif resultado == "bueno":                                  # 1
            resultado = "bueno (con deuda)"
    return resultado

# suma de todas las instrucciones de control = 15
# complejidad base =                            1
# anidamiento nivel (3) =                       1
# cantidad de lineas es +40 =                   1
# cantidad de parametros (4) =                  0.5
# recursividad =                                0
# suma total 18.5