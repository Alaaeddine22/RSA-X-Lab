from streamlit.testing.v1 import AppTest

from src.config import ROOT

APP = ROOT / "app" / "Home.py"


def test_dashboard_and_navigation():
    app = AppTest.from_file(APP, default_timeout=15).run()
    assert not app.exception
    assert app.metric[0].label == "Opérations mesurées"
    for page in (
        "01_RSA_Generator",
        "02_Attack_Center",
        "03_Key_Recovery",
        "04_Benchmark",
        "05_Challenge",
        "06_Reports",
    ):
        app.switch_page(f"pages/{page}.py").run()
        assert not app.exception, page


def test_generation_audit_and_challenge():
    app = AppTest.from_file(APP, default_timeout=15).run()
    app.switch_page("pages/01_RSA_Generator.py").run()
    app.button[0].click().run()
    assert not app.exception and len(app.code) == 1
    app.text_input[0].set_value("clé de test")
    app.button[1].click().run()
    app.button[2].click().run()
    assert not app.exception and app.text[-1].value == "clé de test"
    app.switch_page("pages/02_Attack_Center.py").run()
    app.button[0].click().run()
    assert not app.exception and app.table
    app.switch_page("pages/05_Challenge.py").run()
    app.button[0].click().run()
    assert len(app.code) == 1
    challenge = app.session_state["challenge"]
    app.text_input[0].set_value(str(challenge.expected_ciphertext))
    app.button[1].click().run()
    assert not app.exception and app.success
