"""Proyecto -- Vision y la Gema: búsqueda clásica de referencia."""

import random
from sensor import crear_sensor


def buscar_clasico(n, consultar, generador=None):
    """Devuelve la bóveda de la gema usando solo consultar(x).

    Revisa las bóvedas en orden (o en orden aleatorio si se da un generador)
    y se detiene en la primera que responde 1. La última bóveda no hace falta
    consultarla: si ninguna de las otras N - 1 respondió 1, la gema está ahí.
    """
    N = 2**n
    orden = list(range(N))
    if generador is not None:
        generador.shuffle(orden)          # orden aleatorio: útil para el caso promedio
    for x in orden[:-1]:
        if consultar(x) == 1:
            return x
    return orden[-1]


if __name__ == "__main__":
    generador = random.Random(2026)       # semilla fija: resultados reproducibles
    for n in range(1, 9):
        N = 2**n
        aciertos, consultas = 0, []
        for w in range(N):                # todas las posiciones posibles de la gema
            consultar, contador = crear_sensor(n, w)
            aciertos += buscar_clasico(n, consultar, generador) == w
            consultas.append(contador[0])
        print(f"n = {n}, N = {N:3d}: {aciertos}/{N} encontradas, "
              f"consultas: máx = {max(consultas)}, promedio = {sum(consultas) / N:.1f}")
