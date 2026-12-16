"""Proyecto -- Vision y la Gema: Grover en hardware cuántico de IBM.

Ejecuta el circuito de Grover para varios
tamaños n en un mismo trabajo, con la gema en la bóveda "alternada" (bits 1 en
q_0, q_2, q_4, ...).

Uso:
    python hardware.py --estimar      # solo transpila y estima la duración (no envía nada)
    python hardware.py --simulado     # ensayo local con el ruido de FakeMarrakesh (no gasta QPU)
    python hardware.py                # ejecución real en IBM Quantum
    python hardware.py --trabajo ID   # consultar el uso de QPU de un trabajo ya ejecutado

La cuenta de IBM Quantum se guarda una sola vez en el computador (el token no va
en este archivo).
"""

import argparse
import json
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from oraculo import construir_oraculo
from grover import circuito_grover, iteraciones_optimas, probabilidad_teorica

# ---- Decisiones del experimento: se fijan ANTES de enviar el trabajo ----------
# PENDIENTE (María Paula): decidir y justificar en el informe. El programa no envía nada a hardware mientras CRITERIO sea None.
CRITERIO = None                  # fracción mínima de aciertos satisfactoria, p. ej. 0.5
DISPAROS = {2: 1000, 3: 1000}    # disparos por tamaño n (cada disparo es un intento)
DISPOSITIVO = "ibm_marrakesh"    # mismo dispositivo para todos los tamaños


def gema(n):
    """Bóveda con bits 1 en las posiciones pares de qubit: 1, 101, 0101, 10101, ..."""
    return sum(1 << i for i in range(0, n, 2))


def preparar(backend):
    """Construye y transpila los circuitos; imprime puertas, profundidad y duración."""
    pm = generate_preset_pass_manager(optimization_level=3, backend=backend)
    circuitos, info = [], []
    for n, disparos in DISPAROS.items():
        w = gema(n)
        k = iteraciones_optimas(n)
        qc_t = pm.run(circuito_grover(construir_oraculo(n, w)))
        duracion = qc_t.estimate_duration(backend.target, unit="s")
        ops = dict(qc_t.count_ops())
        print(f"n = {n}, w = {format(w, f'0{n}b')}, k = {k}: dos qubits = {ops.get('cz', 0)} cz, "
              f"profundidad = {qc_t.depth()}, duración por disparo = {duracion * 1e6:.2f} µs, "
              f"x {disparos} disparos = {duracion * disparos:.4f} s")
        circuitos.append(qc_t)
        info.append({"n": n, "w": w, "k": k, "disparos": disparos, "puertas": ops,
                     "profundidad": qc_t.depth(), "duracion_por_disparo_s": duracion,
                     "qubits_fisicos": qc_t.layout.final_index_layout()[: n + 1],
                     "p_teorica": probabilidad_teorica(n, k)})
    return circuitos, info


def main(modo):
    if modo == "real":
        if CRITERIO is None:
            raise SystemExit("Fija CRITERIO (y revisa DISPAROS) antes de enviar el trabajo.")
        backend = QiskitRuntimeService().backend(DISPOSITIVO)
    else:
        from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
        backend = FakeMarrakesh()                 # copia local del ruido de ibm_marrakesh
    print("dispositivo:", backend.name)
    circuitos, info = preparar(backend)
    if modo == "estimar":
        return

    # Cada circuito lleva su propio número de disparos dentro del mismo trabajo
    trabajo = SamplerV2(mode=backend).run([(qc, None, d["disparos"]) for qc, d in zip(circuitos, info)])
    print("trabajo:", trabajo.job_id())
    resultado = trabajo.result()
    for d, r in zip(info, resultado):
        conteos = r.data.c.get_counts()
        objetivo = format(d["w"], f"0{d['n']}b")
        d["aciertos"] = conteos.get(objetivo, 0)
        d["conteos"] = conteos
        frac = d["aciertos"] / d["disparos"]
        texto = "" if CRITERIO is None else ("  criterio cumplido" if frac >= CRITERIO else "  criterio no cumplido")
        print(f"n = {d['n']}: {d['aciertos']}/{d['disparos']} aciertos ({frac:.1%}), "
              f"teórico {d['p_teorica']:.1%}, azar {1 / 2**d['n']:.1%}{texto}")

    uso = trabajo.usage() if modo == "real" else None
    if uso is not None:
        print(f"uso de QPU reportado: {uso} s  (si sale 0, consultar luego con --trabajo {trabajo.job_id()})")
    nombre = "../resultados/hardware" + ("_simulado" if modo == "simulado" else "") + ".json"
    with open(nombre, "w") as archivo:
        json.dump({"dispositivo": backend.name, "trabajo": trabajo.job_id(), "criterio": CRITERIO,
                   "uso_qpu_s": uso, "tamanos": info}, archivo, indent=2)


def consultar_uso(id_trabajo):
    """Uso de QPU de un trabajo ya ejecutado (no envía nada ni gasta presupuesto)."""
    trabajo = QiskitRuntimeService().job(id_trabajo)
    print("trabajo:", id_trabajo, " estado:", trabajo.status(), " dispositivo:", trabajo.backend().name)
    print("uso de QPU (usage):", trabajo.usage(), "s")
    print("métricas de uso:", trabajo.metrics().get("usage"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--estimar", action="store_true", help="solo transpilar y estimar la duración")
    grupo.add_argument("--simulado", action="store_true", help="simulador con el ruido de FakeMarrakesh")
    grupo.add_argument("--trabajo", help="consultar el uso de QPU de un trabajo ya ejecutado")
    argumentos = parser.parse_args()
    if argumentos.trabajo:
        consultar_uso(argumentos.trabajo)
    else:
        main("estimar" if argumentos.estimar else "simulado" if argumentos.simulado else "real")
