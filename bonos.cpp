#include "bonos.hpp"

#include <cmath>

double precio(double y, double nominal, double tasa_cupon, double anios, int m) {
    const int n = static_cast<int>(std::lround(anios * m));
    const double cupon = nominal * tasa_cupon / m;
    double suma = 0.0;
    for (int k = 1; k <= n; ++k) {
        suma += cupon * std::pow(1.0 + y / m, -k);
    }
    return suma + nominal * std::pow(1.0 + y / m, -n);
}