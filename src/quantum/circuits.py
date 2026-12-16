"""Estimation de phase d’un décalage cyclique fourni par le cours."""

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.circuit.library import QFTGate, UnitaryGate

from src.quantum.models import PHASE_QUBITS, REFERENCES, Example


def phase_circuit(example: Example) -> QuantumCircuit:
    reference = REFERENCES[example]
    phase = QuantumRegister(PHASE_QUBITS, "phase")
    orbit = QuantumRegister(reference.orbit_qubits, "cycle")
    observed = ClassicalRegister(PHASE_QUBITS, "y")
    circuit = QuantumCircuit(phase, orbit, observed)
    circuit.h(phase)

    orbit_dimension = 1 << reference.orbit_qubits
    shift = np.eye(orbit_dimension)
    period = reference.period
    shift[:period, :period] = np.roll(shift[:period, :period], 1, axis=0)
    for index, qubit in enumerate(phase):
        power = 1 << index
        controlled = np.eye(2 * orbit_dimension)
        controlled[1::2, 1::2] = np.linalg.matrix_power(shift, power)
        circuit.append(UnitaryGate(controlled, label=f"c-T^{power}"), [qubit, *orbit])

    circuit.append(QFTGate(PHASE_QUBITS).inverse(), phase)
    circuit.measure(phase, observed)
    return circuit


def modular_circuit(example: Example) -> QuantumCircuit:
    """Construct controlled multiplication by 2 modulo N; no supplied period or factors."""
    if not isinstance(example, Example):
        raise ValueError("Exemple de cours non autorisé.")
    modulus = int(example)
    phase = QuantumRegister(PHASE_QUBITS, "phase")
    work = QuantumRegister(modulus.bit_length(), "mod")
    observed = ClassicalRegister(PHASE_QUBITS, "y")
    circuit = QuantumCircuit(phase, work, observed)
    circuit.x(work[0])
    circuit.h(phase)
    dimension = 1 << len(work)
    for index, qubit in enumerate(phase):
        multiplier = pow(2, 1 << index, modulus)
        controlled = np.eye(2 * dimension)
        controlled[1::2, 1::2] = 0
        for state in range(dimension):
            output = state * multiplier % modulus if state < modulus else state
            controlled[2 * output + 1, 2 * state + 1] = 1
        circuit.append(UnitaryGate(controlled, label=f"c-U^{1 << index}"), [qubit, *work])
    circuit.append(QFTGate(PHASE_QUBITS).inverse(), phase)
    circuit.measure(phase, observed)
    return circuit
