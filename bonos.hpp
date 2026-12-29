#pragma once

// Precio de un bono de cupón fijo con rendimiento y, compuesto m veces al año.
double precio(double y, double nominal, double tasa_cupon, double anios, int m = 2);