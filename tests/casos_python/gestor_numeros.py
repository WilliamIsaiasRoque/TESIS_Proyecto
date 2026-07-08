def contar_pares(lista):
    contador = 0
    for num in lista:
        if num % 2 == 0:
            contador += 1
    return contador

def contar_impares(lista):
    contador = 0
    for num in lista:
        if num % 2 != 0:
            contador += 1
    return contador

def calcular_promedio(lista):
    if len(lista) == 0:
        return 0
    suma = 0
    for num in lista:
        suma += num
    return suma / len(lista)

def obtener_min_max(lista):
    if len(lista) == 0:
        return "Lista vacía"
    menor = lista[0]
    mayor = lista[0]
    for num in lista:
        if num < menor:
            menor = num
        if num > mayor:
            mayor = num
    return f"Menor: {menor}, Mayor: {mayor}"

def ejecutar_menu(opcion, lista):
    if opcion == '1':
        return f"Pares: {contar_pares(lista)}"
    elif opcion == '2':
        return f"Impares: {contar_impares(lista)}"
    elif opcion == '3':
        return f"Promedio: {calcular_promedio(lista)}"
    elif opcion == '4':
        return obtener_min_max(lista)
    else:
        return -1

def llenar_lista_segura():
    lista = []
    try:
        tamano = int(input("Tamaño: "))
    except ValueError:
        tamano = 3
    for i in range(tamano):
        try:
            num = int(input(f"Elemento {i+1}: "))
            lista.append(num)
        except ValueError:
            lista.append(0)
    return lista
