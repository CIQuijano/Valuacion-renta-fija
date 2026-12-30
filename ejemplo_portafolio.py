"""Resultados de la optimización del portafolio de tres bonos."""
import numpy as np
import portafolio as pf

mu, D, Sigma = pf.ejemplo()
nombres = ["A (2 años)", "B (5 años)", "C (10 años)"]

print("Portafolio de tres bonos: optimización media-varianza")

print("\n1. Datos de cada bono")
print(f"{'Bono':12}{'Rend. esperado':>16}{'Duración':>10}{'Volatilidad':>13}")
for nombre, mu_i, d_i, vol_i in zip(nombres, mu, D, np.sqrt(np.diag(Sigma))):
    print(f"{nombre:12}{mu_i:16.4f}{d_i:10.3f}{vol_i:13.4f}")

print("\n2. Portafolio de mínima varianza (con ventas en corto)")
w = pf.minima_varianza(Sigma)
rend, vol = pf.rendimiento_y_riesgo(w, mu, Sigma)
print(f"{'w_A':>9}{'w_B':>9}{'w_C':>9}{'Rend. esperado':>16}{'Volatilidad':>13}")
print(f"{w[0]:9.4f}{w[1]:9.4f}{w[2]:9.4f}{rend:16.4f}{vol:13.4f}")

print("\n3. Frontera: menor volatilidad para cada rendimiento objetivo")
print(f"{'':10}{'Con ventas en corto':>36}   {'Sin ventas en corto':>36}")
columnas = f"{'w_A':>9}{'w_B':>9}{'w_C':>9}{'Volat.':>9}"
print(f"{'Objetivo':>10}{columnas}   {columnas}")
dif_max = 0.0
for m in [0.0800, 0.0825, 0.0850, 0.0875, 0.0900]:
    w_formula = pf.frontera(m, mu, Sigma)
    w_numerico = pf.frontera_numerica(m, mu, Sigma, permitir_cortos=True)
    w_sin = pf.frontera_numerica(m, mu, Sigma)
    dif_max = max(dif_max, np.abs(w_numerico - w_formula).max())
    fila = f"{m:10.4f}"
    for pesos in (w_formula, w_sin):
        _, vol = pf.rendimiento_y_riesgo(pesos, mu, Sigma)
        a, b, c = np.round(pesos, 4) + 0.0
        fila += f"{a:9.4f}{b:9.4f}{c:9.4f}{vol:9.4f}   "
    print(fila)

print("\n4. Validación del optimizador contra la fórmula cerrada (con ventas en corto)")
print(f"Diferencia máxima en los pesos: {dif_max:.1e}")