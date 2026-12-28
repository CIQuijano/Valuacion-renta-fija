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

## Referencia

Hull, J. *Options, Futures, and Other Derivatives*, capítulo 4, "Interest Rates".