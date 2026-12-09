from streamlit.testing.v1 import AppTest

from src.config import ROOT

APP = ROOT / "app" / "Home.py"


def test_dashboard_and_navigation():
    app = AppTest.from_file(APP, default_timeout=15).run()
    assert not app.exception
    assert app.metric[0].label == "Opérations mesurées"
    assert any("expériences automatisées" in caption.value for caption in app.caption)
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
        assert any(
            "automatis" in caption.value.lower()
            or "démonstration pédagogique" in caption.value.lower()
            for caption in app.caption
        ), page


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


def test_audit_discloses_scope_and_keeps_fixed_examples():
    app = AppTest.from_file(APP, default_timeout=15).run()
    app.switch_page("pages/02_Attack_Center.py").run()
    assert not app.exception
    assert any("factorisation automatisée" in message.value for message in app.info)
    assert len(app.expander) == 3
    app.switch_page("pages/03_Key_Recovery.py").run()
    assert not app.exception
    assert any("46910" in message.value for message in app.success)


def test_measured_operations_have_separate_filters():
    app = AppTest.from_file(APP, default_timeout=15).run()
    app.switch_page("pages/04_Benchmark.py").run()
    assert not app.exception
    assert any("cryptanalyse indisponibles" in message.value for message in app.info)
    operations = app.multiselect[1]
    assert "Chiffrement" in operations.options and "Déchiffrement" in operations.options
    assert "Aller-retour complet" in operations.options
    operations.set_value(["ENCRYPTION"]).run()
    assert not app.exception
    assert set(app.dataframe[0].value["operation"]) == {"Chiffrement"}
