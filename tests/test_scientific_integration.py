import csv
import io
import json
import sqlite3
from contextlib import closing
from dataclasses import replace

import pytest
from streamlit.testing.v1 import AppTest

from src.arithmetic import MAX_CANDIDATES, MAX_OPERAND, euclid_trace, generated_key_identity
from src.config import ROOT, TOY_BITS
from src.lab_store import SCHEMA, LaboratoryStore, storage_directory
from src.models import Scenario
from src.reporting.laboratory import public_report
from src.rsa.keygen import generate_toy
from src.rsa.validation import validate_pair
from src.storage_crypto import StorageError, local_cipher

APP = ROOT / "app" / "Home.py"


@pytest.mark.parametrize("bits", TOY_BITS)
def test_known_factor_identity_is_exact_at_each_educational_size(bits):
    pair = generate_toy(Scenario.CLOSE_PRIMES, bits)[0]
    result = generated_key_identity(pair)
    p, q = pair.private.p, pair.private.q
    a, b = (p + q) // 2, (q - p) // 2
    assert pair.public.modulus == p * q == a**2 - b**2
    assert result.operand_bits == bits and result.confirmed
    assert str(pair.public.modulus) in result.steps[-1]
    assert validate_pair(pair)
    assert not generated_key_identity(
        replace(pair, public=replace(pair.public, modulus=pair.public.modulus + 1))
    ).confirmed


def test_independent_exercises_keep_size_and_candidate_bounds():
    from src.arithmetic import parse_candidates

    with pytest.raises(ValueError, match="4095"):
        euclid_trace(MAX_OPERAND + 1, 2)
    with pytest.raises(ValueError, match="séparés"):
        parse_candidates(",".join(["2"] * (MAX_CANDIDATES + 1)))
    assert euclid_trace(233, 144).summary == "PGCD(233, 144) = 1"


def test_migrates_legacy_database_without_fabricating_fields(tmp_path):
    directory = tmp_path / "legacy"
    db = directory / "laboratory.sqlite3"
    local_cipher(directory, db)
    with closing(sqlite3.connect(db)) as connection, connection:
        connection.executescript(SCHEMA)
        connection.execute(
            "INSERT INTO observations(operation, scope, elapsed_ns, result, created_at, details)"
            " VALUES ('Euclide', 'Arithmétique interactive', 15, 'Validé', 'UTC', ?)",
            ('{"steps": ["ancienne trace"]}',),
        )
    store = LaboratoryStore(directory)
    [observation] = store.observations()
    assert observation["experiment_id"] == 1
    assert observation["status"] == "Non classé"
    assert observation["message_id"] is observation["iterations"] is None
    assert store.standalone_details(1) == {"steps": ["ancienne trace"]}
    assert LaboratoryStore(directory).observations() == [observation]
    with closing(sqlite3.connect(db)) as connection, connection:
        assert connection.execute("PRAGMA user_version").fetchone() == (1,)
        connection.execute("PRAGMA user_version=2")
    with pytest.raises(StorageError, match="Version"):
        LaboratoryStore(directory)


def test_query_and_export_keep_scope_and_never_include_private_records():
    store = LaboratoryStore(storage_directory())
    scenario = Scenario.SHARED_PRIME
    first = store.save_batch(scenario, generate_toy(scenario, 24), elapsed_ns=20)
    second = store.batch_keys(first.batch_id)[1]
    third = store.save_batch(scenario, generate_toy(scenario, 24), elapsed_ns=30)
    store.save_calculation(
        first, "audit", {"valid": True, "p": "only-private"}, "Audit", 100, "Valide"
    )
    id_first = store.observations(first)[-1]["experiment_id"]
    store.save_calculation(first, "audit", {"valid": False}, "Audit", 120, "Invalide")
    store.add_ciphertext(second, (390,), elapsed_ns=80)
    assert store.select_experiment(first, id_first)
    assert not store.select_experiment(second, id_first)
    assert not store.select_experiment(third, id_first)
    restarted = LaboratoryStore(storage_directory())
    assert restarted.active_experiment(first) == id_first
    assert restarted.experiment_result(first, id_first, "audit")["valid"]
    assert restarted.experiment_result(first, id_first, "relations") is None
    assert restarted.experiment_result(second, id_first, "audit") is None
    assert restarted.result(first, "audit") == {"valid": False}
    csv_text, json_text, count = public_report(restarted, first, id_first)
    [record] = json.loads(json_text)["observations"]
    [csv_record] = list(csv.DictReader(io.StringIO(csv_text)))
    assert count == 1
    assert record["modulus"] == csv_record["modulus"] == str(first.public.modulus)
    assert record["status"] == "Réussi" and record["elapsed_ns"] == 100
    assert not {"ciphertext", "protected_result", "message_id", "p", "q", "d"} & record.keys()
    assert "only-private" not in csv_text + json_text
    _, batch_json, count = public_report(restarted, first, batch=True)
    assert count == 4
    assert {row["key_uuid"] for row in json.loads(batch_json)["observations"]} == {
        None,
        first.uuid,
        second.uuid,
    }
    assert restarted.delete_key(first)
    assert restarted.active_experiment(first) is None
    assert restarted.observations(second)[-1]["operation"] == "Chiffrement"


def _page(name):
    app = AppTest.from_file(APP, default_timeout=20).run()
    return app.switch_page(f"pages/{name}.py").run()


def _click(app, label):
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception


def test_experiment_sync_history_and_no_stale_message_across_five_pages():
    store = LaboratoryStore(storage_directory())
    scenario = Scenario.CLOSE_PRIMES
    first = store.save_batch(scenario, generate_toy(scenario, 64), elapsed_ns=20)
    message = store.add_ciphertext(first, (111,), elapsed_ns=30)
    store.save_decrypted(first, message, "ancienne version", elapsed_ns=40)
    old_observation = store.observations(first)[-1]["experiment_id"]
    store.add_ciphertext(first, (222,), elapsed_ns=50)
    second = store.save_batch(scenario, generate_toy(scenario, 32), elapsed_ns=60)
    assert store.select(first.uuid)

    app = _page("01_RSA_Generator")
    picker = app.selectbox(key=f"lab_experiment_generator_{first.uuid}")
    picker.select(old_observation).run()
    assert not app.exception and app.code[1].value == "(111,)"
    for name, page in (
        ("02_Attack_Center", "audit"),
        ("03_Key_Recovery", "calculations"),
        ("04_Benchmark", "measurements"),
        ("06_Reports", "reports"),
    ):
        app.switch_page(f"pages/{name}.py").run()
        assert not app.exception
        assert app.selectbox(key=f"lab_experiment_{page}_{first.uuid}").value == old_observation
        if page == "calculations":
            assert app.code[1].value == "(111,)"
            assert app.text[-1].value == "ancienne version"
        if page == "measurements":
            assert app.dataframe[-1].value["experiment_id"].tolist() == [old_observation]
            assert any("N = 1 observation(s)" in item.value for item in app.caption)
    assert any("1 observation(s)" in item.value for item in app.caption)
    app.selectbox(key="lab_choice_reports").select(second.id).run()
    app.switch_page("pages/03_Key_Recovery.py").run()
    assert len(app.code) == 1 and str(second.public.modulus) in app.code[0].value
    refreshed = _page("06_Reports")
    assert refreshed.selectbox(key="lab_choice_reports").value == second.id
    refreshed.selectbox(key="lab_choice_reports").select(first.id).run()
    assert refreshed.selectbox(key=f"lab_experiment_reports_{first.uuid}").value == old_observation


def test_challenge_history_and_progressive_hints_persist_across_sessions():
    app = _page("05_Challenge")
    app.selectbox(key="classroom_level").select("Avancé").run()
    _click(app, "Afficher l’indice suivant")
    _click(app, "Afficher l’indice suivant")
    assert any("Indice 2." in item.value for item in app.info)
    answer = next(field for field in app.text_input if field.label == "Reste décimal")
    answer.set_value(str(pow(123, 257, 11413)))
    _click(app, "Valider la réponse")
    fresh = _page("05_Challenge")
    assert any("1 réponse(s) correcte(s) sur 1" in item.value for item in fresh.caption)
    assert fresh.dataframe[-1].value.iloc[0]["Indices"] == 2


def test_production_entry_resolves_page_links_on_home_and_empty_catalogue():
    app = AppTest.from_file(ROOT / "streamlit_app.py", default_timeout=20).run()
    assert not app.exception
    for page in ("02_Attack_Center", "03_Key_Recovery"):
        app.switch_page(f"app/pages/{page}.py").run()
        assert not app.exception
        assert any("Générez" in item.value for item in app.info)
