import numpy as np
import bonos

N, c, T, y = 100, 0.08, 10, 0.09

p = bonos.precio(y, N, c, T)
dmod = bonos.duracion_modificada(y, N, c, T)
conv = bonos.convexidad(y, N, c, T)

print(f"precio       {p:.4f}  {bonos.precio(0.08, N, c, T):.4f}  {bonos.precio(0.07, N, c, T):.4f}")
print(f"rendimiento  {bonos.rendimiento(p, N, c, T):.6f}  {bonos.rendimiento(95, N, c, T):.6f}")
print(f"duración     {bonos.duracion_macaulay(y, N, c, T):.4f}  {dmod:.4f}  {bonos.duracion_macaulay(y, N, 0.0, T):.4f}")
print(f"convexidad   {conv:.4f}")

for d in [0.0001, 0.001, 0.01, -0.01, 0.02]:
    exacto = bonos.precio(y + d, N, c, T) - p
    orden1 = -dmod * p * d
    orden2 = orden1 + 0.5 * conv * p * d**2
    print(f"{d:8.4f} {exacto:9.4f} {orden1:9.4f} {orden2:9.4f}")

plazos = np.array([0.5, 1, 2, 5, 10])
tasas = np.array([0.07, 0.075, 0.08, 0.088, 0.095])
pc = bonos.precio_con_curva(plazos, tasas, N, c, T)
print(f"curva        {bonos.precio_con_curva(plazos, np.full(5, y), N, c, T):.4f}  {pc:.4f}  {bonos.rendimiento(pc, N, c, T):.6f}")