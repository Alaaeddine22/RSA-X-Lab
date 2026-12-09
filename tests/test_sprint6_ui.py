from streamlit.testing.v1 import AppTest

from src.config import ROOT

APP = ROOT / "app" / "Home.py"


def test_interactive_lesson_shows_partial_calculation():
    app = AppTest.from_file(APP, default_timeout=15).run()
    app.switch_page("pages/02_Attack_Center.py").run()
    app.number_input[1].set_value(1)
    app.button[0].click().run()
    assert not app.exception
    assert len(app.table[0].value) == 1
    assert "Plafond atteint" in app.warning[0].value


def test_exercise_correction_and_score_accessible_without_lab_key():
    app = AppTest.from_file(APP, default_timeout=15).run()
    app.switch_page("pages/05_Challenge.py").run()
    app.text_input[0].set_value("2")
    app.button[1].click().run()
    assert not app.exception and app.metric[0].value == "0 / 4"
    assert "incorrecte" in app.error[0].value
    app.text_input[0].set_value("1")
    app.button[1].click().run()
    assert app.metric[0].value == "1 / 4"
    app.button[1].click().run()
    assert app.metric[0].value == "1 / 4"


def test_demo_benchmark_is_separate_and_filterable():
    app = AppTest.from_file(APP, default_timeout=15).run()
    app.switch_page("pages/04_Benchmark.py").run()
    assert not app.exception
    app.multiselect(key="demo_operation").set_value(["Identité de Fermat"]).run()
    table = app.dataframe[-1].value
    assert set(table["operation"]) == {"Identité de Fermat"}
    assert set(table["prime_distance"]) == {4, 12}
