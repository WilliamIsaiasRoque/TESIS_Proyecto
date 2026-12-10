fun evaluar(a: Int, b: Int, c: Int): Int {
    if (a > b) {
        return 1
    }
    for (i in 0 until c) {
        if (i == 2) {
            return 2
        }
    }
    return 0
}

fun sumar(a: Int, b: Int): Int {
    return a + b
}
