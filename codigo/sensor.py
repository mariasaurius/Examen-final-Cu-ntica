"""Proyecto -- Vision y la Gema: el sensor de Vision como función clásica.

Las bóvedas se numeran con enteros x = 0, ..., N - 1, con N = 2^n; en binario
son las cadenas de n bits de la Sección 2 del informe.
"""


def f(w, x):
    """Función de búsqueda: 1 si la gema está en la bóveda x, 0 si no."""
    return 1 if x == w else 0


def crear_sensor(n, w):
    """Sensor con la gema en la bóveda w.

    Devuelve la función consultar(x), que es el único acceso a w que tienen los
    algoritmos, y un contador de consultas (lista de un elemento para poder
    modificarlo desde dentro de consultar).
    """
    if not 0 <= w < 2**n:
        raise ValueError(f"w debe estar entre 0 y {2**n - 1}")
    contador = [0]

    def consultar(x):
        contador[0] += 1          # cada uso del sensor cuenta como una consulta
        return f(w, x)

    return consultar, contador


if __name__ == "__main__":
    consultar, contador = crear_sensor(3, 5)
    print("bóveda 3:", consultar(3), " bóveda 5:", consultar(5), " consultas:", contador[0])
