from random import Random

import pytest
from streamlit.testing.v1 import AppTest

from src.classroom_experiment import run_classroom, validate_classroom_parameters
from src.classroom_factorization import Method, factor_classroom
from src.config import ROOT
from src.execution import ExecutionStatus
from src.lab_store import LaboratoryStore, storage_directory
from src.models import Scenario
from src.quantum import circuits
from src.quantum.metrics import modular_factors
from src.quantum.models import Example, SimulationConfig
from src.quantum.simulator import simulate
from src.rsa.keygen import generate_toy


@pytest.mark.parametrize("bits", (16, 24))
def test_real_searches_and_independent_witness(bits):
    rng = Random(741)
    first, second = generate_toy(Scenario.SHARED_PRIME, bits, choose=rng.randrange)
    for method in Method:
        item = run_classroom(
            method, first.public, peer=second.public if method is Method.GCD else None
        )
        assert item.result.status is ExecutionStatus.COMPLETED
        assert set(item.result.factors) == {first.private.p, first.private.q}
        assert item.result.steps > 0
        witness = validate_classroom_parameters(first.public, item.result.factors)
        assert witness["valid"] and witness["decoded"] == 42


def test_budget_and_no_decomposition():
    key = generate_toy(Scenario.SMALL_MODULUS, 24)[0]
    assert (
        run_classroom(Method.TRIAL, key.public, limit=1).result.status
        is ExecutionStatus.ITERATION_LIMIT
    )
    assert (
        run_classroom(Method.TRIAL, key.public, deadline_ms=1).result.status
        is ExecutionStatus.DEADLINE
    )
    assert factor_classroom(Method.TRIAL, 101).factors is None
    assert factor_classroom(Method.GCD, 143, peer=85).factors is None
    with pytest.raises(ValueError):
        factor_classroom(Method.TRIAL, 1 << 24)
    with pytest.raises(ValueError):
        factor_classroom(Method.GCD, 143, peer=143)


@pytest.mark.parametrize(
    "example,expected", ((Example.FIFTEEN, (3, 5)), (Example.TWENTY_ONE, (3, 7)))
)
def test_modular_shor_without_encoded_period(example, expected, monkeypatch):
    # Modular circuit can be constructed even when course references are unavailable.
    monkeypatch.setattr(circuits, "REFERENCES", {})
    config = SimulationConfig(example, modular=True)
    assert circuits.modular_circuit(example).num_qubits == config.qubits
    result = simulate(config)
    assert result.status is ExecutionStatus.COMPLETED, result.error
    assert sum(result.counts.values()) == config.shots
    assert modular_factors(example, result.counts) == expected
    assert modular_factors(example, {"000000": 512}) is None


def test_real_interface_search_and_saved_validation():
    app = AppTest.from_file(ROOT / "app/Home.py", default_timeout=30).run()
    app.switch_page("pages/01_RSA_Generator.py").run()
    app.select_slider[0].set_value(16)
    next(b for b in app.button if b.label == "Générer les clés").click().run()
    selected = LaboratoryStore(storage_directory()).list_keys()[0]
    app.text_input[0].set_value("bonjour")
    next(b for b in app.button if b.label == "Chiffrer").click().run()
    app.switch_page("pages/02_Attack_Center.py").run()
    app.button(key="classroom_search_run").click().run()
    assert not app.exception
    store = LaboratoryStore(storage_directory())
    data = store.result(selected, "factor_search")
    assert data["factors"][0] * data["factors"][1] == selected.public.modulus
    assert "factors" not in store.observations(selected)[-1]["result"]
    app.switch_page("pages/03_Key_Recovery.py").run()
    app.button(key="classroom_validate").click().run()
    assert not app.exception
    validation = store.result(selected, "classroom_validation")
    assert validation["valid"] and validation["decoded_text"] == "bonjour"
    assert store.observations(selected)[-1]["message_id"] == validation["message_id"]


def test_classroom_direct_cases_and_worker(monkeypatch, capsys):
    from src.classroom_factor_worker import main

    for method, peer in ((Method.TRIAL, None), (Method.FERMAT, None), (Method.GCD, 187)):
        result = factor_classroom(method, 143, peer=peer)
        assert result.factors == (11, 13)
    assert factor_classroom(Method.FERMAT, 899, limit=1).factors == (29, 31)
    assert factor_classroom(Method.FERMAT, 143, limit=1).factors == (11, 13)
    assert (
        factor_classroom(Method.FERMAT, 3 * 97, limit=1).status is ExecutionStatus.ITERATION_LIMIT
    )
    assert (
        factor_classroom(Method.GCD, 143, peer=85, limit=1).status
        is ExecutionStatus.ITERATION_LIMIT
    )
    assert factor_classroom(Method.TRIAL, 143, limit=1).status is ExecutionStatus.ITERATION_LIMIT
    assert factor_classroom(Method.TRIAL, 9).factors is None
    with pytest.raises(ValueError):
        factor_classroom(Method.TRIAL, 143, limit=0)
    monkeypatch.setattr("sys.argv", ["classroom_worker", Method.TRIAL, "143", "", "8192"])
    main()
    import json

    assert json.loads(capsys.readouterr().out)["factors"] == [11, 13]


def test_classroom_invalid_inputs_and_failed_process(monkeypatch):
    from src import classroom_experiment
    from src.execution import ProcessResult
    from src.models import RSAPublicKey

    with pytest.raises(ValueError):
        run_classroom(Method.TRIAL, RSAPublicKey(143, 7))
    key = generate_toy(Scenario.SMALL_MODULUS, 16)[0]
    with pytest.raises(ValueError):
        run_classroom(Method.GCD, key.public, peer=RSAPublicKey(143, 7))
    with pytest.raises(ValueError):
        validate_classroom_parameters(RSAPublicKey(143, 7), (11, 13))
    with pytest.raises(ValueError):
        validate_classroom_parameters(key.public, (11, 13))
    with pytest.raises(ValueError):
        validate_classroom_parameters(
            RSAPublicKey(key.public.modulus, 2), (key.private.p, key.private.q)
        )
    monkeypatch.setattr(
        classroom_experiment,
        "run_process",
        lambda *a, **k: ProcessResult(ExecutionStatus.COMPLETED, 4, "bad"),
    )
    assert run_classroom(Method.TRIAL, key.public).result.status is ExecutionStatus.ERROR


def test_modular_export_marks_reference_separately():
    import json

    from src.quantum.export import quantum_exports

    config = SimulationConfig(Example.FIFTEEN, modular=True)
    observed = simulate(config)
    saved = LaboratoryStore(storage_directory()).save_quantum(config, observed)
    _, exported = quantum_exports([saved])
    [row] = json.loads(exported)["experiments"]
    assert (
        row["encoded_period"] is None
        and row["computed_factor_p"] == 3
        and row["computed_factor_q"] == 5
    )
    assert row["validated"] and row["qubits"] == 10
    assert LaboratoryStore(storage_directory()).quantum_experiments() == [saved]
