#include <iomanip>
#include <iostream>

#include "bonos.hpp"

// Lee un bono por línea: y nominal tasa_cupon anios m. Escribe su precio.
int main() {
    double y, nominal, tasa_cupon, anios;
    int m;
    std::cout << std::setprecision(17);
    while (std::cin >> y >> nominal >> tasa_cupon >> anios >> m) {
        std::cout << precio(y, nominal, tasa_cupon, anios, m) << "\n";
    }
    return 0;
}