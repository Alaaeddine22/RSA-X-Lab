from streamlit.testing.v1 import AppTest

from src.config import ROOT
from src.models import Scenario

APP = ROOT / "app" / "Home.py"


def _click(app, label):
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception


def test_selected_key_and_messages_are_shared_across_pages():
    app = AppTest.from_file(APP, default_timeout=20).run()
    app.switch_page("pages/01_RSA_Generator.py").run()
    app.selectbox[0].select(Scenario.SHARED_PRIME)
    _click(app, "Générer les clés")
    first_public = app.code[0].value
    app.text_input[0].set_value("première clé seulement")
    _click(app, "Chiffrer")
    _click(app, "Déchiffrer")
    first_ciphertext = app.code[1].value

    app.selectbox(key="lab_choice_generator").select((1, 1)).run()
    second_public = app.code[0].value
    assert first_public != second_public and len(app.code) == 1

    app.switch_page("pages/02_Attack_Center.py").run()
    assert app.code[0].value == second_public
    _click(app, "Auditer les clés générées")
    audit = app.table[0].value
    assert audit.loc[audit["Sélectionnée"], "Clé"].tolist() == [2]
    _click(app, "Afficher l’identité avec les facteurs de cette clé")
    assert any(
        second_public.splitlines()[0].removeprefix("n = ") in alert.value for alert in app.success
    )

    app.switch_page("pages/03_Key_Recovery.py").run()
    assert app.code[0].value == second_public and len(app.code) == 1
    _click(app, "Vérifier les relations de la clé")
    app.selectbox(key="lab_choice_calculations").select((1, 0)).run()
    assert app.code[0].value == first_public
    assert app.code[1].value == first_ciphertext
    assert app.text[-1].value == "première clé seulement"

    app.switch_page("pages/04_Benchmark.py").run()
    assert not app.exception and app.code[0].value == first_public
    assert set(app.dataframe[-1].value["operation"]) == {
        "Génération des clés",
        "Chiffrement",
        "Déchiffrement",
    }
    app.selectbox(key="lab_choice_measurements").select((1, 1)).run()
    assert not app.exception and app.code[0].value == second_public
    assert set(app.dataframe[-1].value["operation"]) == {
        "Génération des clés",
        "Audit des paramètres",
        "Identité de Fermat sur facteurs détenus",
        "Vérification des relations RSA",
    }

    app.switch_page("pages/01_RSA_Generator.py").run()
    assert app.code[0].value == second_public
    app.selectbox[0].select(Scenario.CLOSE_PRIMES)
    _click(app, "Générer les clés")
    assert app.selectbox(key="lab_choice_generator").value == (2, 0)
    app.selectbox(key="lab_choice_generator").select((1, 0)).run()
    assert app.code[0].value == first_public
    assert app.text[-1].value == "première clé seulement"


def test_workshop_uses_input_changes_and_exports_measured_results():
    app = AppTest.from_file(APP, default_timeout=20).run()
    app.switch_page("pages/02_Attack_Center.py").run()

    app.number_input(key="dynamic_dividend").set_value(100)
    app.text_input(key="dynamic_candidates").set_value("9, 10")
    _click(app, "Vérifier le calcul")
    assert "reste 1" in app.table[-1].value["Calcul"].iloc[0]

    app.number_input(key="dynamic_dividend").set_value(99)
    _click(app, "Vérifier le calcul")
    assert "reste 0" in app.table[-1].value["Calcul"].iloc[0]

    _click(app, "Réinitialiser le calcul")
    assert app.number_input(key="dynamic_dividend").value is None
    assert not app.table
    app.switch_page("pages/04_Benchmark.py").run()
    recorded = app.dataframe[-1].value
    assert recorded["elapsed_ns"].gt(0).all()
    assert recorded["result"].str.extract(r"divisent (\d+)")[0].tolist() == ["100", "99"]
    assert "n" not in recorded and "d" not in recorded
