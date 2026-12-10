package main

func evaluar(a int, b int, c int) int {
	if a > b {
		return 1
	}
	for i := 0; i < c; i++ {
		if i == 2 {
			return 2
		}
	}
	return 0
}

func sumar(a int, b int) int {
	return a + b
}
