"""A persisted, key-specific guide through the laboratory."""

import streamlit as st

from app.components.lab_session import lab_store
from src.config import ROOT
from src.lab_store import SavedKey
from src.workflow import progress


def render_workflow(key: SavedKey) -> None:
    state = progress(lab_store(), key)
    st.subheader("Votre parcours actif avec cette clé")
    st.caption(f"Module n = {key.public.modulus} · {key.public.modulus.bit_length()} bits")
    if not state.eligible:
        st.info(
            "Cette taille est disponible pour les calculs et le chiffrement. "
            "Le parcours de recherche indépendant utilise les clés de cours de 16 ou 24 bits."
        )
        st.page_link(
            ROOT / "app/pages/01_RSA_Generator.py", label="Choisir une petite clé de cours"
        )
        return

    steps = [
        ("Clé générée", True),
        ("Message chiffré", state.message_count > 0),
        ("Audit valide", state.audited),
        ("Recherche réussie", state.factors_found),
        ("Un message restitué", state.message_validated),
    ]
    st.progress(
        sum(done for _, done in steps) / len(steps),
        text="Étapes enregistrées : " + str(sum(done for _, done in steps)) + " / 5",
    )
    columns = st.columns(len(steps))
    for column, (label, done) in zip(columns, steps, strict=True):
        column.write(("✅ " if done else "○ ") + label)
    if not state.message_count:
        label, page = "Chiffrer un message", "01_RSA_Generator.py"
    elif not state.audited:
        label, page = "Auditer les paramètres de cette clé", "02_Attack_Center.py"
    elif not state.factors_found:
        label, page = "Lancer la recherche de facteurs", "02_Attack_Center.py"
    elif not state.message_validated:
        label, page = "Valider les facteurs et restituer le message", "03_Key_Recovery.py"
    else:
        label, page = "Comparer les mesures de cette expérience", "04_Benchmark.py"
    st.page_link(ROOT / "app/pages" / page, label=label, icon=":material/arrow_forward:")
