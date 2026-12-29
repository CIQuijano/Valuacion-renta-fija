"""Modelo de Vasicek: dr = a (b - r) dt + sigma dW."""
import numpy as np
import bonos

def media_y_desv(t, r0, a, b, sigma):
    """Media y desviación estándar de r_t."""
    media = b + (r0 - b) * np.exp(-a * t)
    desv = sigma * np.sqrt((1 - np.exp(-2 * a * t)) / (2 * a))
    return media, desv

def simular(r0, a, b, sigma, T, n_pasos, n_tray, rng):
    """Simula n_tray trayectorias en [0, T]. Devuelve r_T y la integral de r."""
    dt = T / n_pasos
    e = np.exp(-a * dt)
    desv = sigma * np.sqrt((1 - e**2) / (2 * a))
    r = np.full(n_tray, float(r0))
    integral = np.zeros(n_tray)
    for _ in range(n_pasos):
        r_nueva = b + (r - b) * e + desv * rng.standard_normal(n_tray)
        integral += 0.5 * (r + r_nueva) * dt
        r = r_nueva
    return r, integral

def precio_cero(T, r0, a, b, sigma):
    """P(0, T): valor hoy de 1 peso en T, con la fórmula cerrada."""
    B = (1 - np.exp(-a * T)) / a
    ln_A = (b - sigma**2 / (2 * a**2)) * (B - T) - sigma**2 * B**2 / (4 * a)
    return np.exp(ln_A - B * r0)

def precio_cero_mc(T, r0, a, b, sigma, n_pasos, n_tray, semilla=0):
    """Estimación Monte Carlo de P(0, T) y su error estándar."""
    rng = np.random.default_rng(semilla)
    _, integral = simular(r0, a, b, sigma, T, n_pasos, n_tray, rng)
    descuentos = np.exp(-integral)
    return descuentos.mean(), descuentos.std(ddof=1) / np.sqrt(n_tray)

def tasa_cero(T, r0, a, b, sigma):
    """Tasa cero con composición continua: z(T) = -ln P(0, T) / T."""
    return -np.log(precio_cero(T, r0, a, b, sigma)) / T


def precio_bono(nominal, tasa_cupon, anios, m, r0, a, b, sigma):
    """Bono con cupones: cada pago por el P(0, t_k) de su fecha."""
    tiempos, pagos = bonos.flujos(nominal, tasa_cupon, anios, m)
    return float(np.sum(pagos * precio_cero(tiempos, r0, a, b, sigma)))