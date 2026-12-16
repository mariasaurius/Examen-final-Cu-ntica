"""Proyecto -- Vision y la Gema: algoritmo de Grover.

El qubit de respuesta
se prepara en |->, de modo que U_f|x>|-> = (-1)^f(x) |x>|->: la consulta actúa
como el oráculo de fase O_f de la Sección 2. La diferencia con Bernstein-Vazirani
es que aquí una consulta no basta: hay que alternar O_f con el difusor D unas
(pi/4) sqrt(N) veces, y el éxito es muy probable pero no seguro.
"""

import math
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def iteraciones_optimas(n):
    """k = floor(pi/4 * sqrt(N)), el número de consultas de Grover."""
    return math.floor(math.pi / 4 * math.sqrt(2**n))


def probabilidad_teorica(n, k):
    """sin^2((2k+1) theta), con sin(theta) = 1/sqrt(N)."""
    theta = math.asin(1 / math.sqrt(2**n))
    return math.sin((2 * k + 1) * theta) ** 2


def difusor(n):
    """D = 2|s><s| - I (salvo una fase global), como puerta sobre n qubits."""
    c = QuantumCircuit(n)
    c.h(range(n))
    c.x(range(n))
    if n == 1:
        c.z(0)
    else:                                  # Z multicontrolada = H - X multicontrolada - H
        c.h(n - 1)
        c.mcx(list(range(n - 1)), n - 1)
        c.h(n - 1)
    c.x(range(n))
    c.h(range(n))
    return c.to_gate(label="D")


def circuito_grover(oraculo, k=None):
    """Circuito de Grover para una puerta U_f de n + 1 qubits, usada como caja negra."""
    n = oraculo.num_qubits - 1
    if k is None:
        k = iteraciones_optimas(n)
    qc = QuantumCircuit(n + 1, n)
    qc.x(n)                                # respuesta: |0> -> |1>
    qc.h(range(n + 1))                     # bóvedas: |s>; respuesta: |1> -> |->
    qc.barrier()
    for _ in range(k):
        qc.append(oraculo, range(n + 1))   # una consulta, como un solo bloque U_f
        qc.append(difusor(n), range(n))
        qc.barrier()
    qc.measure(range(n), range(n))
    return qc


def consultas_cuanticas(qc):
    """Número de bloques U_f en el circuito (consultas por disparo)."""
    return sum(1 for inst in qc.data if getattr(inst.operation, "label", None) == "U_f")


def buscar(oraculo, disparos=1):
    """Ejecuta Grover en el simulador ideal y devuelve (bóveda medida, conteos).

    Con disparos = 1 es un solo intento; la bóveda devuelta es la más frecuente.
    """
    n = oraculo.num_qubits - 1
    qc = circuito_grover(oraculo)
    simulador = AerSimulator()
    conteos = simulador.run(transpile(qc, simulador), shots=disparos).result().get_counts()
    mas_frecuente = max(conteos, key=conteos.get)
    return int(mas_frecuente, 2), conteos


if __name__ == "__main__":
    from oraculo import construir_oraculo

    n, w = 3, 5
    qc = circuito_grover(construir_oraculo(n, w))
    qc.draw("mpl", filename="../resultados/circuito_grover_n3.png")   # antes de transpilar: U_f y D como bloques
    print(f"n = {n}, w = {w}: consultas por intento = {consultas_cuanticas(qc)}, "
          f"probabilidad teórica = {probabilidad_teorica(n, iteraciones_optimas(n)):.4f}")
    bóveda, conteos = buscar(construir_oraculo(n, w), disparos=1000)
    print(f"bóveda más frecuente: {bóveda}, aciertos: {conteos.get(format(w, f'0{n}b'), 0)}/1000")
