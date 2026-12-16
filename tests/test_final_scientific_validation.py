import json
from collections import Counter
from random import Random

import pytest
from streamlit.testing.v1 import AppTest

from src.benchmark.runner import run_benchmark
from src.config import CLOSE_DISTANCE, ROOT, TOY_BITS
from src.lab_store import LaboratoryStore, storage_directory
from src.models import ExperimentConfig, Operation, Scenario
from src.rsa.encryption import encrypt_text
from src.rsa.keygen import generate_toy
from src.rsa.validation import audit_generated


@pytest.mark.parametrize("bits", TOY_BITS)
def test_far_factors_are_outside_close_range_and_persist(bits):
    store = LaboratoryStore(storage_directory())
    scenario = Scenario.FAR_PRIMES
    pairs = generate_toy(scenario, bits, choose=Random(921).randrange)
    [pair] = pairs
    [audit] = audit_generated(pairs)
    assert abs(pair.private.p - pair.private.q) > CLOSE_DISTANCE
    assert audit.valid and audit.modulus_bits == bits and not audit.close_primes
    saved = store.save_batch(scenario, pairs, elapsed_ns=100)
    reopened = LaboratoryStore(storage_directory())
    assert reopened.list_keys() == [saved]
    assert reopened.material(saved) == pair
    assert reopened.observations(saved)[0]["scenario"] == "FAR_PRIMES"


def test_comparison_keeps_equal_sizes_and_separate_operations():
    observations = run_benchmark(
        ExperimentConfig(trials=1, audit_budget_ms=5000),
        split_crypto=True,
        compare_spacing=True,
    )
    counts = Counter((row.scenario, row.modulus_bits, row.operation) for row in observations)
    assert counts == {
        (scenario, bits, operation): 1
        for scenario in (Scenario.CLOSE_PRIMES, Scenario.FAR_PRIMES)
        for bits in TOY_BITS
        for operation in Operation
    }
    assert all(row.success and row.elapsed_ns >= 0 for row in observations)
    assert all(
        (row.prime_distance <= CLOSE_DISTANCE) == (row.scenario is Scenario.CLOSE_PRIMES)
        for row in observations
    )


def test_local_text_validation_stays_with_the_decrypted_message():
    store = LaboratoryStore(storage_directory())
    scenario = Scenario.FAR_PRIMES
    old = store.save_batch(scenario, generate_toy(scenario, 24), elapsed_ns=10)
    text = "message du premier lot"
    ciphertext = encrypt_text(text, old.public)
    message_id = store.add_ciphertext(old, ciphertext, elapsed_ns=15)
    store.save_decrypted(old, message_id, text, elapsed_ns=20)
    newer = store.save_batch(scenario, generate_toy(scenario, 32), elapsed_ns=25)
    assert store.select(old.uuid)

    app = AppTest.from_file(ROOT / "streamlit_app.py", default_timeout=20).run()
    app.switch_page("app/pages/03_Key_Recovery.py").run()
    for entered in ("témoin différent", text):
        next(field for field in app.text_input if field.label == "Texte de référence").set_value(
            entered
        )
        next(
            button for button in app.button if button.label == "Vérifier le déchiffrement"
        ).click().run()
        assert not app.exception
        assert any("correspond au déchiffrement" in item.value for item in app.success) == (
            entered == text
        )
        assert any("diffère du déchiffrement" in item.value for item in app.error) == (
            entered != text
        )
    app.selectbox(key="lab_choice_calculations").select(newer.id).run()
    assert not app.exception
    assert not any(field.label == "Texte de référence" for field in app.text_input)
    assert not any("correspond au déchiffrement" in item.value for item in app.success)


def test_comparison_view_counts_real_duration_samples_and_selects_an_operation():
    data_path = ROOT / "data" / "results" / "sprint_9_spacing"
    metadata = json.loads((data_path / "metadata.json").read_text(encoding="utf-8"))
    rows = json.loads((data_path / "benchmark.json").read_text(encoding="utf-8"))
    assert metadata["observations"] == len(rows) and metadata["cryptanalysis_runs"] == 0
    n_audits = sum(row["operation"] == Operation.LOCAL_AUDIT for row in rows)

    app = AppTest.from_file(ROOT / "streamlit_app.py", default_timeout=20).run()
    app.switch_page("app/pages/04_Benchmark.py").run()
    app.selectbox(key="spacing_operation").select(Operation.LOCAL_AUDIT.value).run()
    assert not app.exception
    assert any(f"N = {n_audits} observation(s) tracée(s)" in item.value for item in app.caption)
    figures = [json.loads(item.proto.spec) for item in app.get("plotly_chart")]
    figure = next(
        spec
        for spec in figures
        if spec["layout"]["title"]["text"] == "Audit des paramètres selon la distance des facteurs"
    )
    assert "µs" in figure["layout"]["yaxis"]["title"]["text"]
    assert figure["layout"]["shapes"][0]["x0"] == CLOSE_DISTANCE
