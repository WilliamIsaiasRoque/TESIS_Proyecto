#include <iostream>
using namespace std;

// peso de 1 = 1 base
int sumar(int a, int b) {
    return a + b;
}

// peso de 2 = 1 base + 1 control
bool esPar(int n) {
    if (n % 2 == 0) {
        return true;
    }
    return false;
}

// peso de 3.5 = 1 base + 2 controles + 0.5 por parametros
int maximo(int a, int b, int c) {
    int mayor = a;
    if (b > mayor) {
        mayor = b;
    }
    if (c > mayor) {
        mayor = c;
    }
    return mayor;
}

// peso  de 2 = 1 base + 1 control
int sumarHasta(int n) {
    int total = 0;
    for (int i = 1; i <= n; i++) {
        total = total + i;
    }
    return total;
}

// peso de 3.5 = 1 base + 2 controles + 0.5 por anidamiento
int contarPares(int limite) {
    int cuenta = 0;
    for (int i = 1; i <= limite; i++) {
        if (esPar(i)) {
            cuenta = cuenta + 1;
        }
    }
    return cuenta;
}

// peso de 3 = 1 base + 1 control + 1 por recursion
int factorial(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * factorial(n - 1);
}

// peso de 1 = 1 base
int main() {
    cout << "Suma: " << sumar(2, 3) << endl;
    cout << "Maximo: " << maximo(4, 9, 6) << endl;
    cout << "Pares hasta 10: " << contarPares(10) << endl;
    cout << "Factorial de 5: " << factorial(5) << endl;
    return 0;
}

// peso total = 1 + 2 + 3.5 + 2 + 3.5 + 3 + 1 = 16