"""Proyecto -- Vision y la Gema: el sensor como puerta cuántica.

Se usan n + 1 qubits: las bóvedas en q_0, ..., q_{n-1} y el qubit de
respuesta en q_n. La puerta cumple U_f |x>|b> = |x>|b XOR f(x)>.
"""

from itertools import product
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from sensor import f


def construir_oraculo(n, w):
    """Puerta U_f del sensor con la gema en w, sobre n + 1 qubits.

    Las X en los qubits donde w tiene un 0 convierten |w> en |1...1>; la X
    multicontrolada voltea el qubit de respuesta solo para |1...1>; las X finales deshacen
    el cambio. El resultado: el qubit de respuesta se voltea exactamente cuando x = w.
    """
    c = QuantumCircuit(n + 1)
    ceros = [i for i in range(n) if not (w >> i) & 1]   # bit i de w está en el qubit q_i
    if ceros:
        c.x(ceros)
    c.mcx(list(range(n)), n)              # X sobre q_n controlada por todas las bóvedas
    if ceros:
        c.x(ceros)
    return c.to_gate(label="U_f")


def aplicar(puerta, n, x, b):
    """Aplica la puerta a |x>|b> y devuelve (x, b) del estado de la base que resulta."""
    c = QuantumCircuit(n + 1)
    c.append(puerta, range(n + 1))
    etiqueta = str(b) + format(x, f"0{n}b")             # Qiskit escribe de q_n a q_0
    final = Statevector.from_label(etiqueta).evolve(c)
    probabilidades = final.probabilities_dict()
    resultado = max(probabilidades, key=probabilidades.get)   # el único estado con probabilidad 1
    return int(resultado[1:], 2), int(resultado[0])


if __name__ == "__main__":
    n = 3
    correcto = all(aplicar(construir_oraculo(n, w), n, x, b) == (x, b ^ f(w, x))
                   for w, x, b in product(range(2**n), range(2**n), (0, 1)))
    print(f"n = {n}: U_f|x>|b> = |x>|b xor f(x)> para todo w, x, b:", correcto)
