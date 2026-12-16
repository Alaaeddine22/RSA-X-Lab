from dataclasses import asdict
from math import gcd

import pytest
from streamlit.testing.v1 import AppTest

from src.challenge import blind
from src.config import ROOT
from src.lab_store import LaboratoryStore, storage_directory
from src.runtime_smoke import verify_runtime


@pytest.mark.parametrize("scenario", (0, 1, 2))
def test_blind_generation_public_view_and_correct_solution(scenario, monkeypatch):
    choices = iter((scenario, 0))
    monkeypatch.setattr(blind, "randbelow", lambda n: next(choices))
    public, answer = blind.create_blind_material()
    case = blind.BlindCase("example", **public)
    assert case.n.bit_length() == case.peer_n.bit_length() == 16
    assert "scenario" not in asdict(case)
    assert (gcd(case.n, case.peer_n) > 1) == (scenario == 2)
    assert pow(case.ciphertext, answer["d"], case.n) == answer["message"]
    assert all(
        blind.grade_blind(
            case, answer, tuple(str(answer[k]) for k in ("q", "p", "phi", "d", "message"))
        ).values()
    )


def test_blind_challenge_persistence_ui_and_no_public_answer(monkeypatch):
    from src import lab_store

    public, answer = blind.create_blind_material()
    monkeypatch.setattr(lab_store, "create_blind_material", lambda: (public, answer))
    app = AppTest.from_file(ROOT / "app/Home.py", default_timeout=30).run()
    app.switch_page("pages/05_Challenge.py").run()
    app.button(key="blind_new").click().run()
    assert not app.exception
    store = LaboratoryStore(storage_directory())
    [case] = store.blind_cases()
    assert not case.solved and store.solved_blind_scenario(case.id) is None
    assert all(name not in asdict(case) for name in ("p", "q", "phi", "d", "message", "scenario"))
    with pytest.raises(ValueError):
        store.submit_blind(case.id, ("", "1", "2", "3", "4"))
    with pytest.raises(ValueError):
        store.submit_blind(case.id, ("99999", "1", "2", "3", "4"))
    with pytest.raises(ValueError):
        store.submit_blind("missing", ("0",) * 5)
    assert store.blind_cases()[0].attempts == 0

    def submit(values):
        for label, value in zip(
            ("Facteur p", "Facteur q", "Totient φ(n)", "Exposant privé d", "Message entier M"),
            values,
            strict=True,
        ):
            next(field for field in app.text_input if field.label == label).set_value(str(value))
        next(
            button for button in app.button if button.label == "Corriger le challenge inédit"
        ).click().run()
        assert not app.exception

    submit((0, 0, 0, 0, 0))
    assert not store.blind_cases()[0].solved and store.blind_cases()[0].attempts == 1
    submit(tuple(answer[k] for k in ("p", "q", "phi", "d", "message")))
    saved = LaboratoryStore(storage_directory()).blind_cases()[0]
    assert saved.solved and saved.attempts == 2
    assert store.solved_blind_scenario(saved.id) == answer["scenario"]
    fresh = AppTest.from_file(ROOT / "app/Home.py", default_timeout=30).run()
    fresh.switch_page("pages/05_Challenge.py").run()
    assert any(
        metric.label == "Challenges inédits résolus" and metric.value == "1/1"
        for metric in fresh.metric
    )


def test_runtime_smoke_on_writable_storage(tmp_path, capsys):
    verify_runtime(tmp_path)
    assert list(tmp_path.iterdir()) == []
    assert "OK Qiskit Aer" in capsys.readouterr().out
