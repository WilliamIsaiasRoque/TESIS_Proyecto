func evaluar(a: Int, b: Int, c: Int) -> Int {
    if a > b {
        return 1
    }
    for i in 0..<c {
        if i == 2 {
            return 2
        }
    }
    return 0
}

func sumar(a: Int, b: Int) -> Int {
    return a + b
}
