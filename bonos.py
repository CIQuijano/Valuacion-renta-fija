import numpy as np

def flujos(nominal, tasa_cupon, anios, m=2):
    """Tiempos t_k (en años) y pagos CF_k."""
    n = round(anios * m)
    tiempos = np.arange(1, n + 1) / m
    pagos = np.full(n, nominal * tasa_cupon / m)
    pagos[-1] += nominal
    return tiempos, pagos

def precio(y, nominal, tasa_cupon, anios, m=2):
    """P(y)."""
    tiempos, pagos = flujos(nominal, tasa_cupon, anios, m)
    return float(np.sum(pagos * (1 + y / m) ** (-m * tiempos)))

def rendimiento(precio_mercado, nominal, tasa_cupon, anios, m=2, tol=1e-10):
    """Solución de P(y) = precio_mercado en [0, 1], por bisección."""
    a, b = 0.0, 1.0
    fa = precio(a, nominal, tasa_cupon, anios, m) - precio_mercado
    fb = precio(b, nominal, tasa_cupon, anios, m) - precio_mercado
    if fa * fb > 0:
        raise ValueError("No hay solución en [0, 1].")
    while b - a > tol:
        medio = (a + b) / 2
        f_medio = precio(medio, nominal, tasa_cupon, anios, m) - precio_mercado
        if fa * f_medio <= 0:
            b = medio
        else:
            a, fa = medio, f_medio
    return (a + b) / 2

def duracion_macaulay(y, nominal, tasa_cupon, anios, m=2):
    tiempos, pagos = flujos(nominal, tasa_cupon, anios, m)
    vp = pagos * (1 + y / m) ** (-m * tiempos)
    return float(np.sum(tiempos * vp) / np.sum(vp))

def duracion_modificada(y, nominal, tasa_cupon, anios, m=2):
    return duracion_macaulay(y, nominal, tasa_cupon, anios, m) / (1 + y / m)

def convexidad(y, nominal, tasa_cupon, anios, m=2):
    tiempos, pagos = flujos(nominal, tasa_cupon, anios, m)
    k = m * tiempos
    vp = pagos * (1 + y / m) ** (-k)
    return float(np.sum(k * (k + 1) * vp) / (m**2 * (1 + y / m) ** 2 * np.sum(vp)))

def precio_con_curva(plazos, tasas, nominal, tasa_cupon, anios, m=2):
    """Precio con la tasa cero de cada plazo, interpolada linealmente."""
    tiempos, pagos = flujos(nominal, tasa_cupon, anios, m)
    z = np.interp(tiempos, plazos, tasas)
    return float(np.sum(pagos * (1 + z / m) ** (-m * tiempos)))