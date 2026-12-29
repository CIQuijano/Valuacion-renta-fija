"""Resultados del modelo de Vasicek con los parámetros del ejemplo."""
import numpy as np
import vasicek as v

r0, a, b, sigma, T = 0.07, 0.3, 0.10, 0.02, 10
N_PASOS = 120

print("Modelo de Vasicek: dr = a (b - r) dt + sigma dW")
print(f"Parámetros: r0 = {r0}, a = {a}, b = {b}, sigma = {sigma}, T = {T} años")

print(f"\n1. Tasa corta en T = {T}: fórmula contra simulación")
media, desv = v.media_y_desv(T, r0, a, b, sigma)
rng = np.random.default_rng(0)
r_T, _ = v.simular(r0, a, b, sigma, T, N_PASOS, 100_000, rng)
print(f"{'':34}{'Media':>9}{'Desv. estándar':>17}")
print(f"{'Fórmula':34}{media:9.5f}{desv:17.5f}")
print(f"{'Simulación, 100,000 trayectorias':34}{r_T.mean():9.5f}{r_T.std(ddof=1):17.5f}")

print(f"\n2. P(0,T): valor hoy de 1 peso pagado en T = {T}")
p = v.precio_cero(T, r0, a, b, sigma)
print(f"Fórmula cerrada: {p:.6f}")
print(f"Monte Carlo con {N_PASOS} pasos:")
print(f"{'Trayectorias':>12}{'Estimación':>13}{'Error estándar':>17}"
      f"{'Estimación - fórmula':>23}{'En errores estándar':>22}")
for n_tray in [1_000, 10_000, 100_000, 400_000]:
    est, ee = v.precio_cero_mc(T, r0, a, b, sigma, N_PASOS, n_tray)
    print(f"{n_tray:12,d}{est:13.6f}{ee:17.6f}{est - p:23.6f}{(est - p) / ee:22.2f}")
print("Si la simulación es correcta, la última columna queda entre -2 y 2 "
      "cerca de 95 % de las veces.")

print("\n3. Error de discretización (con sigma = 0, para aislarlo del azar)")
p0 = v.precio_cero(T, r0, a, b, 0.0)
print(f"{'Pasos':>12}{'Estimación - fórmula':>23}")
for n_pasos in [10, 20, 40, 80]:
    est, _ = v.precio_cero_mc(T, r0, a, b, 0.0, n_pasos, 2)
    print(f"{n_pasos:12d}{est - p0:23.2e}")
print("Al duplicar los pasos, el error se divide entre 4.")

print("\n4. Curva cero del modelo (composición continua)")
print(f"{'Plazo (años)':>12}{'Tasa cero':>12}")
for plazo in [0.5, 1, 2, 5, 10]:
    print(f"{plazo:12.1f}{v.tasa_cero(plazo, r0, a, b, sigma):12.5f}")

print("\n5. Bono de nominal 100, cupón de 8 % anual pagado cada semestre, 10 años")
print(f"Precio con la curva del modelo: {v.precio_bono(100, 0.08, 10, 2, r0, a, b, sigma):.4f}")