from streamlit.testing.v1 import AppTest

from src.config import ROOT
from src.execution import ExecutionStatus
from src.lab_store import LaboratoryStore, storage_directory
from src.quantum import simulator
from src.quantum.models import Example, SimulationResult


def quantum_app() -> AppTest:
    app = AppTest.from_file(ROOT / "streamlit_app.py", default_timeout=30).run()
    return app.switch_page("app/pages/07_Quantum_Lab.py").run()


def test_quantum_view_persists_rerenders_and_resets_presentation(monkeypatch):
    def fake_result(config):
        return SimulationResult(
            ExecutionStatus.COMPLETED,
            {"000000": config.shots},
            wall_ns=20_000_000,
            elapsed_ns=4_000_000,
            cpu_ns=2_000_000,
        )

    monkeypatch.setattr(simulator, "simulate", fake_result)
    app = quantum_app()
    assert not app.exception
    assert any("cycle déjà connu" in element.value for element in app.info)
    app.selectbox(key="quantum_example").select(Example.TWENTY_ONE)
    app.number_input(key="quantum_shots").set_value(128)
    next(button for button in app.button if button.label == "Lancer la simulation").click().run()
    assert not app.exception
    [stored] = LaboratoryStore(storage_directory()).quantum_experiments()
    assert stored.config.example is Example.TWENTY_ONE and stored.config.shots == 128
    assert app.selectbox(key="quantum_history").value == stored.uuid
    assert any(item.label == "Qubits" and item.value == "9" for item in app.metric)
    assert app.get("plotly_chart")

    refreshed = quantum_app()
    assert not refreshed.exception
    assert refreshed.selectbox(key="quantum_history").value == stored.uuid
    next(
        button for button in refreshed.button if button.label == "Réinitialiser la vue"
    ).click().run()
    assert not refreshed.exception
    assert refreshed.selectbox(key="quantum_history").value is None
    assert LaboratoryStore(storage_directory()).quantum_experiments() == [stored]

    refreshed.switch_page("app/pages/04_Benchmark.py").run()
    assert not refreshed.exception
    assert any(item.label == "Validation des démonstrations" for item in refreshed.metric)
    refreshed.switch_page("app/pages/06_Reports.py").run()
    assert not refreshed.exception
    assert any("Simulations du laboratoire quantique" in item.value for item in refreshed.subheader)
