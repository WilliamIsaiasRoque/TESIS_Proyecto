class Prueba {
    int Evaluar(int a, int b, int c) {
        if (a > b) {
            return 1;
        }
        for (int i = 0; i < c; i++) {
            if (i == 2) {
                return 2;
            }
        }
        return 0;
    }

    int Sumar(int a, int b) {
        return a + b;
    }
}
