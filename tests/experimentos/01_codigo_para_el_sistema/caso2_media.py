def evaluar_estudiante(nombre, notas, asistencia, pagos_al_dia):
    if nombre == "":
        return "nombre invalido"
    suma = 0
    cantidad = 0
    aprobadas = 0
    destacadas = 0
    for nota in notas:
        if nota < 0:
            continue
        if nota > 20:
            continue
        suma = suma + nota
        cantidad = cantidad + 1
        if nota >= 11:
            aprobadas = aprobadas + 1
            if nota >= 18:
                destacadas = destacadas + 1
    try:
        promedio = suma / cantidad
    except ZeroDivisionError:
        return "sin notas"
    bonus = 0
    while asistencia > 90:
        bonus = bonus + 1
        asistencia = asistencia - 5
    promedio = promedio + bonus
    if asistencia < 70:
        resultado = "inhabilitado"
    elif promedio >= 18:
        resultado = "excelente"
    elif promedio >= 14:
        resultado = "bueno"
    elif promedio >= 11:
        resultado = "aprobado"
    else:
        resultado = "desaprobado"
    if not pagos_al_dia:
        if resultado == "excelente":
            resultado = "excelente (con deuda)"
        elif resultado == "bueno":
            resultado = "bueno (con deuda)"
    return resultado
