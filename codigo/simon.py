"""Examen final -- Punto 3: algoritmo de Simon en Qiskit.

Circuito de seis líneas, todas en |0>: x1, x2, x3 (entrada) y z1, z2, z3 (salida).
Hadamard en x1, x2, x3; el oráculo U_f; Hadamard en x1, x2, x3 y medición de
esas tres líneas en la base computacional, en un simulador ideal.

Convención: el qubit i de Qiskit es la línea i del diagrama contada desde
arriba (0 = x1, 1 = x2, 2 = x3, 3 = z1, 4 = z2, 5 = z3). Las mediciones de
x1, x2, x3 se guardan en los bits clásicos 0, 1, 2. Qiskit escribe las cadenas
con el bit clásico 0 a la derecha (x3 x2 x1), así que cada cadena se invierte
para reportarla en el orden x1 x2 x3 que pide el examen.
"""

import json
import sys
from itertools import product
from pathlib import Path

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

N = 3             # bits de entrada (x1, x2, x3) y de salida (z1, z2, z3)
DISPAROS = 1024   # ejecuciones del circuito
SEMILLA = 2026    # semilla del simulador, para reproducir las frecuencias

# Qubit de Qiskit que corresponde a cada línea del diagrama
X1, X2, X3, Z1, Z2, Z3 = range(2 * N)
ENTRADA = [X1, X2, X3]
SALIDA = [Z1, Z2, Z3]


def oraculo():
    """Puerta U_f del diagrama: U_f|x>|z> = |x>|z xor f(x)>. Son seis CNOT."""
    c = QuantumCircuit(2 * N)
    c.cx(X1, Z1)      # z1 <- z1 xor x1
    c.cx(X2, Z1)      # z1 <- z1 xor x2
    c.cx(X3, Z2)      # z2 <- z2 xor x3
    c.cx(X1, Z3)      # z3 <- z3 xor x1
    c.cx(X2, Z3)      # z3 <- z3 xor x2
    c.cx(X3, Z3)      # z3 <- z3 xor x3
    return c.to_gate(label="U_f")


def circuito_simon():
    """Circuito completo: H en x1, x2, x3; U_f; H en x1, x2, x3; medición."""
    qc = QuantumCircuit(2 * N, N)
    qc.h(ENTRADA)                          # superposición de las 8 entradas
    qc.barrier()
    qc.append(oraculo(), range(2 * N))     # una consulta a U_f
    qc.barrier()
    qc.h(ENTRADA)
    qc.measure(ENTRADA, range(N))          # x1, x2, x3 -> bits 0, 1, 2
    return qc


def ejecutar(qc, disparos, semilla):
    """Ejecuta el circuito en el simulador ideal y devuelve {cadena: veces}.

    Cada cadena se devuelve con el bit clásico 0 a la IZQUIERDA.
    """
    simulador = AerSimulator()             # simulador ideal, sin ruido
    resultado = simulador.run(transpile(qc, simulador),
                              shots=disparos, seed_simulator=semilla).result()
    conteos = resultado.get_counts()
    # Qiskit escribe el bit clásico 0 a la derecha: se invierte cada cadena.
    return {cadena[::-1]: veces for cadena, veces in conteos.items()}


def f(x):
    """Función leída del diagrama, sobre cadenas de tres bits.

    f(x1 x2 x3) = (x1 xor x2, x3, x1 xor x2 xor x3).
    """
    x1, x2, x3 = (int(bit) for bit in x)
    return f"{x1 ^ x2}{x3}{x1 ^ x2 ^ x3}"


def tabla_oraculo():
    """f(x) para las ocho entradas, leída del propio oráculo.

    Prepara |x>|000>, aplica U_f y mide z1 z2 z3 (el resultado es determinista).
    """
    tabla = {}
    for x in ("".join(bits) for bits in product("01", repeat=N)):
        qc = QuantumCircuit(2 * N, N)
        for qubit, bit in zip(ENTRADA, x):
            if bit == "1":
                qc.x(qubit)                # prepara el estado clásico |x>
        qc.append(oraculo(), range(2 * N))
        qc.measure(SALIDA, range(N))       # z1, z2, z3 -> bits 0, 1, 2
        (z,) = ejecutar(qc, disparos=1, semilla=SEMILLA)
        tabla[x] = z
    return tabla


def suma(x, s):
    """Suma bit a bit módulo dos de dos cadenas."""
    return "".join(str(int(a) ^ int(b)) for a, b in zip(x, s))


def producto_punto(q, s):
    """q . s = q1 s1 + q2 s2 + q3 s3 (mod 2)."""
    return sum(int(a) * int(b) for a, b in zip(q, s)) % 2


def periodos_compatibles(cadenas):
    """Cadenas s != 000 con q . s = 0 (mod 2) para toda q medida."""
    soluciones = []
    for s in ("".join(bits) for bits in product("01", repeat=N)):
        if s != "0" * N and all(producto_punto(q, s) == 0 for q in cadenas):
            soluciones.append(s)
    return soluciones


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")   # para el dibujo en Windows

    qc = circuito_simon()
    print(qc.decompose(gates_to_decompose="U_f").draw("text"))  # con las CNOT

    print("\nValores de f leídos del oráculo y de la fórmula:")
    tabla = tabla_oraculo()
    for x, z in tabla.items():
        print(f"  f({x}) = {z}   fórmula: {f(x)}")
    assert all(z == f(x) for x, z in tabla.items()), "oráculo distinto de f"

    conteos = ejecutar(qc, DISPAROS, SEMILLA)
    print(f"\nFrecuencias con {DISPAROS} disparos (semilla {SEMILLA}),"
          " cadenas en el orden x1 x2 x3:")
    for q in sorted(conteos):
        print(f"  {q}: {conteos[q]:5d}   ({conteos[q] / DISPAROS:.4f})")

    print("\nEcuaciones q . s = 0 (mod 2), una por cada cadena medida:")
    for q in sorted(conteos):
        terminos = [f"s{i + 1}" for i, bit in enumerate(q) if bit == "1"]
        print(f"  {q}:  {' + '.join(terminos) if terminos else '0'} = 0")

    soluciones = periodos_compatibles(conteos)
    print("\nCadenas s != 000 que cumplen todas las ecuaciones:", soluciones)
    for s in soluciones:
        es_periodo = all(f(suma(x, s)) == f(x) for x in tabla)
        print(f"  f(x xor {s}) = f(x) para toda x: {es_periodo}")

    carpeta = Path(__file__).resolve().parent.parent / "resultados"
    salida = carpeta / "simon_frecuencias.json"
    datos = {"disparos": DISPAROS, "semilla": SEMILLA, "orden": "x1 x2 x3",
             "frecuencias": dict(sorted(conteos.items())),
             "periodos_compatibles": soluciones}
    salida.write_text(json.dumps(datos, indent=2), encoding="utf-8")
