import csv
import io
import json
from dataclasses import replace

import pytest
from streamlit.testing.v1 import AppTest

from src import arithmetic
from src.config import ROOT
from src.education import rsa_vector_example
from src.execution import ExecutionStatus
from src.lab import run_demo
from src.lab_store import LaboratoryStore, storage_directory
from src.lessons import Lesson, trace_lesson
from src.quantum.export import quantum_exports
from src.quantum.metrics import EstimationStatus, analyze_cycle_period
from src.quantum.models import Example, SimulationConfig, SimulationResult
from src.rsa.validation import check_pair


def test_divisibility_and_computation_have_distinct_verdicts():
    exercise = arithmetic.verify_divisors(221, (11, 13, 17))
    lesson = run_demo(Lesson.DIVISION, deadline_ms=10000, iteration_limit=3)
    assert exercise.status is lesson.status is ExecutionStatus.COMPLETED
    assert not exercise.confirmed and lesson.trace.valid
    assert exercise.checks.calculation_correct and lesson.trace.checks.calculation_correct
    assert (
        tuple(lesson.trace.checks.confirmed_divisors)
        == exercise.checks.confirmed_divisors
        == (13, 17)
    )


@pytest.mark.parametrize(
    "modulus,factors,valid,prime",
    [(135, (9, 15), True, False), (135, (13, 17), False, True), (221, (13, 17), True, True)],
)
def test_factor_verdict_checks_a_supplied_decomposition(modulus, factors, valid, prime):
    result = arithmetic.fermat_identity(*factors, modulus=modulus)
    assert result.status is ExecutionStatus.COMPLETED and result.checks.calculation_correct
    assert result.checks.decomposition_valid is valid
    assert result.checks.prime_factors_confirmed is prime


def test_coprimality_and_interruption_are_distinct(monkeypatch):
    observed = arithmetic.euclid_trace(143, 85)
    assert observed.checks.calculation_correct and observed.checks.gcd_value == 1
    assert observed.checks.common_factor_absent
    shared = arithmetic.euclid_trace(143, 187)
    assert shared.checks.gcd_value == 11 and shared.checks.common_factor_absent is False
    monkeypatch.setattr(arithmetic, "MAX_EUCLID_STEPS", 1)
    partial = arithmetic.euclid_trace(143, 85)
    assert partial.status is ExecutionStatus.ITERATION_LIMIT and partial.checks is None
    assert len(partial.steps) == 1
    assert trace_lesson(Lesson.DIVISION, iteration_limit=1).checks is None


def test_rsa_verdict_checks_existing_parameters_independently():
    key = rsa_vector_example().pair
    good = check_pair(key)
    assert good.valid and good.totient == (key.private.p - 1) * (key.private.q - 1)
    bad = check_pair(replace(key, private=replace(key.private, exponent=0)))
    assert bad.decomposition_valid and bad.prime_factors_confirmed and bad.factors_distinct
    assert bad.inverse_valid is False and not bad.valid


def test_phase_estimator_rejects_ambiguous_and_insufficient_histograms():
    ambiguous = analyze_cycle_period({"000000": 176, "100000": 176, "010000": 80, "110000": 80})
    assert ambiguous.status is EstimationStatus.AMBIGUOUS and ambiguous.estimate is None
    assert {candidate.period for candidate in ambiguous.candidates} == {2, 4}
    insufficient = analyze_cycle_period({"000000": 32, "100000": 32})
    assert insufficient.status is EstimationStatus.INSUFFICIENT and insufficient.estimate is None
    invalid = analyze_cycle_period({"000000": -1, "100000": 512})
    assert invalid.status is EstimationStatus.INVALID


def test_incorrect_estimate_does_not_validate_a_reference(monkeypatch):
    counts = {"000000": 176, "100000": 176, "010000": 80, "110000": 80}
    config = SimulationConfig(Example.FIFTEEN)
    stored = LaboratoryStore(storage_directory()).save_quantum(
        config,
        SimulationResult(ExecutionStatus.COMPLETED, counts, wall_ns=3, elapsed_ns=2, cpu_ns=1),
    )
    csv_text, json_text = quantum_exports([stored])
    [record] = json.loads(json_text)["experiments"]
    assert record["encoded_period"] == 4 and record["estimated_period"] is None
    assert record["estimation_status"] == EstimationStatus.AMBIGUOUS
    assert record["reference_product_verified"] and record["reference_congruence_verified"]
    assert not record["validated"]
    [first, *_] = list(csv.DictReader(io.StringIO(csv_text)))
    assert (first["reference_factor_p"], first["reference_factor_q"]) == ("3", "5")

    wrong = replace(stored, result=replace(stored.result, counts={"000000": 256, "100000": 256}))
    _, json_text = quantum_exports([wrong])
    [record] = json.loads(json_text)["experiments"]
    assert record["estimated_period"] == 2 and record["estimation_matches_encoded"] is False
    assert not record["validated"]
    monkeypatch.setattr(LaboratoryStore, "quantum_experiments", lambda self: [wrong])
    app = AppTest.from_file(ROOT / "streamlit_app.py", default_timeout=25).run()
    app.switch_page("app/pages/07_Quantum_Lab.py").run()
    assert not app.exception
    assert any("Estimation différente" in notice.value for notice in app.warning)
    assert any("Facteurs de référence · 3 et 5" in note.value for note in app.caption)
