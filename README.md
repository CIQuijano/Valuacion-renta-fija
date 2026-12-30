# Valuación de renta fija

Módulo en Python que valúa un bono de cupón fijo y mide cuánto cambia su precio
cuando se mueve la tasa de interés.

## Qué calcula

| Función | Resultado |
| --- | --- |
| `precio` | Precio del bono, dado su rendimiento |
| `rendimiento` | Rendimiento al vencimiento, dado el precio (por bisección) |
| `duracion_macaulay` | Plazo medio de los pagos, ponderado por su valor presente |
| `duracion_modificada` | Cambio relativo del precio por unidad de tasa |
| `convexidad` | Término de segundo orden del cambio de precio |
| `precio_con_curva` | Precio cuando cada plazo tiene su propia tasa (curva cero) |

## Ejemplo

Bono con nominal 100, cupón de 8 % anual pagado cada semestre y plazo de 10 años:

```python
import bonos

bonos.precio(0.09, 100, 0.08, 10)               # 93.4960
bonos.rendimiento(95, 100, 0.08, 10)            # 0.087608
bonos.duracion_modificada(0.09, 100, 0.08, 10)  # 6.6550
bonos.convexidad(0.09, 100, 0.08, 10)           # 58.3185
```

## Cómo ejecutarlo

```
pip install -r requirements.txt
python ejemplo.py
python pruebas.py
```

`ejemplo.py` imprime los resultados del bono del ejemplo y `pruebas.py` verifica
las funciones.

## Cómo se validó

`pruebas.py` comprueba que:

1. Un bono cuyo rendimiento es igual a su tasa cupón vale su nominal.
2. `rendimiento` recupera la tasa con la que `precio` calculó el precio.
3. La duración de Macaulay de un bono sin cupones es igual a su plazo.
4. La duración modificada y la convexidad coinciden con la primera y la segunda
   derivada del precio, calculadas por diferencias finitas.
5. Con una curva plana, `precio_con_curva` da lo mismo que `precio`.

Además, si el rendimiento sube de 9 % a 10 %, el precio baja 5.9582. La
aproximación con duración y convexidad da 5.9496: un error de 0.15 %.

## Supuesto

El bono se valúa en una fecha de pago de cupón, así que no se calculan intereses
devengados.


## Modelo de Vasicek

`vasicek.py` valúa bonos con el modelo de Vasicek, en el que la tasa de interés es aleatoria:
dr = a (b − r) dt + σ dW. La tasa tiende al nivel b con velocidad a y volatilidad σ.

| Función | Qué calcula |
| --- | --- |
| `media_y_desv` | Media y desviación estándar de la tasa en una fecha futura |
| `simular` | Trayectorias de la tasa: devuelve la tasa final y la integral de la tasa |
| `precio_cero` | Valor hoy de 1 peso pagado en T, con la fórmula cerrada |
| `precio_cero_mc` | El mismo valor por Monte Carlo, con su error estándar |
| `tasa_cero` | La curva de tasas cero que implica el modelo |
| `precio_bono` | Precio de un bono con cupones, descontando cada pago con el modelo |

### Fórmula cerrada contra Monte Carlo

Con r0 = 0.07, a = 0.3, b = 0.10, σ = 0.02 y T = 10 años, la fórmula cerrada da P(0,T) = 0.409369.

| Trayectorias | Monte Carlo | Error estándar | Diferencia con la fórmula |
| --- | --- | --- | --- |
| 1,000 | 0.410077 | 0.002059 | 0.000709 |
| 10,000 | 0.408678 | 0.000628 | −0.000690 |
| 100,000 | 0.409541 | 0.000200 | 0.000173 |
| 400,000 | 0.409351 | 0.000100 | −0.000018 |

En los cuatro casos la diferencia es menor que dos errores estándar. Con 100,000 trayectorias equivale a 0.04 % del precio.

### Para reproducirlo

    python ejemplo_vasicek.py
    python pruebas_vasicek.py

El primero imprime estos resultados. El segundo los verifica y termina con "Todas las pruebas pasaron."

## Versión en C++

La función `precio` está escrita también en C++. Sirve para comprobar el cálculo con una segunda
implementación, independiente de la de Python.

| Archivo | Qué contiene |
| --- | --- |
| `bonos.hpp` | La declaración de `precio` |
| `bonos.cpp` | La definición de `precio`: la suma de los pagos descontados |
| `main.cpp` | El programa: lee un bono por línea y escribe su precio con 17 cifras |
| `validar_cpp.py` | La comparación de C++ con Python |

### Validación contra Python

`validar_cpp.py` genera 2,000 bonos al azar: rendimiento entre 0 y 20 %, cupón entre 0 y 15 %,
plazo de 1 a 30 años y 1, 2, 4 o 12 pagos al año. Calcula cada precio con las dos versiones y
exige que ninguna diferencia supere 1e-9.

| Resultado | Valor |
| --- | --- |
| Bonos comparados | 2,000 |
| Precios idénticos en todas sus cifras | 886 |
| Diferencia máxima | 2.27e-13, en un precio de 432.76 |

La diferencia máxima equivale a 4 veces la separación entre dos números de doble precisión
consecutivos de ese tamaño: es error de redondeo. Con un error puesto a propósito (omitir el
último cupón), la diferencia sube a 13.7 y la validación falla.

### Cómo compilar y validar

Hace falta el compilador g++. En Windows se instala con MSYS2.

    g++ -std=c++17 -O2 -Wall -Wextra -o precio.exe main.cpp bonos.cpp
    python validar_cpp.py

La primera orden compila el programa. La segunda imprime los resultados de la tabla y termina
con "C++ y Python coinciden."

## Optimización de un portafolio de bonos

`portafolio.py` elige cuánto invertir en cada uno de tres bonos para tener la menor volatilidad
posible con un rendimiento esperado dado. Es la optimización media-varianza de Markowitz.

El rendimiento anual de cada bono se aproxima con R = y − D Δy: su rendimiento menos su duración
modificada por el cambio de la tasa. De ahí salen el rendimiento esperado, y, y la covarianza
entre dos bonos, D_i D_j s_i s_j ρ_ij.

| Función | Qué calcula |
| --- | --- |
| `covarianza_bonos` | La matriz de covarianza de los rendimientos, a partir de las duraciones |
| `rendimiento_y_riesgo` | Rendimiento esperado y volatilidad de un portafolio |
| `minima_varianza` | Los pesos de menor volatilidad, con fórmula cerrada |
| `frontera` | Los pesos de menor volatilidad para un rendimiento objetivo, con fórmula cerrada |
| `frontera_numerica` | Lo mismo con un optimizador (SLSQP), con o sin ventas en corto |

### Resultados

Bonos de 2, 5 y 10 años (A, B y C) con rendimientos de 8.0 %, 8.5 % y 9.0 %.

| Objetivo | Volatilidad con ventas en corto | Volatilidad sin ventas en corto | Pesos sin ventas en corto (A, B, C) |
| --- | --- | --- | --- |
| 8.00 % | 1.73 % | 1.81 % | 1, 0, 0 |
| 8.25 % | 2.79 % | 2.79 % | 0.747, 0.005, 0.247 |
| 8.50 % | 3.97 % | 3.97 % | 0.276, 0.448, 0.276 |
| 8.75 % | 5.19 % | 5.22 % | 0, 0.5, 0.5 |
| 9.00 % | 6.43 % | 6.66 % | 0, 0, 1 |

### Validación del optimizador

Con ventas en corto, el optimizador reproduce la fórmula cerrada: la diferencia máxima en los
pesos es 4.9e-07. Con su tolerancia por defecto, el optimizador reportaba éxito con un error de
0.56 en un peso; se corrigió con `tol=1e-12`.

### Supuestos del ejemplo

La volatilidad de las tasas (1 punto porcentual al año) y sus correlaciones (0.9, 0.9 y 0.7) son
datos de ejemplo, no estimaciones del mercado. El modelo usa solo la duración, sin convexidad.

### Para reproducir estos resultados

    python ejemplo_portafolio.py
    python pruebas_portafolio.py

## Referencia

- Hull, J. *Options, Futures, and Other Derivatives*, capítulo 4, "Interest Rates".
- Vasicek, O. (1977). An equilibrium characterization of the term structure. Journal of Financial Economics, 5(2), 177–188.
- Brigo, D. y Mercurio, F. Interest Rate Models: Theory and Practice. Springer. Sección 3.2.1.
- Markowitz, H. (1952). Portfolio Selection. The Journal of Finance, 7(1), 77–91.
- Merton, R. C. (1972). An Analytic Derivation of the Efficient Portfolio Frontier. Journal of Financial and Quantitative Analysis, 7(4), 1851–1872.