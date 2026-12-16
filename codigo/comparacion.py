"""Proyecto -- Vision y la Gema: prueba reproducible clásico vs. Grover.

Usa la misma gema w para las
dos estrategias, comprobación de que la encuentran y conteo de consultas.
"""

import random
from sensor import crear_sensor
from clasico import buscar_clasico
from oraculo import construir_oraculo
from grover import buscar, circuito_grover, consultas_cuanticas, probabilidad_teorica, iteraciones_optimas

DISPAROS = 1000                            # intentos de Grover por caso


def comparar(n, w):
    consultar, contador = crear_sensor(n, w)            # sensor clásico con la gema en w
    w_clasico = buscar_clasico(n, consultar)
    oraculo = construir_oraculo(n, w)                   # sensor cuántico con la misma w
    _, conteos = buscar(oraculo, disparos=DISPAROS)
    aciertos = conteos.get(format(w, f"0{n}b"), 0)
    k = consultas_cuanticas(circuito_grover(oraculo))
    print(f"n = {n}, N = {2**n}, w = {w}")
    print(f"  clásico: encontró {w_clasico} (correcto: {w_clasico == w}), consultas: {contador[0]}")
    print(f"  Grover : {aciertos}/{DISPAROS} intentos correctos "
          f"(teórico {probabilidad_teorica(n, iteraciones_optimas(n)):.3f}), consultas por intento: {k}")


if __name__ == "__main__":
    generador = random.Random(2026)        # semilla fija: la prueba es reproducible
    for n in range(2, 7):
        comparar(n, generador.randrange(2**n))
