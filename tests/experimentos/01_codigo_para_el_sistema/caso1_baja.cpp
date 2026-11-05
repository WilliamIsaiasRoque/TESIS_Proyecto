#include <iostream>
using namespace std;

int sumar(int a, int b) {
    return a + b;
}

bool esPar(int n) {
    if (n % 2 == 0) {
        return true;
    }
    return false;
}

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

int sumarHasta(int n) {
    int total = 0;
    for (int i = 1; i <= n; i++) {
        total = total + i;
    }
    return total;
}

int contarPares(int limite) {
    int cuenta = 0;
    for (int i = 1; i <= limite; i++) {
        if (esPar(i)) {
            cuenta = cuenta + 1;
        }
    }
    return cuenta;
}

int factorial(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * factorial(n - 1);
}

int main() {
    cout << "Suma: " << sumar(2, 3) << endl;
    cout << "Maximo: " << maximo(4, 9, 6) << endl;
    cout << "Pares hasta 10: " << contarPares(10) << endl;
    cout << "Factorial de 5: " << factorial(5) << endl;
    return 0;
}
