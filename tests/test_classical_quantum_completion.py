import csv
import io
import json

import pytest
from streamlit.testing.v1 import AppTest

from app.components.scientific_methods import CLASSICAL, archived_methods
from src.challenge.science import QUESTIONS, SCIENCE_PREFIX
from src.config import ROOT
from src.execution import ExecutionStatus
from src.lab_store import LaboratoryStore, storage_directory
from src.quantum.export import quantum_exports
from src.quantum.metrics import estimate_cycle_period, reference_congruence
from src.quantum.models import Example, SimulationConfig
from src.quantum.simulator import simulate

APP = ROOT / "streamlit_app.py"


@pytest.mark.parametrize(
    "example, period, half_power",
    [(Example.FIFTEEN, 4, 4), (Example.TWENTY_ONE, 6, 8)],
)
def test_aer_cycle_estimate_and_separate_reference(example, period, half_power):
    config = SimulationConfig(example, shots=512)
    result = simulate(config)
    assert result.status is ExecutionStatus.COMPLETED, result.error
    estimate = estimate_cycle_period(result.counts)
    assert estimate is not None and estimate.period == period
    assert estimate.shots == 512 and 0.65 <= estimate.mass <= 1
    assert reference_congruence(example) == (half_power, 0)

    store = LaboratoryStore(storage_directory())
    saved = store.save_quantum(config, result)
    csv_text, json_text = quantum_exports([saved])
    [payload] = json.loads(json_text)["experiments"]
    assert payload["reference_period"] == payload["estimated_period"] == period
    assert payload["estimate_mass"] == estimate.mass
    assert {int(row["estimated_period"]) for row in csv.DictReader(io.StringIO(csv_text))} == {
        period
    }


def test_estimator_rejects_missing_peaks_and_does_not_assume_reference():
    assert estimate_cycle_period({}) is None
    assert estimate_cycle_period({"000000": 512}) is None
    assert estimate_cycle_period({f"{case:06b}": 8 for case in range(64)}) is None
    estimate = estimate_cycle_period({"000000": 200, "100000": 200})
    assert estimate is not None and estimate.period == 2 and estimate.mass == 1


def test_classical_archive_uses_only_the_three_verified_workloads():
    rows = archived_methods()
    assert set(rows["operation"]) == set(CLASSICAL)
    assert rows.groupby("operation").size().to_dict() == dict(
        zip(CLASSICAL, (10, 20, 20), strict=True)
    )
    assert (rows["iterations"] > 0).all() and (rows["elapsed_ns"] > 0).all()


def test_audit_explains_all_four_methods_and_separates_current_runs():
    app = AppTest.from_file(APP, default_timeout=25).run()
    app.switch_page("app/pages/02_Attack_Center.py").run()
    methods = app.selectbox(key="scientific_method")
    assert methods.options == [*CLASSICAL, "Shor"]
    assert any("durée calcul" in item.value for item in app.caption)
    methods.select("Shor").run()
    assert not app.exception
    assert any("Aucune mesure Aer" in item.value for item in app.info)
    app.switch_page("app/pages/04_Benchmark.py").run()
    assert not app.exception
    assert any("50 observations" in item.value for item in app.caption)
    assert any("obtenir des mesures locales" in item.value for item in app.info)


def test_scientific_quiz_keeps_its_score_after_a_new_session():
    store = LaboratoryStore(storage_directory())
    store.record_challenge("Initiation", False, 1)
    app = AppTest.from_file(APP, default_timeout=25).run()
    app.switch_page("app/pages/05_Challenge.py").run()
    for question_id, answer in (("division", 0), ("periode", 0)):
        app.selectbox(key="scientific_question").select(question_id).run()
        radio = next(item for item in app.radio if item.label == "Proposition")
        radio.set_value(answer)
        next(
            item for item in app.button if item.label == "Corriger la question scientifique"
        ).click().run()
        assert not app.exception

    [modular] = store.challenge_history()
    assert modular["difficulty"] == "Initiation"
    observed = store.challenge_history(scientific=True)
    assert {(row["difficulty"], row["correct"]) for row in observed} == {
        (SCIENCE_PREFIX + "division", 1),
        (SCIENCE_PREFIX + "periode", 0),
    }
    fresh = AppTest.from_file(APP, default_timeout=25).run()
    fresh.switch_page("app/pages/05_Challenge.py").run()
    score = next(metric for metric in fresh.metric if metric.label == "Score scientifique")
    assert score.value == "1/2"
    assert len(fresh.selectbox(key="scientific_question").options) == len(QUESTIONS) == 6
