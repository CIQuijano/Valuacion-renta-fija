import numpy as np
import portafolio as pf

mu, D, Sigma = pf.ejemplo()
uno = np.ones(3)

# Ejemplo a mano de dos activos.
Sigma2 = np.array([[0.0004, 0.0002], [0.0002, 0.0016]])
assert np.allclose(pf.minima_varianza(Sigma2), [0.875, 0.125])

# Ningún portafolio cercano tiene menos varianza que el de mínima varianza.
w_min = pf.minima_varianza(Sigma)
rng = np.random.default_rng(0)
for _ in range(1000):
    d = rng.normal(size=3)
    d -= d.mean()  # la perturbación suma cero: los pesos siguen sumando 1
    w = w_min + 0.01 * d
    assert w @ Sigma @ w >= w_min @ Sigma @ w_min

# La frontera cumple las dos restricciones.
for m in [0.0800, 0.0825, 0.0850, 0.0875, 0.0900]:
    w = pf.frontera(m, mu, Sigma)
    assert abs(w.sum() - 1) < 1e-10
    assert abs(w @ mu - m) < 1e-10

# En m = B/A, la frontera coincide con el portafolio de mínima varianza.
A = uno @ np.linalg.solve(Sigma, uno)
B = uno @ np.linalg.solve(Sigma, mu)
assert np.allclose(pf.frontera(B / A, mu, Sigma), w_min)

# El optimizador reproduce la fórmula cuando se permiten ventas en corto.
for m in [0.0800, 0.0825, 0.0850, 0.0875, 0.0900]:
    w_formula = pf.frontera(m, mu, Sigma)
    w_numerico = pf.frontera_numerica(m, mu, Sigma, permitir_cortos=True)
    assert np.abs(w_numerico - w_formula).max() < 1e-5

# Sin ventas en corto: pesos no negativos y varianza nunca menor que la de la fórmula.
for m in [0.0800, 0.0825, 0.0850, 0.0875, 0.0900]:
    w_formula = pf.frontera(m, mu, Sigma)
    w_sin = pf.frontera_numerica(m, mu, Sigma)
    assert w_sin.min() > -1e-9
    assert w_sin @ Sigma @ w_sin >= w_formula @ Sigma @ w_formula - 1e-12

print("Todas las pruebas pasaron.")