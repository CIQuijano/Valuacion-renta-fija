"""Optimización media-varianza de un portafolio de bonos."""
import numpy as np
from scipy.optimize import minimize

import bonos


def covarianza_bonos(duraciones, vol_tasas, correlacion):
    """Covarianza de los rendimientos: Sigma_ij = D_i D_j s_i s_j rho_ij."""
    vol = np.asarray(duraciones) * np.asarray(vol_tasas)
    return np.outer(vol, vol) * np.asarray(correlacion)


def ejemplo():
    """Datos del ejemplo: tres bonos de nominal 100 y cupón de 8 % semestral."""
    plazos = [2, 5, 10]
    mu = np.array([0.080, 0.085, 0.090])
    D = np.array([bonos.duracion_modificada(y, 100, 0.08, T, 2)
                  for y, T in zip(mu, plazos)])
    correlacion = np.array([[1.0, 0.9, 0.7],
                            [0.9, 1.0, 0.9],
                            [0.7, 0.9, 1.0]])
    Sigma = covarianza_bonos(D, [0.01, 0.01, 0.01], correlacion)
    return mu, D, Sigma

def rendimiento_y_riesgo(w, mu, Sigma):
    """Rendimiento esperado y desviación estándar del portafolio con pesos w."""
    return float(w @ mu), float(np.sqrt(w @ Sigma @ w))

def minima_varianza(Sigma):
    """Pesos del portafolio de mínima varianza."""
    x = np.linalg.solve(Sigma, np.ones(len(Sigma)))
    return x / x.sum()

def frontera(m, mu, Sigma):
    """Pesos de mínima varianza entre los portafolios con rendimiento esperado m."""
    uno = np.ones(len(mu))
    x1 = np.linalg.solve(Sigma, uno)
    x2 = np.linalg.solve(Sigma, mu)
    A, B, C = uno @ x1, uno @ x2, mu @ x2
    delta = A * C - B**2
    lam = (C - B * m) / delta
    gam = (A * m - B) / delta
    return lam * x1 + gam * x2

def frontera_numerica(m, mu, Sigma, permitir_cortos=False):
    """Lo mismo que frontera, con un optimizador. Sin cortos, exige w >= 0."""
    n = len(mu)
    restricciones = [
        {"type": "eq", "fun": lambda w: w.sum() - 1},
        {"type": "eq", "fun": lambda w: w @ mu - m},
    ]
    cotas = None if permitir_cortos else [(0, None)] * n
    res = minimize(lambda w: w @ Sigma @ w, np.full(n, 1 / n), method="SLSQP",
                   bounds=cotas, constraints=restricciones, tol=1e-12)
    if not res.success:
        raise RuntimeError(res.message)
    return res.x