"""Compara precio.exe (C++) con bonos.precio (Python) en bonos al azar."""
import subprocess
from pathlib import Path

import numpy as np

import bonos

N_CASOS = 2000
TOLERANCIA = 1e-9

rng = np.random.default_rng(0)
casos = []
for _ in range(N_CASOS):
    y = float(rng.uniform(0.0, 0.20))
    tasa_cupon = float(rng.uniform(0.0, 0.15))
    anios = int(rng.integers(1, 31))
    m = int(rng.choice([1, 2, 4, 12]))
    casos.append((y, 100.0, tasa_cupon, anios, m))

entrada = "\n".join(f"{y:.17g} {nominal:.17g} {c:.17g} {anios} {m}"
                    for y, nominal, c, anios, m in casos)
programa = Path(__file__).with_name("precio.exe")
resultado = subprocess.run([str(programa)], input=entrada,
                           capture_output=True, text=True, check=True)

precios_cpp = np.array([float(s) for s in resultado.stdout.split()])
precios_py = np.array([bonos.precio(*caso) for caso in casos])
assert len(precios_cpp) == N_CASOS

diferencias = np.abs(precios_cpp - precios_py)
peor = int(np.argmax(diferencias))
print(f"Bonos comparados:   {N_CASOS}")
print(f"Precios idénticos:  {int(np.sum(diferencias == 0))}")
print(f"Diferencia máxima:  {diferencias[peor]:.2e} (en un precio de {precios_py[peor]:.2f})")
assert diferencias[peor] < TOLERANCIA
print("C++ y Python coinciden.")