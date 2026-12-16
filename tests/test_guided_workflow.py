from random import Random

import pytest
from streamlit.testing.v1 import AppTest

from src.challenge.factors import grade_factors
from src.config import ROOT
from src.lab_store import LaboratoryStore, storage_directory
from src.models import Scenario
from src.rsa.keygen import generate_toy
from src.workflow import latest_search, matches_source, progress


def test_grade_proposals_without_search():
    key = generate_toy(Scenario.SMALL_MODULUS, 16, choose=Random(81).randrange)[0]
    n, p, q = key.public.modulus, key.private.p, key.private.q
    assert grade_factors(n, str(p), str(q)).correct
    assert grade_factors(n, str(q), str(p)).correct
    assert not grade_factors(n, str(p), str(p)).correct
    assert not grade_factors(n, "4", "9").prime_factors
    for left, right in (("", "2"), ("-2", "3"), ("١٢", "3"), ("2", str(n)), ("1", "3")):
        with pytest.raises(ValueError):
            grade_factors(n, left, right)
    with pytest.raises(ValueError):
        grade_factors(15, "3", "5")


def test_no_legacy_or_cross_observation_attribution():
    source = (12, {"factors": [11, 13]})
    assert not matches_source({"p": 11, "q": 13}, source)
    assert not matches_source({"p": 11, "q": 13, "factor_observation_id": 11}, source)
    assert not matches_source({"p": 11, "q": 17, "factor_observation_id": 12}, source)
    assert matches_source({"p": 11, "q": 13, "factor_observation_id": 12}, source)
    assert not matches_source(None, source)
    assert not matches_source({"p": 11, "q": 13}, (12, {"factors": None}))


def click(app, key=None, label=None):
    button = app.button(key=key) if key else next(b for b in app.button if b.label == label)
    button.click().run()
    assert not app.exception


def test_complete_guided_path_history_and_training():
    app = AppTest.from_file(ROOT / "app/Home.py", default_timeout=30).run()
    app.switch_page("pages/01_RSA_Generator.py").run()
    app.select_slider[0].set_value(24)
    click(app, label="Générer les clés")
    store = LaboratoryStore(storage_directory())
    first = store.list_keys()[0]
    assert not progress(store, first).message_count
    app.text_input[0].set_value("bonjour")
    click(app, label="Chiffrer")
    click(app, label="Déchiffrer")

    app.switch_page("pages/02_Attack_Center.py").run()
    click(app, label="Auditer les clés générées")
    click(app, key="classroom_search_run")
    source = latest_search(store, first)
    assert source and progress(store, first).factors_found
    app.switch_page("pages/03_Key_Recovery.py").run()
    click(app, key="classroom_validate")
    validation = store.result(first, "classroom_validation")
    assert validation["factor_observation_id"] == source[0]
    assert validation["decoded_text"] == "bonjour"
    assert progress(store, first).message_validated
    validation_id = store.observations(first)[-1]["experiment_id"]

    # A fresh app session reads the exact saved validation.
    fresh = AppTest.from_file(ROOT / "app/Home.py", default_timeout=30).run()
    fresh.switch_page("pages/03_Key_Recovery.py").run()
    widget = f"lab_experiment_calculations_{first.uuid}"
    fresh.selectbox(key=widget).select(validation_id).run()
    assert not fresh.exception
    assert any(t.value == "bonjour" for t in fresh.text)
    assert not any(b.key == "classroom_validate" for b in fresh.button)
    fresh.selectbox(key=widget).select(source[0]).run()
    assert not fresh.exception
    assert not any(b.key == "classroom_validate" for b in fresh.button)
    assert not any(t.value == "bonjour" for t in fresh.text)
    click(fresh, key=f"live_calculations_{first.uuid}")

    # Re-running identical computation makes the prior validation stale.
    fresh.switch_page("pages/02_Attack_Center.py").run()
    click(fresh, key="classroom_search_run")
    new_source = latest_search(store, first)
    assert source[0] != new_source[0]
    assert not progress(store, first).validated
    fresh.switch_page("pages/03_Key_Recovery.py").run()
    assert any("validation antérieure" in i.value for i in fresh.info)
    click(fresh, key="classroom_validate")
    assert store.result(first, "classroom_validation")["factor_observation_id"] == new_source[0]

    # A second ciphertext under the same key requires its own validation.
    fresh.switch_page("pages/01_RSA_Generator.py").run()
    fresh.text_input[0].set_value("salut")
    click(fresh, label="Chiffrer")
    second_message = max(store.message_versions(first))
    fresh.switch_page("pages/03_Key_Recovery.py").run()
    assert any("Un autre message a été validé" in item.value for item in fresh.info)
    click(fresh, key="classroom_validate")
    current = store.result(first, "classroom_validation")
    assert current["message_id"] == second_message and current["decoded_text"] == "salut"
    assert current["factor_observation_id"] == new_source[0]

    # The student's challenge checks supplied values only and persists verdicts.
    fresh.switch_page("pages/05_Challenge.py").run()
    next(t for t in fresh.text_input if t.label == "Votre premier facteur p").set_value("2")
    next(t for t in fresh.text_input if t.label == "Votre deuxième facteur q").set_value("3")
    click(fresh, label="Vérifier la décomposition proposée")
    p, q = new_source[1]["factors"]
    next(t for t in fresh.text_input if t.label == "Votre premier facteur p").set_value(str(q))
    next(t for t in fresh.text_input if t.label == "Votre deuxième facteur q").set_value(str(p))
    click(fresh, label="Vérifier la décomposition proposée")
    rows = [
        r for r in store.observations(first) if r["operation"] == "Défi · proposition de facteurs"
    ]
    assert [r["status"] for r in rows] == ["Échoué", "Réussi"]
    assert all(r["result"] in ("Proposition correcte", "Proposition incorrecte") for r in rows)
    again = AppTest.from_file(ROOT / "app/Home.py", default_timeout=30).run()
    again.switch_page("pages/05_Challenge.py").run()
    score = next(m for m in again.metric if m.label == "Score de décomposition de cette clé")
    assert score.value == "1/2"
    again.switch_page("pages/01_RSA_Generator.py").run()
    click(again, label="Générer les clés")
    second = next(key for key in store.list_keys() if key.uuid != first.uuid)
    assert not progress(store, second).factors_found
    assert latest_search(store, second) is None
    again.switch_page("pages/05_Challenge.py").run()
    assert not any(m.label == "Score de décomposition de cette clé" for m in again.metric)
