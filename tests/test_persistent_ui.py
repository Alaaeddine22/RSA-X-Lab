from streamlit.testing.v1 import AppTest

from src.config import ROOT
from src.lab_store import LaboratoryStore, storage_directory

APP = ROOT / "app" / "Home.py"


def _page(name):
    app = AppTest.from_file(APP, default_timeout=20).run()
    return app.switch_page(f"pages/{name}.py").run()


def _click(app, label):
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception


def test_refresh_restores_five_keys_selection_and_messages():
    app = _page("01_RSA_Generator")
    for bits in (16, 24, 32, 40, 48):
        app.select_slider[0].set_value(bits)
        _click(app, "Générer les clés")
    keys = LaboratoryStore(storage_directory()).list_keys()
    assert len(keys) == len({key.uuid for key in keys}) == 5
    old = keys[-1]
    app.selectbox(key="lab_choice_generator").select(old.id).run()
    app.text_input[0].set_value("ancien état")
    _click(app, "Chiffrer")
    _click(app, "Déchiffrer")
    encrypted = app.code[1].value
    app.switch_page("pages/02_Attack_Center.py").run()
    _click(app, "Auditer les clés générées")
    app.switch_page("pages/03_Key_Recovery.py").run()
    _click(app, "Vérifier les relations de la clé")

    refreshed = _page("01_RSA_Generator")
    assert refreshed.selectbox(key="lab_choice_generator").value == old.id
    assert len(refreshed.selectbox(key="lab_choice_generator").options) == 5
    assert refreshed.code[1].value == encrypted
    assert refreshed.text[-1].value == "ancien état"
    refreshed.switch_page("pages/03_Key_Recovery.py").run()
    assert refreshed.code[1].value == encrypted
    assert refreshed.text[-1].value == "ancien état"
    assert any("Relations de la clé vérifiées" in alert.value for alert in refreshed.success)
    refreshed.switch_page("pages/02_Attack_Center.py").run()
    assert refreshed.table[0].value["Relations RSA valides"].all()


def test_explicit_deletion_leaves_other_key_and_saved_arithmetic():
    app = _page("02_Attack_Center")
    app.number_input(key="dynamic_dividend").set_value(100)
    app.text_input(key="dynamic_candidates").set_value("9")
    _click(app, "Vérifier le calcul")
    app.switch_page("pages/01_RSA_Generator.py").run()
    _click(app, "Générer les clés")
    _click(app, "Générer les clés")
    store = LaboratoryStore(storage_directory())
    selected, other = store.list_keys()

    app.text_input(key="catalog_query").set_value(other.uuid).run()
    assert list(app.dataframe[-1].value["UUID"]) == [other.uuid]
    app.multiselect(key="catalog_compare").set_value([selected.uuid, other.uuid]).run()
    assert set(app.table[-1].value["UUID"]) == {selected.uuid, other.uuid}
    assert set(app.table[-1].value.columns).isdisjoint({"p", "q", "d"})
    _click(app, "Supprimer définitivement")
    assert len(store.list_keys()) == 2
    assert any("Cochez la confirmation" in notice.value for notice in app.warning)
    app.checkbox(key=f"delete_confirm_{selected.uuid}").check()
    _click(app, "Supprimer définitivement")
    assert [key.uuid for key in store.list_keys()] == [other.uuid]

    restored = _page("04_Benchmark")
    assert restored.selectbox(key="lab_choice_measurements").value == other.id
    standalone = restored.dataframe[-1].value
    assert set(standalone["operation"]) == {"Vérification de diviseurs"}
    trace_picker = next(
        box for box in restored.selectbox if box.label == "Restaurer une trace sauvegardée"
    )
    trace_picker.select(int(standalone.iloc[0]["experiment_id"])).run()
    assert "reste 1" in restored.table[-1].value["Calcul"].iloc[0]
