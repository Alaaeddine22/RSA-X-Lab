"""Processus CPU borné du laboratoire quantique."""

import json
import sys
from time import perf_counter_ns, process_time_ns

from qiskit import transpile
from qiskit_aer import AerSimulator

from src.quantum.circuits import modular_circuit, phase_circuit
from src.quantum.models import SIMULATOR_MEMORY_MB, SIMULATOR_SEED, Example, SimulationConfig


def main() -> None:
    config = SimulationConfig(
        Example(sys.argv[1]),
        int(sys.argv[2]),
        modular=len(sys.argv) > 3 and sys.argv[3] == "modular",
    )
    backend = AerSimulator(
        method="statevector",
        device="CPU",
        max_parallel_threads=1,
        max_parallel_experiments=1,
        max_memory_mb=SIMULATOR_MEMORY_MB,
    )
    compiled = transpile(
        (modular_circuit if config.modular else phase_circuit)(config.example),
        backend,
        optimization_level=0,
        seed_transpiler=SIMULATOR_SEED,
    )
    start, cpu = perf_counter_ns(), process_time_ns()
    result = backend.run(compiled, shots=config.shots, seed_simulator=SIMULATOR_SEED).result()
    elapsed, cpu_time = perf_counter_ns() - start, process_time_ns() - cpu
    if not result.success:
        raise RuntimeError("Échec du simulateur Aer.")
    print(json.dumps({"counts": result.get_counts(), "elapsed_ns": elapsed, "cpu_ns": cpu_time}))


if __name__ == "__main__":
    main()
