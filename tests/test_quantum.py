import csv
import io
import json
import sqlite3
from contextlib import closing

import pytest

from src.execution import ExecutionStatus, ProcessResult
from src.lab_store import LaboratoryStore, storage_directory
from src.models import Scenario
from src.quantum import simulator
from src.quantum.circuits import phase_circuit
from src.quantum.export import quantum_exports
from src.quantum.metrics import peak_mass, phase_buckets, reference_factors_match, statevector_bytes
from src.quantum.models import PHASE_QUBITS, REFERENCES, Example, SimulationConfig
from src.quantum.simulator import simulate
from src.rsa.keygen import generate_toy


@pytest.mark.parametrize("example", tuple(Example))
def test_teaching_circuit_and_reference(example):
    circuit = phase_circuit(example)
    ref = REFERENCES[example]
    assert circuit.num_qubits == ref.qubits
    assert circuit.num_clbits == PHASE_QUBITS
    assert circuit.count_ops()["h"] == circuit.count_ops()["measure"] == PHASE_QUBITS
    assert circuit.count_ops()["unitary"] == PHASE_QUBITS
    assert reference_factors_match(example)
    assert statevector_bytes(example) == 16 * (2**ref.qubits)


@pytest.mark.parametrize(
    "kwargs",
    (
        {"example": "21"},
        {"shots": True},
        {"shots": 127},
        {"shots": 2049},
        {"deadline_ms": False},
        {"deadline_ms": 0},
        {"deadline_ms": 20001},
    ),
)
def test_config_rejects_values_outside_teaching_budget(kwargs):
    with pytest.raises(ValueError):
        SimulationConfig(**{"example": Example.FIFTEEN, **kwargs})


@pytest.mark.parametrize("example", tuple(Example))
def test_aer_observes_known_phase_clusters(example):
    config = SimulationConfig(example)
    result = simulate(config)
    assert result.status is ExecutionStatus.COMPLETED, result.error
    assert sum(result.counts.values()) == config.shots
    assert result.cpu_ns >= 0 and 0 <= result.elapsed_ns <= result.wall_ns
    if example is Example.FIFTEEN:
        assert (
            set(result.counts)
            == phase_buckets(example)
            == {
                "000000",
                "010000",
                "100000",
                "110000",
            }
        )
        assert peak_mass(example, result.counts) == 1
    else:
        assert len(phase_buckets(example)) == 6
        assert 0.65 <= peak_mass(example, result.counts) < 1


def test_real_worker_is_interrupted_by_the_deadline():
    result = simulate(SimulationConfig(Example.FIFTEEN, deadline_ms=1))
    assert result.status is ExecutionStatus.DEADLINE
    assert result.error and result.elapsed_ns is None and not result.counts
    assert peak_mass(Example.FIFTEEN, result.counts) is None


@pytest.mark.parametrize(
    "output", ("invalid", '{"counts":{"other":512},"elapsed_ns":3,"cpu_ns":1}')
)
def test_invalid_engine_reply_is_rejected(monkeypatch, output):
    monkeypatch.setattr(
        simulator,
        "run_process",
        lambda *args, **kwargs: ProcessResult(ExecutionStatus.COMPLETED, 9, output),
    )
    result = simulate(SimulationConfig(Example.FIFTEEN))
    assert result.status is ExecutionStatus.ERROR and not result.counts


def test_storage_addition_preserves_previous_catalogue_and_records_failures():
    store = LaboratoryStore(storage_directory())
    key = store.save_batch(Scenario.SMALL_MODULUS, generate_toy(Scenario.SMALL_MODULUS, 16))
    with closing(sqlite3.connect(store.database)) as conn, conn:
        # Représente une base v1 antérieure à la table additive.
        conn.execute("DROP TABLE quantum_experiments")
    restored = LaboratoryStore(storage_directory())
    assert restored.active() == key.uuid
    assert restored.list_keys() == [key]
    assert not restored.quantum_experiments()

    config = SimulationConfig(Example.TWENTY_ONE, deadline_ms=1)
    saved = restored.save_quantum(config, simulate(config))
    assert saved.result.status is ExecutionStatus.DEADLINE
    assert LaboratoryStore(storage_directory()).quantum_experiments() == [saved]
    csv_text, json_text = quantum_exports([saved])
    [row] = list(csv.DictReader(io.StringIO(csv_text)))
    [record] = json.loads(json_text)["experiments"]
    assert record["uuid"] == row["uuid"] == saved.uuid
    assert record["status"] == row["status"] == "DEADLINE"
    assert record["distribution"] == [] and row["bitstring"] == ""
    assert record["elapsed_ns"] is None


def test_successful_export_matches_observed_counts():
    store = LaboratoryStore(storage_directory())
    config = SimulationConfig(Example.FIFTEEN, shots=128)
    result = simulate(config)
    assert result.status is ExecutionStatus.COMPLETED
    saved = store.save_quantum(config, result)
    csv_text, json_text = quantum_exports([saved])
    csv_rows = list(csv.DictReader(io.StringIO(csv_text)))
    [record] = json.loads(json_text)["experiments"]
    assert {row["bitstring"]: int(row["count"]) for row in csv_rows} == result.counts
    assert {row["bitstring"]: row["count"] for row in record["distribution"]} == result.counts
    assert sum(row["probability"] for row in record["distribution"]) == pytest.approx(1)
    assert record["validated"] and record["example"] == "15"
    assert record["elapsed_ns"] == result.elapsed_ns and record["qubits"] == 8
