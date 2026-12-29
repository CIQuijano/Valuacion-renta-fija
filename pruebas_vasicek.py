import numpy as np
import vasicek as v

r0, a, b, sigma, T = 0.07, 0.3, 0.10, 0.02, 10
p = v.precio_cero(T, r0, a, b, sigma)

# Sin volatilidad y con r0 = b, la tasa es constante: P = exp(-b T).
assert abs(v.precio_cero(T, b, a, b, 0.0) - np.exp(-b * T)) < 1e-12

# La media y la desviación simuladas coinciden con las fórmulas.
rng = np.random.default_rng(0)
r_T, _ = v.simular(r0, a, b, sigma, T, 120, 100_000, rng)
media, desv = v.media_y_desv(T, r0, a, b, sigma)
assert abs(r_T.mean() - media) < 3 * desv / np.sqrt(100_000)
assert abs(r_T.std(ddof=1) - desv) < 0.01 * desv

# Monte Carlo coincide con la fórmula cerrada dentro de 3 errores estándar.
est, ee = v.precio_cero_mc(T, r0, a, b, sigma, 120, 100_000)
assert abs(est - p) < 3 * ee

# Sin volatilidad, el error de discretización cae 4 veces al duplicar los pasos.
p0 = v.precio_cero(T, r0, a, b, 0.0)
e1 = abs(v.precio_cero_mc(T, r0, a, b, 0.0, 20, 2)[0] - p0)
e2 = abs(v.precio_cero_mc(T, r0, a, b, 0.0, 40, 2)[0] - p0)
assert 3.9 < e1 / e2 < 4.1

# Un bono con un solo pago de 1 en T vale P(0, T).
assert abs(v.precio_bono(1, 0.0, T, 1, r0, a, b, sigma) - p) < 1e-12

print("Todas las pruebas pasaron.")