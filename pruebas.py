import numpy as np
import bonos

N, c, T, y = 100, 0.08, 10, 0.09
p = bonos.precio(y, N, c, T)
h = 1e-5
d1 = (bonos.precio(y + h, N, c, T) - bonos.precio(y - h, N, c, T)) / (2 * h)
d2 = (bonos.precio(y + h, N, c, T) - 2 * p + bonos.precio(y - h, N, c, T)) / h**2

assert abs(bonos.precio(c, N, c, T) - N) < 1e-9                         # y = c  =>  P = N
assert abs(bonos.rendimiento(p, N, c, T) - y) < 1e-9                    # inversa de precio
assert abs(bonos.duracion_macaulay(y, N, 0.0, T) - T) < 1e-9            # cupón cero: D = T
assert abs(-d1 / p - bonos.duracion_modificada(y, N, c, T)) < 1e-6      # D_mod = -P'/P
assert abs(d2 / p - bonos.convexidad(y, N, c, T)) < 1e-4                # C = P''/P
plazos = np.array([0.5, 1, 2, 5, 10])
assert abs(bonos.precio_con_curva(plazos, np.full(5, y), N, c, T) - p) < 1e-9   # curva plana

print("Todas las pruebas pasaron.")