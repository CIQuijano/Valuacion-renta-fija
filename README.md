# Valuación de renta fija

Proyecto en Python y C++ sobre valuación de instrumentos de renta fija. Tiene cuatro partes
que se apoyan una en otra: el precio de un bono, un modelo de tasas de interés, el mismo
precio en C++ y la optimización de un portafolio de bonos.

El criterio es el mismo en las cuatro: un resultado se acepta cuando coincide con un segundo
cálculo independiente.

## Resumen

| Parte | Qué hace | Contra qué se validó | Resultado |
| --- | --- | --- | --- |
| [1. Valuación de un bono](#1-valuación-de-un-bono) | Precio, rendimiento, duración y convexidad | Derivadas por diferencias finitas | Error de 0.15 % al aproximar un cambio de 100 puntos base |
| [2. Modelo de Vasicek](#2-modelo-de-vasicek) | Precio de un bono cuando la tasa es aleatoria | Fórmula cerrada contra Monte Carlo | Diferencia de 0.04 % con 100,000 trayectorias |
| [3. Precio en C++](#3-precio-en-c) | La función `precio`, escrita en C++ | La versión de Python, en 2,000 bonos | Diferencia máxima de 2.27e-13 |
| [4. Portafolio de bonos](#4-portafolio-de-bonos) | Pesos de menor riesgo para un rendimiento objetivo | Fórmula cerrada contra optimizador numérico | Diferencia máxima de 4.9e-07 en los pesos |

`bonos.py` es la base. Las otras partes toman algo de él:

- `vasicek.py` usa sus pagos (`flujos`) para valuar un bono con cupones.
- `bonos.cpp` repite su función `precio` en otro lenguaje.
- `portafolio.py` usa su duración modificada para medir el riesgo de cada bono.

## Cómo ejecutarlo

```
pip install -r requirements.txt

python ejemplo.py               # parte 1: resultados
python pruebas.py               # parte 1: pruebas
python ejemplo_vasicek.py       # parte 2: resultados
python pruebas_vasicek.py       # parte 2: pruebas
python ejemplo_portafolio.py    # parte 4: resultados
python pruebas_portafolio.py    # parte 4: pruebas
```

La parte 3 necesita el compilador g++. En Windows se instala con MSYS2.

```
g++ -std=c++17 -O2 -Wall -Wextra -o precio.exe main.cpp bonos.cpp
python validar_cpp.py
```

## 1. Valuación de un bono

`bonos.py` valúa un bono de cupón fijo y mide cuánto cambia su precio cuando se mueve la
tasa de interés.

| Función | Resultado |
| --- | --- |
| `precio` | Precio del bono, dado su rendimiento |
| `rendimiento` | Rendimiento al vencimiento, dado el precio (por bisección) |
| `duracion_macaulay` | Plazo medio de los pagos, ponderado por su valor presente |
| `duracion_modificada` | Cambio relativo del precio por unidad de tasa |
| `convexidad` | Término de segundo orden del cambio de precio |
| `precio_con_curva` | Precio cuando cada plazo tiene su propia tasa (curva cero) |

Ejemplo: bono con nominal 100, cupón de 8 % anual pagado cada semestre y plazo de 10 años.

```python
import bonos

bonos.precio(0.09, 100, 0.08, 10)               # 93.4960
bonos.rendimiento(95, 100, 0.08, 10)            # 0.087608
bonos.duracion_modificada(0.09, 100, 0.08, 10)  # 6.6550
bonos.convexidad(0.09, 100, 0.08, 10)           # 58.3185
```

**Validación.** `pruebas.py` comprueba que:

1. Un bono cuyo rendimiento es igual a su tasa cupón vale su nominal.
2. `rendimiento` recupera la tasa con la que `precio` calculó el precio.
3. La duración de Macaulay de un bono sin cupones es igual a su plazo.
4. La duración modificada y la convexidad coinciden con la primera y la segunda
   derivada del precio, calculadas por diferencias finitas.
5. Con una curva plana, `precio_con_curva` da lo mismo que `precio`.

Además, si el rendimiento sube de 9 % a 10 %, el precio baja 5.9582. La aproximación con
duración y convexidad da 5.9496: un error de 0.15 %.

## 2. Modelo de Vasicek

En la parte 1 la tasa de interés es un dato. Aquí es aleatoria: sigue el modelo de Vasicek,
dr = a (b − r) dt + σ dW, en el que la tasa tiende al nivel b con velocidad a y volatilidad σ.
`vasicek.py` valúa un bono con ese modelo de dos maneras: con una fórmula cerrada y por
simulación.

| Función | Qué calcula |
| --- | --- |
| `media_y_desv` | Media y desviación estándar de la tasa en una fecha futura |
| `simular` | Trayectorias de la tasa: devuelve la tasa final y la integral de la tasa |
| `precio_cero` | Valor hoy de 1 peso pagado en T, con la fórmula cerrada |
| `precio_cero_mc` | El mismo valor por Monte Carlo, con su error estándar |
| `tasa_cero` | La curva de tasas cero que implica el modelo |
| `precio_bono` | Precio de un bono con cupones, descontando cada pago con el modelo |

**Validación.** Con r0 = 0.07, a = 0.3, b = 0.10, σ = 0.02 y T = 10 años, la fórmula cerrada
da P(0,T) = 0.409369. Monte Carlo debe reproducir ese valor dentro de su error estándar:

| Trayectorias | Monte Carlo | Error estándar | Diferencia con la fórmula |
| --- | --- | --- | --- |
| 1,000 | 0.410077 | 0.002059 | 0.000709 |
| 10,000 | 0.408678 | 0.000628 | −0.000690 |
| 100,000 | 0.409541 | 0.000200 | 0.000173 |
| 400,000 | 0.409351 | 0.000100 | −0.000018 |

En los cuatro casos la diferencia es menor que dos errores estándar. Con 100,000
trayectorias equivale a 0.04 % del precio.

## 3. Precio en C++

La función `precio` de la parte 1, escrita otra vez en C++. Dos implementaciones
independientes de la misma fórmula deben dar el mismo número; si no coinciden, al menos una
tiene un error.

- `bonos.hpp` y `bonos.cpp`: la declaración y la definición de `precio`.
- `main.cpp`: el programa. Lee un bono por línea y escribe su precio con 17 cifras.
- `validar_cpp.py`: la comparación de C++ con Python.

**Validación.** `validar_cpp.py` genera 2,000 bonos al azar: rendimiento entre 0 y 20 %,
cupón entre 0 y 15 %, plazo de 1 a 30 años y 1, 2, 4 o 12 pagos al año. Calcula cada precio
con las dos versiones y exige que ninguna diferencia supere 1e-9.

De los 2,000 precios, 886 son idénticos en todas sus cifras. La diferencia máxima es
2.27e-13, en un precio de 432.76. Equivale a 4 veces la separación entre dos números de doble
precisión consecutivos de ese tamaño: es error de redondeo. Con un error puesto a propósito
(omitir el último cupón), la diferencia sube a 13.7 y la validación falla.

## 4. Portafolio de bonos

Con varios bonos aparece una pregunta nueva: cuánto invertir en cada uno. `portafolio.py`
elige los pesos que dan la menor volatilidad para un rendimiento esperado dado. Es la
optimización media-varianza de Markowitz.

El riesgo de cada bono sale de la parte 1. Su rendimiento anual se aproxima con
R = y − D Δy: su rendimiento menos su duración modificada por el cambio de la tasa. De ahí
salen el rendimiento esperado, y, y la covarianza entre dos bonos, D_i D_j s_i s_j ρ_ij.

| Función | Qué calcula |
| --- | --- |
| `covarianza_bonos` | La matriz de covarianza de los rendimientos, a partir de las duraciones |
| `rendimiento_y_riesgo` | Rendimiento esperado y volatilidad de un portafolio |
| `minima_varianza` | Los pesos de menor volatilidad, con fórmula cerrada |
| `frontera` | Los pesos de menor volatilidad para un rendimiento objetivo, con fórmula cerrada |
| `frontera_numerica` | Lo mismo con un optimizador (SLSQP), con o sin ventas en corto |

Resultados para tres bonos de 2, 5 y 10 años (A, B y C) con rendimientos de 8.0 %, 8.5 % y
9.0 %:

| Objetivo | Volatilidad con ventas en corto | Volatilidad sin ventas en corto | Pesos sin ventas en corto (A, B, C) |
| --- | --- | --- | --- |
| 8.00 % | 1.73 % | 1.81 % | 1, 0, 0 |
| 8.25 % | 2.79 % | 2.79 % | 0.747, 0.005, 0.247 |
| 8.50 % | 3.97 % | 3.97 % | 0.276, 0.448, 0.276 |
| 8.75 % | 5.19 % | 5.22 % | 0, 0.5, 0.5 |
| 9.00 % | 6.43 % | 6.66 % | 0, 0, 1 |

**Validación.** Con ventas en corto, el optimizador reproduce la fórmula cerrada: la
diferencia máxima en los pesos es 4.9e-07. Con su tolerancia por defecto, el optimizador
reportaba éxito con un error de 0.56 en un peso; se corrigió con `tol=1e-12`.

## Supuestos y límites

- **Parte 1.** El bono se valúa en una fecha de pago de cupón, así que no se calculan
  intereses devengados.
- **Parte 2.** Los parámetros del modelo son de ejemplo; no están calibrados con datos de
  mercado. El modelo de Vasicek admite tasas negativas.
- **Parte 3.** En C++ está solo la función `precio`.
- **Parte 4.** La volatilidad de las tasas (1 punto porcentual al año) y sus correlaciones
  (0.9, 0.9 y 0.7) son datos de ejemplo, no estimaciones del mercado. El modelo usa solo la
  duración, sin convexidad.

## Referencias

Parte 1

- Hull, J. *Options, Futures, and Other Derivatives*, capítulo 4, "Interest Rates".

Parte 2

- Vasicek, O. (1977). An equilibrium characterization of the term structure. *Journal of Financial Economics*, 5(2), 177–188.
- Brigo, D. y Mercurio, F. *Interest Rate Models: Theory and Practice*. Springer. Sección 3.2.1.

Parte 3

- Goldberg, D. (1991). What Every Computer Scientist Should Know About Floating-Point Arithmetic. *ACM Computing Surveys*, 23(1), 5–48.

Parte 4

- Markowitz, H. (1952). Portfolio Selection. *The Journal of Finance*, 7(1), 77–91.
- Merton, R. C. (1972). An Analytic Derivation of the Efficient Portfolio Frontier. *Journal of Financial and Quantitative Analysis*, 7(4), 1851–1872.